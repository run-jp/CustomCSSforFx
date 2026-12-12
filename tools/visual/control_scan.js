// The colors, lines, shadows and spaces of every element of a document, and of the controls also in
// their states (:hover, :focus-visible, :active, disabled), ::before and ::after, shadow trees, hidden parts and chrome: frames included. Run by
// beaten_scan.py --script control_scan.js with two Firefox versions; compare with control_compare.py.
const PROPS = ['color', 'background-color', 'background-image', 'border-top-color', 'border-right-color', 'border-bottom-color', 'border-left-color',
               'border-top-width', 'border-bottom-width', 'border-left-width', 'border-top-style', 'border-top-left-radius', 'border-bottom-right-radius',
               'outline-color', 'outline-style', 'outline-width', 'outline-offset', 'box-shadow', 'fill', 'stroke', 'opacity', 'text-decoration-line', 'filter',
               'display', 'padding-top', 'padding-left', 'padding-right', 'padding-bottom', 'margin-top', 'margin-left', 'margin-right', 'margin-bottom',
               'font-size', 'font-weight', 'line-height', 'row-gap', 'column-gap', 'min-height', 'height', 'width', 'list-style-image',
               'content', 'flex-direction', 'flex-wrap', 'align-items', 'align-self', 'justify-content', 'flex-grow', 'flex-shrink', 'order', 'text-align', 'position', 'max-width',
               'background-size', 'background-position', 'mask-image', 'transform', 'cursor', 'visibility', '-moz-context-properties'];
const CONTROL = 'button,a,input,select,textarea,summary,[tabindex],[role="tab"],[role="button"],[role="option"],toolbarbutton,menuitem,menu,menulist,richlistitem,label,checkbox,radio,treecol,.tab-background,.tab-content,image';
const out = new Map();
const name = e => e.localName + (e.id && !/\d{2}/.test(e.id) ? '#' + e.id : '') + (e.getAttribute('class') ? '.' + e.getAttribute('class').trim().split(/\s+/).sort().join('.') : '')
  + (e.getAttribute('type') ? '[type=' + e.getAttribute('type') + ']' : '');
const where = e => { const r = []; for (let x = e.parentElement || e.getRootNode().host; x && r.length < 2; x = x.parentElement || x.getRootNode().host) if (x.id || x.getRootNode() != e.getRootNode()) r.unshift(x.localName + (x.id ? '#' + x.id : '')); return r.join(' '); };
// transitions would give the value of the state before: end them
const read = (e, pseudo = null) => { const c = e.ownerDocument.defaultView.getComputedStyle(e, pseudo); c.color; for (const a of e.getAnimations()) { try { a.finish(); } catch (x) {} } return PROPS.map(p => {
  const v = c.getPropertyValue(p);
  if (/^border-(\w+)-color$/.test(p) && c.getPropertyValue(p.replace('color', 'width')) == '0px') return '-';
  if (/^outline-(color|width|offset)$/.test(p) && c.outlineStyle == 'none') return '-';
  return v; }); };
const walk = root => {
  for (const e of root.querySelectorAll('*')) {
    {
      const k = where(e) + ' > ' + name(e);
      if (!out.has(k) && out.size < 12000) {
        const r = {};
        const states = !e.matches(CONTROL) ? [['base', []]] : [['base', []], [':hover', [':hover']], [':focus-visible', [':focus', ':focus-visible']], [':active', [':hover', ':active']]];
        for (const [s, l] of states) {
          // the state of the control and of what stands around it up to the button (a close button in a tab)
          for (const x of l) InspectorUtils.addPseudoClassLock(e, x);
          r[s] = read(e);
          InspectorUtils.clearPseudoClassLocks(e);
        }
        // what stands before and after it; null when nothing does
        for (const x of ['::before', '::after']) r[x] = /^(none|normal)$/.test(e.ownerDocument.defaultView.getComputedStyle(e, x).content) ? null : read(e, x);
        if (e.matches('toolbarbutton,menuitem,menu,menulist,button,input,select,textarea,checkbox,radio,richlistitem') && !e.hasAttribute('disabled')) {
          e.setAttribute('disabled', 'true');
          r.disabled = read(e);
          e.removeAttribute('disabled');
        }
        out.set(k, r);
      }
    }
    const sh = e.openOrClosedShadowRoot;
    if (sh) walk(sh);
    if (/^(iframe|browser|frame)$/.test(e.localName)) { try { if (e.contentDocument && e.contentDocument.documentURI.startsWith('chrome:')) walk(e.contentDocument); } catch (x) {} }
  }
};
walk(document);
return [...out].map(([k, r]) => JSON.stringify([k, r]));
