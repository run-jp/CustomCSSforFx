# Visual check cases: which CCSS options to turn on/off, and what to capture.
# Enable/Disable take a file name under current/css/ without ".css"; prefix the folder
# ("locationbar/icons_colorized") when the same name exists in two folders.
# Theme: an add-on id of a built-in theme (empty = the default "system" theme).
# Tabs: number of tabs (2 of them pinned). Menubar: show the menu bar.
# Scenes: see Shoot-Case.ps1. 'Core' = toolbox, window, appmenu, urlbar, pagecontext, tabcontext, menubar, sidebar.
@{
  Cases = @(
    @{ Name = 'default'; Scenes = @('Core', 'aboutpages')
       Why = 'The shipped userChrome.css as is. Most users start here and change only a few lines.' }
    @{ Name = 'dark'; Theme = 'firefox-compact-dark@mozilla.org'; Scenes = @('Core', 'aboutpages')
       Why = 'Same options with the built-in Dark theme: the color variables take a different branch.' }
    @{ Name = 'alpenglow'; Theme = 'firefox-alpenglow@mozilla.org'; Scenes = @('Core', 'aboutpages')
       Why = 'A theme with images and its own colors (lwtheme). Many CCSS rules have :-moz-lwtheme variants.' }
    @{ Name = 'bare'; DisableAll = $true; Scenes = @('Core')
       Why = 'Every option off: only the config variables and the base rules. Shows what CCSS itself changes.' }
    @{ Name = 'tabs-photon'; Disable = @('classic_squared_tabs', 'tab_close_always_visible'); Enable = @('default_tabs_photon', 'tab_close_show_on_hover_only'); Scenes = @('Core')
       Why = 'Firefox-style tabs instead of the classic squared ones; the tab-style files break most often.' }
    @{ Name = 'tabs-compact'; Disable = @('classic_squared_tabs'); Enable = @('default_tabs_reduce_height', 'default_tabs_reduce_spaces', 'default_tabs_no_tab_line'); Scenes = @('Core')
       Why = 'Firefox tabs made smaller: these files copy Firefox sizes and drift when Firefox changes them.' }
    @{ Name = 'tabs-below'; Enable = @('tabs_below_navigation_toolbar'); Scenes = @('Core')
       Why = 'Tabs under the navigation toolbar: a popular layout that depends on the toolbox order.' }
    @{ Name = 'tabs-multirow'; Enable = @('tabs_multiple_lines'); Tabs = 30; Scenes = @('Core')
       Why = 'Several rows of tabs: one of the most requested options, and it reaches into the tab strip internals.' }
    @{ Name = 'menus'; Menubar = $true; Enable = @('popup_compact_menus', 'context_bfrsb_labels_with_icons', 'menubar_color'); Disable = @('context_bfrsb_labels_without_icons'); Scenes = @('Core')
       Why = 'Menu bar shown, compact menus and a different context menu style: menus are restyled by many files.' }
    @{ Name = 'buttons'; Disable = @('buttons_on_navbar_classic_appearance'); Enable = @('toolbar_mode_icons_and_text', 'custom_backforward_connected_to_location_bar', 'icons_custom_icons_fx3'); Scenes = @('Core')
       Why = 'Text under icons, joined back/forward button and a custom icon set: the toolbar button files.' }
    @{ Name = 'urlbar'; Enable = @('identitybox_colors', 'locationbar/icons_colorized', 'urlbar_border_roundness', 'ac_popup_megabar_title_and_url_two_lines', 'ac_popup_megabar_result_separator'); Disable = @('ac_popup_megabar_title_and_url_50percent_width', 'ac_popup_megabar_compact_results'); Scenes = @('Core')
       Why = 'Address bar and its result list: Firefox rebuilds this part often (megabar, new result rows).' }
    @{ Name = 'sidebar-bars'; Enable = @('sidebar_header_icons_colorized', 'sidebar_items_compact', 'findbar_on_top', 'addonbar_move_bookmarks_toolbar_to_bottom', 'bookmarks_toolbar_multiple_lines'); Scenes = @('Core')
       Why = 'Sidebar, find bar on top and the bookmarks toolbar moved to the bottom: the content-area layout files.' }
  )
}
