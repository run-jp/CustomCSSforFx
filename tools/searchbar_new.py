# usage: searchbar_new.py <CCSS current/>
# Adds rules for the new search bar (<moz-urlbar id="searchbar-new">, pref
# browser.search.widget.new, Nightly default from Fx148, release default from Fx149)
# next to the old #searchbar ones. The new bar is built like the URL bar:
# #searchbar-new > .urlbar-background, .urlbar-input-container, .urlbar-go-button.
# The old rules stay: they still apply while the old search bar exists.
import os,sys
R=[
 ('css/locationbar/urlbar_restore_visible_border.css',
  '#searchbar:not(:focus-within) {',
  '#searchbar:not(:focus-within),\n#searchbar-new:not([focused]) > .urlbar-background {'),
 ('css/locationbar/icons_colorized.css',
  '#searchbar .search-go-button {',
  '#searchbar .search-go-button,\n#searchbar-new .urlbar-go-button {'),
 ('css/locationbar/icons_colorized.css',
  '#searchbar .search-go-button:-moz-any(:hover,:hover:active,[open])  {',
  '#searchbar .search-go-button:-moz-any(:hover,:hover:active,[open])  {\n  filter: brightness(1.25) !important;\n}\n#searchbar-new .urlbar-go-button:is(:hover,:hover:active,[open]) {'),
 ('css/locationbar/compact_mode_reduce_fontsize.css',
  ':is(.searchbar-textbox, #urlbar,#searchbar) {', ':is(.searchbar-textbox, #urlbar,#searchbar,#searchbar-new) {'),
 ('css/locationbar/urlbar_background_color_dark.css',
  '.urlbarView-body-inner, #searchbar, .searchbar-textbox) {', '.urlbarView-body-inner, #searchbar, .searchbar-textbox, #searchbar-new > .urlbar-background) {'),
 ('css/locationbar/urlbar_background_color_dark.css',
  ':is(#urlbar, #searchbar, .searchbar-textbox) ::-moz-selection {', ':is(#urlbar, #searchbar, .searchbar-textbox, #searchbar-new) ::-moz-selection {'),
 ('css/locationbar/urlbar_background_color.css',
  ':is(#urlbar-search-mode-indicator,:is(#urlbar-background, #urlbar > .urlbar-background),#searchbar) {',
  ':is(#urlbar-search-mode-indicator,:is(#urlbar-background, #urlbar > .urlbar-background),#searchbar,#searchbar-new > .urlbar-background) {'),
 ('css/locationbar/urlbar_background_color.css',
  ':root[lwtheme]:not([privatebrowsingmode]) #searchbar,\n', ':root[lwtheme]:not([privatebrowsingmode]) #searchbar,\n:root[lwtheme]:not([privatebrowsingmode]) #searchbar-new,\n'),
 ('css/locationbar/urlbar_background_color.css',
  ':is(#urlbar,#urlbar-search-mode-indicator,:is(#urlbar-background, #urlbar > .urlbar-background),#searchbar) {',
  ':is(#urlbar,#urlbar-search-mode-indicator,:is(#urlbar-background, #urlbar > .urlbar-background),#searchbar,#searchbar-new) {'),
 ('css/locationbar/urlbar_border_roundness.css',
  '#searchbar, .searchbar-textbox {', '#searchbar, .searchbar-textbox,\n#searchbar-new, #searchbar-new > .urlbar-background {'),
 ('css/toolbars/searchbar_on_menubar_fix.css',
  '#toolbar-menubar #searchbar {', '#toolbar-menubar :is(#searchbar, #searchbar-new) {'),
 ('css/generalui/increase_ui_font_size.css',
  'toolbar :is(.searchbar-textbox, #urlbar,#searchbar),', 'toolbar :is(.searchbar-textbox, #urlbar,#searchbar,#searchbar-new),'),
 ('css/generalui/increase_ui_font_size.css',
  '#searchbar,\n.searchbar-textbox {', '#searchbar,\n#searchbar-new,\n.searchbar-textbox {'),
 ('css/generalui/searchbar_go_button_hidden.css',
  '.searchbar-textbox .search-go-button {', '.searchbar-textbox .search-go-button,\n#searchbar-new .urlbar-go-button {'),
]
for f in ('css/toolbars/addonbar_move_bookmarks_toolbar_to_bottom.css','css/toolbars/addonbar_move_bookmarks_toolbar_to_bottom_fx128-fx132.css',
          'css/toolbars/additional_bookmarks_toolbar_below_navbar.css','css/toolbars/additional_bookmarks_toolbar_below_navbar_fx128-fx132.css'):
    R.append((f,':is(#urlbar-container, #urlbar, #search-container, #searchbar)',':is(#urlbar-container, #urlbar, #search-container, #searchbar, #searchbar-new)'))
for f,a,b in R:
    p=os.path.join(sys.argv[1],f); t=open(p,encoding='utf-8').read()
    if a not in t: sys.exit('not found in %s: %r'%(f,a))
    open(p,'w',encoding='utf-8').write(t.replace(a,b,1)); print('ok',f)
