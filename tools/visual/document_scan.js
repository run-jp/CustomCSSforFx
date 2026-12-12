// Prints the computed style of every element of the browser window's document, whether it is shown
// or not: closed panels and popups, the panels that are built from templates, hidden parts and the
// shadow trees, with the light and the dark theme. nova_scenes.js compares what it can open; this
// finds wrong values in the panels no scene opens. Run it in the two versions and compare with
// scan_compare.py:
//   python3 -I tools/visual/scene.py run --fx <N> --rev <rev> --name scan --timeout 300 \
//     --js "$(cat tools/visual/document_scan.js)" > <N>.txt
return (async () => {
  const { AddonManager } = ChromeUtils.importESModule("resource://gre/modules/AddonManager.sys.mjs");
  const d = w.document;
  const out = ["OUT"];
  for (const t of [...d.querySelectorAll("template")]) {
    if (t.content && t.id) t.replaceWith(t.content);
  }
  await sleep(1500);
  for (const e of d.querySelectorAll("menuitem, menu")) {
    try { e.render?.(); } catch (x) {}
  }
  await sleep(1000);
  const sides = (s, name, end = "") => ["Top", "Right", "Bottom", "Left"].map(x => s[name + x + end]).join("/");
  // profile folders differ between the two versions; a minimum size of a flex item says auto or 0px
  const url = v => v.replace(/url\("[^"]*\/([^"\/]*)"\)/g, "url($1)");
  const min = v => (v == "auto" ? "0px" : v);
  const scan = tag => {
    const seen = new Set();
    const walk = (root, pre) => {
      for (const e of root.querySelectorAll("*")) {
        if (/^(link|style|script|linkset|command|commandset|key|keyset|template|stringbundle)$/.test(e.localName)) continue;
        // the path from the nearest element with an id
        const path = [];
        for (let x = e; x && x != d.documentElement && path.length < 6; x = x.parentElement) {
          path.unshift(x.localName + (x.id ? "#" + x.id : x.classList.length ? "." + [...x.classList].slice(0, 3).join(".") : ""));
          if (x.id) break;
        }
        const key = pre + path.join(">");
        if (!seen.has(key)) {
          seen.add(key);
          const s = w.getComputedStyle(e);
          const bs = sides(s, "border", "Style").split("/");
          const v = {
            display: s.display, position: s.position, margin: sides(s, "margin"), padding: sides(s, "padding"),
            "border-width": sides(s, "border", "Width"),
            "border-color": ["Top", "Right", "Bottom", "Left"]
              .map((x, i) => (bs[i] == "none" || parseFloat(s["border" + x + "Width"]) == 0 ? "-" : s["border" + x + "Color"])).join(";"),
            radius: [s.borderTopLeftRadius, s.borderTopRightRadius, s.borderBottomRightRadius, s.borderBottomLeftRadius].join("/"),
            outline: s.outlineStyle == "none" ? "-" : `${s.outlineWidth} ${s.outlineColor}`,
            "min-size": min(s.minWidth) + "/" + min(s.minHeight), "max-size": s.maxWidth + "/" + s.maxHeight,
            gap: s.rowGap.replace("normal", "0px") + "/" + s.columnGap.replace("normal", "0px"),
            flex: `${s.flexGrow}/${s.flexShrink}/${s.flexDirection}/${s.flexWrap}/${s.order}`,
            align: `${s.alignItems}/${s.alignSelf}/${s.justifyContent}/${s.textAlign}`,
            "font-size": s.fontSize, "font-weight": s.fontWeight, "line-height": s.lineHeight, "white-space": s.whiteSpace,
            "text-decoration": s.textDecorationLine, visibility: s.visibility,
            color: s.color, fill: s.fill, "fill-opacity": s.fillOpacity, bg: s.backgroundColor, "bg-image": url(s.backgroundImage),
            icon: url(s.listStyleImage), shadow: s.boxShadow,
          };
          // the popups change their opacity when they open
          if (!/^(panel|menupopup|tooltip)$/.test(e.localName)) v.opacity = s.opacity;
          out.push(`${tag} | ${key} | ${Object.entries(v).map(([k, x]) => `${k}=${x}`).join(" ")}`);
        }
        if (e.openOrClosedShadowRoot) walk(e.openOrClosedShadowRoot, key + ">>");
      }
    };
    walk(d, "");
  };
  const theme = async id => {
    const a = await AddonManager.getAddonByID(id);
    await a.enable();
    await sleep(2500);
  };
  scan("light");
  await theme("firefox-compact-dark@mozilla.org");
  scan("dark");
  await theme("default-theme@mozilla.org");
  return out.join("\n");
})();
