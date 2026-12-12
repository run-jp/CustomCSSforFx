// Prints, for the toolbars, the tabs, the sidebar and the bookmarks, what nova_scenes.js does not
// cover: the sizes with each density (normal, compact, touch), with a tab group, pinned and
// container tabs and a split view open, and the color and opacity of every toolbar button, panel
// button and bookmark (and of the buttons of the Library) when it is disabled.
// Run it in the two versions and compare the outputs with scan_compare.py, for the horizontal,
// the collapsed and the expanded vertical tab strip (the --pref options of nova_scenes.js):
//   python3 -I tools/visual/scene.py run --fx <N> --rev <rev> --name scan --timeout 120 \
//     --js "$(cat tools/visual/state_scan.js)" > <N>.txt
return (async () => {
  const out = ["OUT"];
  const vertical = Services.prefs.getBoolPref("sidebar.verticalTabs", false);
  if (vertical && !Services.prefs.getBoolPref("sidebar.expandOnHover", true)) {
    w.SidebarController._state.launcherExpanded = true;
  }
  const gb = w.gBrowser;
  const add = (url, userContextId = 0) => gb.addTrustedTab(url, { userContextId });
  const tabs = [add("about:robots", 1), add("about:robots", 1), add("about:robots", 2), add("about:robots"), add("about:mozilla")];
  await sleep(800);
  gb.selectedTab = tabs[0];
  const group = gb.addTabGroup([tabs[4]], { label: "abc", color: "blue" });
  gb.addTabSplitView([tabs[0], tabs[1]]);
  gb.pinTab(tabs[2]);
  await w.SidebarController.show("viewBookmarksSidebar");
  await sleep(1500);

  const name = e => e.localName + (e.id ? "#" + e.id : "") + [...e.classList].slice(0, 2).map(c => "." + c).join("");
  const scan = (win, roots, tag, values) => {
    const seen = new Map();
    for (const [root, pre, query] of roots) {
      for (const e of root.querySelectorAll(query)) {
        const v = values(win, e);
        if (!v) {
          continue;
        }
        const key = pre + name(e);
        seen.set(key, (seen.get(key) || 0) + 1);
        out.push(`${tag} | ${key}:${seen.get(key)} | ${v}`);
      }
    }
  };
  const sizes = (win, e) => {
    const s = win.getComputedStyle(e);
    const r = e.getBoundingClientRect();
    return r.width && r.height
      ? `padding=${s.padding} margin=${s.margin} radius=${s.borderRadius} font=${s.fontSize} size=${r.width.toFixed(1)}x${r.height.toFixed(1)}`
      : "";
  };
  const boxes = "#toolbar-menubar, #main-menubar > menu, #TabsToolbar, #nav-bar, #PersonalToolbar, #PersonalToolbar *, #urlbar, " +
    ".urlbar-input-container, #sidebar-main, #sidebar-box, #sidebar-header, #sidebar-header *, #tabbrowser-tabs, #tabbrowser-tabs *, " +
    "toolbarbutton.toolbarbutton-1, toolbarbutton.toolbarbutton-1 > *";
  for (const [density, value] of [["normal", 0], ["compact", 1], ["touch", 2]]) {
    Services.prefs.setIntPref("browser.uidensity", value);
    await sleep(1200);
    const main = w.document.querySelector("sidebar-main");
    scan(w, [[w.document, "", boxes], ...(main?.shadowRoot ? [[main.shadowRoot, "sidebar-main>>", "*"]] : [])], density, sizes);
  }
  Services.prefs.clearUserPref("browser.uidensity");
  w.SidebarController.hide();
  await w.PanelUI.show();
  await sleep(1000);

  const disabled = (win, e) => {
    const had = e.hasAttribute("disabled");
    e.setAttribute("disabled", "true");
    const s = win.getComputedStyle(e);
    const icon = e.querySelector(".toolbarbutton-icon");
    const text = e.querySelector(".toolbarbutton-text");
    const v = `color=${s.color} opacity=${s.opacity}` +
      ` icon=${icon ? win.getComputedStyle(icon).opacity : "-"} text=${text ? win.getComputedStyle(text).color : "-"}`;
    if (!had) {
      e.removeAttribute("disabled");
    }
    return v;
  };
  scan(w, [[w.document, "", "toolbarbutton"]], "disabled", disabled);
  w.PanelUI.hide();
  const lib = w.openDialog("chrome://browser/content/places/places.xhtml", "", "chrome,dialog=no,resizable,centerscreen");
  await sleep(1800);
  scan(lib, [[lib.document, "", "toolbarbutton"]], "disabled Library", disabled);
  lib.close();
  await gb.removeTabGroup(group);
  for (const t of tabs) {
    if (t.isConnected) {
      gb.removeTab(t);
    }
  }
  return out.join("\n");
})();
