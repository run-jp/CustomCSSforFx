// Collects, for scene.py optcheck, what the checks that need no comparison look at in the state
// @STATE@: 'bookmarks' or 'history' (that sidebar panel open) or 'appmenu' (the app menu open).
//   texts:   screen rectangles (device pixels) of visible text: the toolbox, the sidebar (its
//            documents and their shadow trees, and the text cells of trees) or the app menu
//   fields:  screen rectangles of the input fields and cards of the sidebar panel, and of the panel
//   buttons: the toolbar buttons of the navigation toolbar (box sizes) and the toolbar height
// Python grabs the screen and judges the contrast and the color scheme from the pixels.
return (async () => {
  const STATE = '@STATE@', d = w.document, dpr = w.devicePixelRatio;
  for (const p of d.querySelectorAll('panel, menupopup')) if (p.state == 'open') try { p.hidePopup(); } catch (e) {}
  const out = {state: STATE, dpr, texts: [], fields: [], panel: null, buttons: [], navbar: null};
  const scr = (win, r) => [Math.round((win.mozInnerScreenX + r.x) * dpr), Math.round((win.mozInnerScreenY + r.y) * dpr),
                           Math.round(r.width * dpr), Math.round(r.height * dpr)];
  const inside = (r, b) => r.width > 2 && r.height > 4 && r.x >= b.x - 1 && r.y >= b.y - 1 &&
                           r.x + r.width <= b.x + b.width + 1 && r.y + r.height <= b.y + b.height + 1;
  const shown = (el) => {
    for (let e = el; e; e = e.nodeType == 11 ? e.host : e.parentNode) {
      if (e.nodeType != 1) continue;
      const cs = e.ownerDocument.defaultView.getComputedStyle(e);
      if (!cs || cs.display == 'none' || cs.visibility != 'visible' || parseFloat(cs.opacity) < 0.5) return false;
    }
    return true;
  };
  // most of the rectangle lies inside every ancestor that clips its content (a collapsed menu bar
  // keeps its labels in the layout, cut off by its zero height)
  const unclipped = (el, r) => {
    for (let e = el.parentNode; e; e = e.nodeType == 11 ? e.host : e.parentNode) {
      if (e.nodeType != 1) continue;
      const cs = e.ownerDocument.defaultView.getComputedStyle(e);
      if (!cs || (cs.overflowX == 'visible' && cs.overflowY == 'visible')) continue;
      const b = e.getBoundingClientRect();
      const ix = Math.min(r.x + r.width, b.x + b.width) - Math.max(r.x, b.x), iy = Math.min(r.y + r.height, b.y + b.height) - Math.max(r.y, b.y);
      if (ix <= 0 || iy <= 0 || ix * iy < 0.5 * r.width * r.height) return false;
    }
    return true;
  };
  const label = (el) => (el.id ? '#' + el.id : el.localName + (el.className && typeof el.className == 'string' ? '.' + el.className.trim().split(/\s+/)[0] : ''));
  function texts(root, win, area, bounds, max) {
    const doc = root.ownerDocument || root;
    const walk = (node) => {
      for (const c of node.childNodes) {
        if (out.texts.length >= max) return;
        if (c.nodeType == 3) {
          const s = c.data.trim();
          if (s.length < 2 || !c.parentNode || c.parentNode.nodeType != 1 || !shown(c.parentNode)) continue;
          const rg = doc.createRange();
          rg.selectNodeContents(c);
          for (const r of rg.getClientRects()) if (inside(r, bounds) && unclipped(c.parentNode, r)) out.texts.push({area, what: label(c.parentNode) + ' "' + s.slice(0, 30) + '"', rect: scr(win, r)});
        } else if (c.nodeType == 1) {
          if (c.localName == 'label' && c.hasAttribute('value') && !c.firstChild) {
            const r = c.getBoundingClientRect();
            if (shown(c) && inside(r, bounds) && unclipped(c, r) && c.getAttribute('value').trim().length > 1) out.texts.push({area, what: label(c) + ' "' + c.getAttribute('value').slice(0, 30) + '"', rect: scr(win, r)});
          }
          if (c.shadowRoot) walk(c.shadowRoot);
          walk(c);
        }
      }
    };
    walk(root);
  }
  function trees(doc, win, bounds) {
    for (const t of doc.querySelectorAll('tree')) {
      if (!t.view || !shown(t)) continue;
      const body = t.querySelector('treechildren').getBoundingClientRect();
      for (let row = 0; row < Math.min(t.view.rowCount, 10); row++) for (const col of t.columns) {
        if (!(t.view.getCellText(row, col) || '').trim()) continue;
        const c = t.getCoordsForCellItem(row, col, 'text');
        const r = {x: body.x + c.x, y: body.y + c.y, width: c.width, height: c.height};
        if (inside(r, bounds)) out.texts.push({area: 'sidebar', what: 'tree #' + t.id + ' "' + t.view.getCellText(row, col).slice(0, 30) + '"', rect: scr(win, r)});
      }
    }
  }
  const tb = d.getElementById('navigator-toolbox');
  texts(tb, w, 'toolbox', tb.getBoundingClientRect(), 150);
  if (STATE == 'appmenu') {
    await w.PanelUI.show(); await sleep(1500);
    const v = d.getElementById('appMenu-popup'), r = v.getBoundingClientRect();
    texts(v, w, 'appmenu', r, 400);
    out.panel = scr(w, r);
    return out;
  }
  await w.SidebarController.show(STATE == 'history' ? 'viewHistorySidebar' : 'viewBookmarksSidebar'); await sleep(2500);
  const box = d.getElementById('sidebar-box'), br = box.getBoundingClientRect();
  out.panel = scr(w, br);
  // the old sidebar's header is in the window, the panel in the sidebar <browser>
  texts(box, w, 'sidebar', br, 300);
  const sb = d.getElementById('sidebar'), sw = sb.contentWindow, sd = sb.contentDocument;
  if (sd && sd.documentElement) {
    const vb = {x: 0, y: 0, width: sw.innerWidth, height: sw.innerHeight};
    texts(sd.documentElement, sw, 'sidebar', vb, 500);
    trees(sd, sw, vb);
    const fields = [];
    const walk = (node) => { for (const e of node.querySelectorAll('*')) { if (e.matches('input:not([type=checkbox]):not([type=radio]), moz-card, search-textbox')) fields.push(e); if (e.shadowRoot) walk(e.shadowRoot); } };
    walk(sd);
    for (const e of fields) {
      const r = e.getBoundingClientRect();
      if (r.width > 20 && r.height > 12 && r.y < sw.innerHeight && shown(e)) out.fields.push({what: label(e), rect: scr(sw, {x: r.x, y: r.y, width: r.width, height: Math.min(r.height, sw.innerHeight - r.y)})});
    }
  }
  const nb = d.getElementById('nav-bar');
  out.navbar = Math.round(nb.getBoundingClientRect().height);
  for (const b of nb.querySelectorAll('toolbarbutton.toolbarbutton-1')) {
    if (!shown(b) || b.closest('#urlbar-container, #search-container, toolbarpaletteitem') || b.parentNode.closest('toolbarbutton')) continue;
    const r = b.getBoundingClientRect();
    if (r.width < 4) continue;
    // Firefox pads the first and last item of the toolbar on its outer side: not part of the button's size
    const bcs = w.getComputedStyle(b), extra = Math.abs(parseFloat(bcs.paddingLeft) - parseFloat(bcs.paddingRight));
    const vis = b.querySelector(':scope > .toolbarbutton-badge-stack, :scope > .toolbarbutton-icon');
    const vr = vis ? vis.getBoundingClientRect() : r;
    out.buttons.push({id: b.id || label(b), w: Math.round(r.width - extra), h: Math.round(r.height), iw: Math.round(vr.width), ih: Math.round(vr.height),
                      text: !!b.querySelector(':scope > .toolbarbutton-text') && w.getComputedStyle(b.querySelector(':scope > .toolbarbutton-text')).display != 'none',
                      menu: b.getAttribute('type') == 'menu' || !!b.querySelector(':scope > .toolbarbutton-menu-dropmarker, :scope > dropmarker')});
  }
  return out;
})();
