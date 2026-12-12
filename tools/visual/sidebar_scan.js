// Prints the place, the size and the colors of the parts of every sidebar panel (bookmarks, history,
// synced tabs, customize, passwords, an extension). Positions are from the corner of #sidebar-box,
// so the header compares whether it is a part of the window or of the panel's page.
// Run it in the two versions and compare the outputs by name (the order and the wrappers differ):
//   python3 -I tools/visual/scene.py run --fx <N> --rev <rev> --name scan --timeout 120 \
//     --js "$(cat tools/visual/sidebar_scan.js)" > <N>.txt
return (async () => {
  const out = ["OUT"];
  const { AddonManager } = ChromeUtils.importESModule("resource://gre/modules/AddonManager.sys.mjs");
  const dir = PathUtils.join(PathUtils.tempDir, "ccss-sidebar-scan");
  await IOUtils.makeDirectory(dir, { ignoreExisting: true });
  await IOUtils.writeJSON(PathUtils.join(dir, "manifest.json"), {
    manifest_version: 2, name: "Side test", version: "1.0",
    sidebar_action: { default_panel: "p.html", default_title: "Side test", open_at_install: false },
    browser_specific_settings: { gecko: { id: "side@test.invalid" } },
  });
  await IOUtils.writeUTF8(PathUtils.join(dir, "p.html"), "<!DOCTYPE html><body><p>panel</p></body>");
  const addon = await AddonManager.installTemporaryAddon(await IOUtils.getFile(dir));
  await sleep(1500);
  const extension = [...w.SidebarController.sidebars.keys()].find(k => k.endsWith("-sidebar-action"));
  const box = w.document.getElementById("sidebar-box");
  for (const cmd of ["viewBookmarksSidebar", "viewHistorySidebar", "viewTabsSidebar", "viewCustomizeSidebar", "viewCPMSidebar", extension]) {
    await w.SidebarController.show(cmd);
    await sleep(2500);
    const b = box.getBoundingClientRect();
    const line = (e, x, y) => {
      const r = e.getBoundingClientRect(), s = (e.ownerDocument.defaultView || w).getComputedStyle(e);
      if (!r.width || !r.height) return;
      const name = e.localName + (e.id ? "#" + e.id : "") + [...e.classList].slice(0, 2).map(c => "." + c).join("");
      out.push([cmd, name, `x ${Math.round(r.x + x)} y ${Math.round(r.y + y)} w ${Math.round(r.width)} h ${Math.round(r.height)}`,
        s.color, s.backgroundColor, s.fontSize, `${s.outlineWidth} ${s.outlineStyle} ${s.borderRadius}`].join(" | "));
    };
    const walk = (root, x, y) => {
      for (const queue = [root]; queue.length;) {
        for (const e of queue.shift().children) {
          if (/^(link|style|script|br|head)$/i.test(e.localName)) continue;
          line(e, x, y);
          if (e.shadowRoot) queue.push(e.shadowRoot);
          queue.push(e);
        }
      }
    };
    const header = w.document.getElementById("sidebar-panel-header"), panel = w.document.getElementById("sidebar");
    if (header) {
      line(header, -b.x, -b.y);
      if (header.shadowRoot && header.getBoundingClientRect().height) walk(header.shadowRoot, -b.x, -b.y);
    }
    line(panel, -b.x, -b.y);
    const r = panel.getBoundingClientRect();
    walk(panel.contentDocument.documentElement, r.x - b.x, r.y - b.y);
  }
  w.SidebarController.hide();
  await addon.uninstall();
  await IOUtils.remove(dir, { recursive: true });
  return out.join("\n");
})();
