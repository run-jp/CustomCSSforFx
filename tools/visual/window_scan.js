// Prints the border, outline, shadow, text and background colors and the size of the elements of
// the browser window (normal and private) and of the separate windows (Library, page information,
// About, bookmark, clearing data, page setup, opening a file), with the light and the dark theme.
// nova_scenes.js covers the panels of the browser window; this covers what is drawn with system
// colors in windows of their own. Run it in the two versions and compare with scan_compare.py:
//   python3 -I tools/visual/scene.py run --fx <N> --rev <rev> --name scan --timeout 300 \
//     --js "$(cat tools/visual/window_scan.js)" > <N>.txt
// The prompt windows (commonDialog) are left out: Marionette ends the script when one opens.
return (async () => {
  const { AddonManager } = ChromeUtils.importESModule("resource://gre/modules/AddonManager.sys.mjs");
  const out = ["OUT"];
  const scan = (win, tag) => {
    const seen = new Map();
    const walk = (root, pre) => {
      for (const e of root.querySelectorAll("*")) {
        const s = win.getComputedStyle(e);
        const r = e.getBoundingClientRect();
        const cls = typeof e.className == "string" && e.className ? "." + e.className.trim().split(/\s+/).slice(0, 2).join(".") : "";
        const key = pre + e.localName + (e.id ? "#" + e.id : "") + cls;
        if (r.width && r.height) {
          const sides = ["Top", "Right", "Bottom", "Left"].map(d => parseFloat(s["border" + d + "Width"]) && s["border" + d + "Style"] != "none" ? s["border" + d + "Color"] : "-");
          const v = `border=${sides.join("/")} outline=${s.outlineStyle == "none" ? "-" : s.outlineColor} shadow=${s.boxShadow} color=${s.color} bg=${s.backgroundColor} opacity=${s.opacity} size=${Math.round(r.width)}x${Math.round(r.height)}`;
          const n = (seen.get(key) || 0) + 1;
          seen.set(key, n);
          out.push(`${tag} | ${key}:${n} | ${v}`);
        }
        if (e.openOrClosedShadowRoot) walk(e.openOrClosedShadowRoot, key + ">>");
      }
    };
    walk(win.document, "");
  };
  const F = "chrome,dialog=no,resizable,centerscreen";
  const open = async (tag, url, ...args) => {
    try {
      const x = w.openDialog(url, "", F, ...args);
      await sleep(1800);
      scan(x, tag + " " + url.split("/").pop());
      x.close();
      await sleep(400);
    } catch (e) {
      out.push(`ERROR ${url} ${e}`);
    }
  };
  for (const theme of ["default-theme", "firefox-compact-dark"]) {
    await (await AddonManager.getAddonByID(theme + "@mozilla.org")).enable();
    await sleep(1500);
    scan(w, theme);
    await open(theme, "chrome://browser/content/places/places.xhtml");
    await open(theme, "chrome://browser/content/aboutDialog.xhtml");
    await open(theme, "chrome://browser/content/pageinfo/pageInfo.xhtml", { initialTab: "permTab" });
    await open(theme, "chrome://browser/content/places/bookmarkProperties.xhtml", { action: "add", type: "bookmark", uri: Services.io.newURI("https://example.org/"), title: "x" });
    await open(theme, "chrome://browser/content/sanitize_v2.xhtml", { mode: "sanitizeOnShutdown" });
    await open(theme, "chrome://global/content/printPageSetup.xhtml", {});
    await open(theme, "chrome://mozapps/content/downloads/unknownContentType.xhtml");
    const p = w.OpenBrowserWindow({ private: true });
    await sleep(4000);
    scan(p, theme + " private");
    p.close();
    await sleep(500);
  }
  await (await AddonManager.getAddonByID("default-theme@mozilla.org")).enable();
  return out.join("\n");
})();
