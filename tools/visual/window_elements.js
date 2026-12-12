// The elements of the browser window as a tree, the panels that are built from templates and the
// shadow trees included: one line per element (tag, id, classes), indented by its depth; an
// element with the same names and content as one before it in the same parent is left out. This is
// tools/window-elements.txt, which tools/nova_classic.py reads to find the rules of Firefox that
// meet on one element under different names.
//   scene.py run --fx <version> --rev <commit> --name el --js "$(cat tools/visual/window_elements.js)"
return (async () => {
  const d = w.document;
  for (const t of [...d.querySelectorAll('template')]) {
    if (t.content && t.id) t.replaceWith(t.content);
  }
  await sleep(1500);
  const lines = (e, depth) => {
    const names = [e.localName];
    if (e.id && !/\d\d|^[{\d]/.test(e.id)) names.push('#' + e.id);
    for (const c of [...e.classList].sort()) {
      if (/^-?[a-zA-Z_][-\w]*$/.test(c)) names.push('.' + c);
    }
    const seen = new Set();
    for (const c of [...(e.openOrClosedShadowRoot?.children || []), ...e.children]) {
      if (/^(link|style|script|linkset|command|commandset|key|keyset|stringbundle|template|slot)$/.test(c.localName)) continue;
      seen.add(lines(c, depth + 1));
    }
    return ' '.repeat(depth) + names.join(' ') + '\n' + [...seen].join('');
  };
  return 'ELEMENTS' + JSON.stringify(lines(d.documentElement, 0));
})();
