"""Run long checks one after another in a process of its own, so that they go on when the
session that started them ends.

  python3 -I tools/visual/runchain.py start <dir> <steps file>
  python3 -I tools/visual/runchain.py status <dir>

The steps file has one step per line: '<name> <command>' (the command is run by bash from the
root of the repository; empty lines and lines starting with # are skipped). <dir> (outside the
repository) gets:
  chain.log         START/END lines with time and exit code
  <name>.log        the whole output of each step
  done.txt          the steps that ended with exit code 0; a new start skips them
  heartbeat.txt     the time, the step running and its pid, rewritten every minute
Each step closes every Firefox window when it ends. A step that stops in the middle is run
again by a new start; tools that keep their own results as they go (optcheck) go on from them."""
import os
import subprocess
import sys
import threading
import time

NO_WINDOW = {'creationflags': 0x08000000} if os.name == 'nt' else {}  # CREATE_NO_WINDOW: no console window for the steps
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def now():
    return time.strftime('%Y-%m-%d %H:%M:%S')


def outside(d):
    if os.path.abspath(d).lower().startswith(ROOT.lower() + os.sep):
        raise SystemExit(f'{d} is inside the repository')


def read_steps(path):
    steps = []
    with open(path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith('#'):
                name, _, cmd = line.partition(' ')
                steps.append((name, cmd.strip()))
    return steps


def bash():
    for b in (r'C:\Program Files\Git\bin\bash.exe', '/usr/bin/bash', '/bin/bash'):
        if os.path.exists(b):
            return b
    return 'bash'


def run(d, steps_file):
    done_path = os.path.join(d, 'done.txt')
    done = set(open(done_path, encoding='utf-8').read().split()) if os.path.exists(done_path) else set()
    state = {'step': '-', 'pid': '-'}
    stop = threading.Event()

    def beat():
        while not stop.is_set():
            with open(os.path.join(d, 'heartbeat.txt'), 'w', encoding='utf-8') as f:
                f.write(f"{now()} step {state['step']} pid {state['pid']} driver {os.getpid()}\n")
            stop.wait(60)
    threading.Thread(target=beat, daemon=True).start()
    log = open(os.path.join(d, 'chain.log'), 'a', encoding='utf-8', buffering=1)
    log.write(f'{now()} CHAIN start, driver pid {os.getpid()}\n')
    for name, cmd in read_steps(steps_file):
        if name in done:
            log.write(f'{now()} SKIP {name} (done)\n')
            continue
        state['step'] = name
        log.write(f'{now()} START {name}\n')
        with open(os.path.join(d, name + '.log'), 'a', encoding='utf-8') as out:
            p = subprocess.Popen([bash(), '-c', cmd], cwd=ROOT, stdout=out, stderr=subprocess.STDOUT,
                                 stdin=subprocess.DEVNULL, **NO_WINDOW)
            state['pid'] = p.pid
            code = p.wait()
        subprocess.run(['taskkill', '/IM', 'firefox.exe', '/F'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **NO_WINDOW)
        log.write(f'{now()} END {name} exit {code}\n')
        if code == 0:
            with open(done_path, 'a', encoding='utf-8') as f:
                f.write(name + '\n')
        state['pid'] = '-'
    state['step'] = 'finished'
    log.write(f'{now()} CHAIN finished\n')
    stop.set()
    with open(os.path.join(d, 'heartbeat.txt'), 'w', encoding='utf-8') as f:
        f.write(f'{now()} finished\n')


def start(d, steps_file):
    outside(d)
    os.makedirs(d, exist_ok=True)
    hb = os.path.join(d, 'heartbeat.txt')
    if os.path.exists(hb) and time.time() - os.path.getmtime(hb) < 150 and 'finished' not in open(hb, encoding='utf-8').read():
        raise SystemExit(f'a driver is still running for {d}: {open(hb, encoding="utf-8").read().strip()}')
    args = [sys.executable, '-I', os.path.abspath(__file__), '_run', d, os.path.abspath(steps_file)]
    kw = {}
    if os.name == 'nt':
        # its own process outside the console and the job of the starting session
        flags = 0x00000008 | 0x00000200 | 0x01000000  # DETACHED_PROCESS, NEW_PROCESS_GROUP, BREAKAWAY_FROM_JOB
        try:
            p = subprocess.Popen(args, creationflags=flags, close_fds=True, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except OSError:
            p = subprocess.Popen(args, creationflags=flags & ~0x01000000, close_fds=True, stdin=subprocess.DEVNULL,
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        p = subprocess.Popen(args, start_new_session=True, stdin=subprocess.DEVNULL,
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **kw)
    print(f'driver pid {p.pid}; log {os.path.join(d, "chain.log")}')


def status(d):
    for f in ('heartbeat.txt', 'chain.log'):
        p = os.path.join(d, f)
        if os.path.exists(p):
            print(f'== {f}')
            print(''.join(open(p, encoding='utf-8').readlines()[-12:]).rstrip())
    hb = os.path.join(d, 'heartbeat.txt')
    if os.path.exists(hb):
        age = round(time.time() - os.path.getmtime(hb))
        print(f'heartbeat {age} s old' + ('  <- the driver has stopped' if age > 150 and 'finished' not in open(hb, encoding='utf-8').read() else ''))


if __name__ == '__main__':
    if len(sys.argv) >= 4 and sys.argv[1] == '_run':
        run(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 4 and sys.argv[1] == 'start':
        start(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 3 and sys.argv[1] == 'status':
        status(sys.argv[2])
    else:
        raise SystemExit(__doc__)
