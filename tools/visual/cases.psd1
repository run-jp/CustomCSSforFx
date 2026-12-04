# Visual check cases: which CCSS options to turn on/off, and what to capture.
# Enable/Disable take a file name under current/css/ without ".css"; prefix the folder
# ("locationbar/icons_colorized") when the same name exists in two folders.
# Theme: an add-on id of a built-in theme (empty = the default "system" theme).
# Tabs: number of tabs (2 of them pinned). Menubar: show the menu bar.
# Scenes: see Shoot-Case.ps1. 'Core' = toolbox, window, appmenu, urlbar, pagecontext, tabcontext, menubar, sidebar.
# 'bmmenu' (the Bookmarks menu, for the menu icons, which no Core scene shows) is in the cases that set menu icons.
# 'appmenusub' (app menu subviews) and 'bmfolders' (a bookmarks toolbar folder, its drop-down and the Bookmarks Toolbar submenu) go with it (2026-12-04).
@{
  Cases = @(
    @{ Name = 'default'; Scenes = @('Core', 'bmmenu', 'appmenusub', 'bmfolders', 'aboutpages')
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
    @{ Name = 'menus'; Menubar = $true; Enable = @('popup_compact_menus', 'context_bfrsb_labels_with_icons', 'menubar_color'); Disable = @('context_bfrsb_labels_without_icons'); Scenes = @('Core', 'bmmenu', 'appmenusub', 'bmfolders')
       Why = 'Menu bar shown, compact menus and a different context menu style: menus are restyled by many files.' }
    @{ Name = 'buttons'; Disable = @('buttons_on_navbar_classic_appearance'); Enable = @('toolbar_mode_icons_and_text', 'custom_backforward_connected_to_location_bar', 'icons_custom_icons_fx3'); Scenes = @('Core')
       Why = 'Text under icons, joined back/forward button and a custom icon set: the toolbar button files.' }
    @{ Name = 'urlbar'; Enable = @('identitybox_colors', 'locationbar/icons_colorized', 'urlbar_border_roundness', 'ac_popup_megabar_title_and_url_two_lines', 'ac_popup_megabar_result_separator'); Disable = @('ac_popup_megabar_title_and_url_50percent_width', 'ac_popup_megabar_compact_results'); Scenes = @('Core')
       Why = 'Address bar and its result list: Firefox rebuilds this part often (megabar, new result rows).' }
    @{ Name = 'sidebar-bars'; Enable = @('sidebar_header_icons_colorized', 'sidebar_items_compact', 'findbar_on_top', 'addonbar_move_bookmarks_toolbar_to_bottom', 'bookmarks_toolbar_multiple_lines'); Scenes = @('Core')
       Why = 'Sidebar, find bar on top and the bookmarks toolbar moved to the bottom: the content-area layout files.' }
    # Options that change the look a lot, taken from a real-world setup (2026-12-04)
    @{ Name = 'winclassic'; Disable = @('buttons_on_navbar_classic_appearance'); Enable = @('buttons_on_navbar_windows_classic_theme_appearance', 'icons_custom_icons_fx45'); Scenes = @('Core', 'bmmenu', 'appmenusub', 'bmfolders')
       Why = 'Windows Classic style toolbar buttons with the Firefox 4.5-era icon set: redraws every toolbar button.' }
    @{ Name = 'transparent'; Disable = @('config/color_variables'); Enable = @('config/color_variables_transparent', 'top_toolbar_colors_tabs_on_top', 'default_tabs_with_colors'); Scenes = @('Core')
       Why = 'Semi-transparent color preset with colored top toolbars and tabs: the color variables reach most of the UI.' }
    @{ Name = 'my-local-setup'; DisableAll = $true; Menubar = $true; Scenes = @('Core', 'bmmenu', 'appmenusub', 'bmfolders')
       Disable = @('config/color_variables')
       Enable = @('config/color_variables_transparent', 'icons_custom_icons_fx45', 'buttons_on_navbar_windows_classic_theme_appearance',
         'whatnew_button_always_hidden', 'firefox_view_button_hidden', 'appbutton_hidden', 'classic_squared_tabs', 'default_tabs_with_colors',
         'tabs_below_navigation_toolbar', 'missing_tab_favicon_restored_default', 'tab_close_always_visible', 'tab_audio_icon_colorized',
         'tab_icon_colors', 'tab_maxwidth', 'bookmark_icons_colorized', 'increase_ui_font_size', 'flex_space_on_navbar_replace_with_separator',
         'statusbar_color', 'notification_old_size', 'popup_compact_menus', 'popup_animation_fade_time_reduced', 'findbar_close_at_findbars_start',
         'close_icon_windows10redv2', 'searchbar_glassplus_indicator_hidden', 'searchbar_go_button_hidden', 'top_toolbar_colors_tabs_on_top',
         'general_toolbar_colors', 'compact_mode_reduce_fontsize', 'identitybox_colors', 'identitybox_replace_search_icon_with_globe',
         'identitybox_padlock_icon_modern', 'locationbar/icons_colorized', 'reader_alternative_icon', 'tracking_protection_alternative_icon',
         'urlbar_icons_aero_appearance', 'starbutton_popup_preview_image_hidden', 'starbutton_alternative_icon_v2',
         'megabar_expanding_breakout_disabled', 'urlbar_background_old_colors', 'ac_popup_megabar_url_and_title_50percent_width',
         'ac_popup_megabar_compact_results', 'ac_popup_megabar_search_engines_hidden')
       Why = "A real-world option set (only the shipped options, not the personal CSS at the end), with the menu bar shown." }
  )
}
