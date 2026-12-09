// Lists the selectors and @media conditions of the profile's CSS that Firefox does not parse.
// A rule with one unparsable selector has no effect at all; an unknown media feature is never true.
//   python3 -I tools/visual/scene.py run --fx <N> --rev <rev> --name selcheck \
//     --js "$(cat tools/visual/selector_check.js)" --x 0 --y 0 --w 10 --h 10
// Prints "selector-check: <count>" and one line per problem: file :: selector or @media.
return (async () => {
  const root = Services.dirsvc.get("UChrm", Ci.nsIFile).path;
  const files = [];
  const walk = async (d) => {
    for (const c of await IOUtils.getChildren(d)) {
      const st = await IOUtils.stat(c);
      if (st.type == "directory") await walk(c);
      else if (c.endsWith(".css")) files.push(c);
    }
  };
  await walk(root);
  const out = [];
  for (const fn of files.sort()) {
    const name = fn.slice(root.length + 1).replace(/\\/g, "/");
    const t = (await IOUtils.readUTF8(fn)).replace(/\/\*[\s\S]*?\*\//g, (m) => m.replace(/[^\n]/g, " "));
    const stack = [];
    let seg = 0;
    for (let i = 0; i < t.length; i++) {
      const c = t[i];
      if (c == "{") {
        const pre = t.slice(seg, i).trim().replace(/\s+/g, " ");
        stack.push(pre);
        const inKeyframes = stack.some((p) => p.startsWith("@keyframes"));
        if (pre.startsWith("@media")) {
          const cond = pre.slice(6).trim();
          // An unknown feature does not make the query invalid; it is never true and its not() is never true either.
          for (const m of cond.matchAll(/\(\s*([-\w]+)\s*(?::\s*([^()]+?))?\s*\)/g)) {
            const q = m[2] === undefined ? `(${m[1]})` : `(${m[1]}: ${m[2]})`;
            if (!window.matchMedia(q).matches && !window.matchMedia(`not ${q}`).matches) out.push(`${name} :: @media ${q}`);
          }
        } else if (pre && !pre.startsWith("@") && !inKeyframes) {
          try {
            const nested = stack.slice(0, -1).some((p) => p && !p.startsWith("@"));
            // a nested selector may start with a combinator (relative to the parent rule), in each item of the list
            const items = [];
            let depth = 0, from = 0;
            for (let k = 0; k < pre.length; k++) {
              if (pre[k] == "(") depth++;
              else if (pre[k] == ")") depth--;
              else if (pre[k] == "," && depth == 0) { items.push(pre.slice(from, k)); from = k + 1; }
            }
            items.push(pre.slice(from));
            const sel = items.map((x) => (nested && /^\s*[>+~]/.test(x) ? ":root " + x.trim() : x)).join(",");
            document.querySelector(sel.replace(/&/g, ":root"));
          } catch (e) {
            out.push(`${name} :: ${pre.slice(0, 200)}`);
          }
        }
        seg = i + 1;
      } else if (c == "}") {
        stack.pop();
        seg = i + 1;
      } else if (c == ";") {
        seg = i + 1;
      }
    }
  }
  return `selector-check: ${out.length}\n` + out.join("\n");
})();
