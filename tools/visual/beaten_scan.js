// Lists the declarations of the nova_classic_* modules that beat a more specific rule of Firefox:
// for every element of the document (hidden parts, shadow trees and frames included) and for the
// controls also with :hover, :focus-visible and :active, the module's !important value of a
// property is compared with the value Firefox's own rules (without the Nova branches) give the
// element. Needs chrome privileges: beaten_scan.py runs it.
const NOVA = /nova\.enabled|enableNova/, out = new Map();
const isNova = r => { // in a Nova branch (@media, @import, or a Nova token sheet)
  for (let x = r; x; x = x.parentRule) {
    const c = x.conditionText || '';
    if (NOVA.test(c) && !/not[^)]*nova/i.test(c)) return true;
  }
  for (let s = r.parentStyleSheet; s; s = s.parentStyleSheet) {
    const c = (s.media && s.media.mediaText) || '';
    if (/nova/i.test(s.href || '') && !/nova_classic/.test(s.href)) return true;
    if (NOVA.test(c) && !/not[^)]*nova/i.test(c)) return true;
  }
  return false;
};
const info = new Map();
const infoOf = r => {
  let i = info.get(r);
  if (!i) {
    const href = (r.parentStyleSheet && r.parentStyleSheet.href) || '';
    const mine = /nova_classic_appearance/.test(href), user = /\/chrome\/(css|config)\//.test(href) && /^file:/.test(href);
    const d = new Map();
    for (let n = 0; n < r.style.length; n++) {
      const p = r.style[n];
      if (!p.startsWith('--')) d.set(p, [r.style.getPropertyValue(p), r.style.getPropertyPriority(p)]);
    }
    let sel = r.selectorText || '';
    for (let x = r.parentRule; x; x = x.parentRule) if (x.selectorText) sel = x.selectorText + ' { ' + sel;
    info.set(r, i = {href: href.replace(/^.*\//, ''), mine, user, nova: !user && isNova(r), d, sel: sel.replace(/\s+/g, ' ')});
  }
  return i;
};
const norm = s => s.replace(/:root\[mozdisallowselectionprint\]|:where\(|:is\(|[\s()&{}]/g, '').replace(/:not\([^)]*\)/g, '');
const state = (e, name) => {
  let rules;
  try { rules = InspectorUtils.getMatchingCSSRules(e); } catch (x) { return; }
  const list = [...rules].map(infoOf), win = new Map();
  for (const i of list) if (i.mine) for (const [p, v] of i.d) if (v[1]) win.set(p, [v[0], i]);
  if (!win.size) return;
  for (const [p, [v, i]] of win) {
    let best = null, imp = false;
    for (const j of list) {
      if (j.user || j.nova || !j.d.has(p)) continue;
      const w = j.d.get(p);
      if (w[1] || !imp) { best = [w[0], j]; imp = imp || !!w[1]; }
    }
    if (!best || best[0] === v || !best[0] || !best[1].href) continue;
    if (norm(best[1].sel).split(',').some(s => s && norm(i.sel).includes(s))) continue; // the same rule, another value on purpose
    const k = [i.href, i.sel.slice(0, 170), p + ': ' + v, best[1].href, best[1].sel.slice(-170), best[0]].join(' | ');
    let o = out.get(k);
    if (!o) out.set(k, o = {n: 0, states: new Set(), e: e.localName + (e.id ? '#' + e.id : '') + (typeof e.className == 'string' && e.className ? '.' + e.className.trim().split(/\s+/).join('.') : '')});
    o.n++; o.states.add(name);
  }
};
const CONTROL = 'button,a,input,select,textarea,summary,[tabindex],[role="tab"],[role="button"],toolbarbutton,menuitem,menu,menulist,richlistitem,label';
const walk = root => {
  for (const e of root.querySelectorAll('*')) {
    state(e, 'base');
    if (e.matches(CONTROL)) {
      for (const s of [[':hover'], [':focus', ':focus-visible'], [':hover', ':active']]) {
        for (const x of s) InspectorUtils.addPseudoClassLock(e, x);
        state(e, s[s.length - 1]);
        InspectorUtils.clearPseudoClassLocks(e);
      }
    }
    const sh = e.openOrClosedShadowRoot;
    if (sh) walk(sh);
    if (/^(iframe|browser|frame)$/.test(e.localName)) { try { if (e.contentDocument && e.contentDocument.documentURI.startsWith('chrome:')) walk(e.contentDocument); } catch (x) {} }
  }
};
walk(document);
return [...out].map(([k, o]) => o.n + ' | ' + [...o.states].join(' ') + ' | ' + o.e.slice(0, 120) + ' | ' + k);
