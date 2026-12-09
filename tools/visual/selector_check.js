// Lists the selectors and @media conditions of the profile's CSS that Firefox does not parse.
// A rule with one unparsable selector has no effect at all; an unknown media feature is never true.
//   python3 -I tools/visual/scene.py run --fx <N> --rev <rev> --name selcheck \
//     --js "$(cat tools/visual/selector_check.js)" --x 0 --y 0 --w 10 --h 10
// Prints "selector-check: <count>" and one line per problem: file :: selector or @media. Then
// "shadow-cross: <count>" and the selectors that reach from outside into a shadow tree: they match
// nothing from a user style sheet (only the shadow trees this window has at the time count).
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
  const sels = [];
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
            if (!nested) for (const x of items) sels.push([name, x.trim()]);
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
  // Selectors that reach from outside into a shadow tree: the subject (its ids, classes and type) is
  // only in shadow trees of this window, and a compound before it matches nothing in that tree.
  // User style sheets match a selector inside one tree only, so such a rule has no effect.
  const roots = [];
  const walkRoots = (r) => { for (const el of r.querySelectorAll("*")) if (el.shadowRoot) { roots.push(el.shadowRoot); walkRoots(el.shadowRoot); } };
  walkRoots(document);
  const strip = (c) => {
    let s = c, prev;
    do { prev = s; s = s.replace(/::?[-\w]+(?:\([^()]*\)|(?![-\w(]))/g, (m) => (m == ":root" ? m : "")).replace(/\[[^\[\]]*\]/g, ""); } while (s != prev);
    return s.trim();
  };
  const cross = [];
  for (const [name, item] of sels) {
    if (/:host|::part|::slotted/.test(item)) continue;
    // split at the top-level combinators
    const parts = [];
    let depth = 0, cur = "";
    for (const ch of item.replace(/\s*([>+~])\s*/g, " $1 ")) {
      if (ch == "(" || ch == "[") depth++;
      else if (ch == ")" || ch == "]") depth--;
      if (depth == 0 && /[\s>+~]/.test(ch)) { if (cur.trim()) parts.push(cur.trim()); cur = ""; } else cur += ch;
    }
    if (cur.trim()) parts.push(cur.trim());
    const compounds = parts.filter((x) => !/^[>+~]$/.test(x)).map(strip);
    if (compounds.length < 2) continue;
    const subject = compounds[compounds.length - 1];
    if (!subject || !/[#.]/.test(subject)) continue;
    let inLight, inShadow;
    try {
      inLight = document.querySelector(subject);
      inShadow = roots.filter((r) => r.querySelector(subject));
    } catch (e) { continue; }
    if (inLight || !inShadow.length) continue;
    const before = compounds.slice(0, -1).filter((x) => x);
    const outside = inShadow.every((r) => before.some((a) => { try { return a == ":root" || !r.querySelector(a); } catch (e) { return false; } }));
    if (outside) cross.push(`${name} :: ${item.slice(0, 200)} (subject in the shadow tree of ${[...new Set(inShadow.map((r) => r.host.id || r.host.localName))].slice(0, 3).join(", ")})`);
  }
  return `selector-check: ${out.length}\n` + out.join("\n") + `\nshadow-cross: ${cross.length}\n` + cross.join("\n");
})();
