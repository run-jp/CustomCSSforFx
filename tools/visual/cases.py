# Visual check cases: which CCSS options to turn on/off, and what to capture.
# enable/disable take a file name under current/css/ without ".css"; prefix the folder
# ("locationbar/icons_colorized") when the same name exists in two folders.
# theme: an add-on id of a built-in theme (none = the default "system" theme).
# tabs: number of tabs (2 of them pinned; default 5). menubar: show the menu bar.
# prefs: 'name=value' lines added to user.js for the case (as shoot.py --pref).
# scenes: see shoot_case.py. 'Core' = toolbox, window, appmenu, urlbar, pagecontext, tabcontext, menubar, sidebar,
# securepage (the address bar of a page with a valid certificate: the padlock and the colors of a secure page).
# 'bmmenu' (the Bookmarks menu, for the menu icons, which no Core scene shows) is in the cases that set menu icons.
# 'appmenusub' (app menu subviews) and 'bmfolders' (a bookmarks toolbar folder, its drop-down and the
# Bookmarks Toolbar submenu) go with it (2026-12-04).

CORE = ['toolbox', 'window', 'appmenu', 'urlbar', 'pagecontext', 'tabcontext', 'menubar', 'sidebar', 'securepage']

CASES = [
    dict(name='default', scenes=['Core', 'bmmenu', 'appmenusub', 'bmfolders', 'aboutpages'],
         why='The shipped userChrome.css as is. Most users start here and change only a few lines.'),
    dict(name='dark', theme='firefox-compact-dark@mozilla.org', scenes=['Core', 'aboutpages'],
         why='Same options with the built-in Dark theme: the color variables take a different branch.'),
    dict(name='alpenglow', theme='firefox-alpenglow@mozilla.org', scenes=['Core', 'aboutpages'],
         why='A theme with images and its own colors (lwtheme). Many CCSS rules have :-moz-lwtheme variants.'),
    dict(name='bare', disable_all=True, scenes=['Core'],
         why='Every option off: only the config variables, the base rules and the Nova modules. Shows what CCSS itself changes.'),
    dict(name='tabs-photon', disable=['classic_squared_tabs', 'tab_close_always_visible'],
         enable=['default_tabs_photon', 'tab_close_show_on_hover_only'], scenes=['Core'],
         why='Firefox-style tabs instead of the classic squared ones; the tab-style files break most often.'),
    dict(name='tabs-compact', disable=['classic_squared_tabs'],
         enable=['default_tabs_reduce_height', 'default_tabs_reduce_spaces', 'default_tabs_no_tab_line'], scenes=['Core'],
         why='Firefox tabs made smaller: these files copy Firefox sizes and drift when Firefox changes them.'),
    dict(name='tabs-below', enable=['tabs_below_navigation_toolbar'], scenes=['Core'],
         why='Tabs under the navigation toolbar: a popular layout that depends on the toolbox order.'),
    dict(name='tabs-vertical', prefs=['sidebar.revamp=true', 'sidebar.verticalTabs=true',
                                      'sidebar.verticalTabs.dragToPinPromo.dismissed=true'], scenes=['Core'],
         why='Vertical tabs in the sidebar: Firefox moves the tab strip and makes the toolbars below the title bar part of it.'),
    dict(name='tabs-multirow', enable=['tabs_multiple_lines'], tabs=30, scenes=['Core'],
         why='Several rows of tabs: one of the most requested options, and it reaches into the tab strip internals.'),
    dict(name='menus', menubar=True,
         enable=['popup_compact_menus', 'context_bfrsb_labels_with_icons', 'menubar_color'],
         disable=['context_bfrsb_labels_without_icons'], scenes=['Core', 'bmmenu', 'appmenusub', 'bmfolders'],
         why='Menu bar shown, compact menus and a different context menu style: menus are restyled by many files.'),
    dict(name='buttons', disable=['buttons_on_navbar_classic_appearance'],
         enable=['toolbar_mode_icons_and_text', 'custom_backforward_connected_to_location_bar', 'icons_custom_icons_fx3'],
         scenes=['Core'],
         why='Text under icons, joined back/forward button and a custom icon set: the toolbar button files.'),
    dict(name='urlbar',
         enable=['identitybox_colors', 'locationbar/icons_colorized', 'urlbar_border_roundness',
                 'ac_popup_megabar_title_and_url_two_lines', 'ac_popup_megabar_result_separator'],
         disable=['ac_popup_megabar_title_and_url_50percent_width', 'ac_popup_megabar_compact_results'], scenes=['Core'],
         why='Address bar and its result list: Firefox rebuilds this part often (megabar, new result rows).'),
    dict(name='sidebar-bars',
         enable=['sidebar_header_icons_colorized', 'sidebar_items_compact', 'findbar_on_top',
                 'addonbar_move_bookmarks_toolbar_to_bottom', 'bookmarks_toolbar_multiple_lines'], scenes=['Core'],
         why='Sidebar, find bar on top and the bookmarks toolbar moved to the bottom: the content-area layout files.'),
    # Color options with a theme of the other brightness: the theme's own colors show through
    # wherever the option does not reach (the panels of the sidebar, text that only one kind of
    # theme should get).
    dict(name='sidebar-grey-dark', theme='firefox-compact-dark@mozilla.org',
         enable=['sidebar_appearance_grey'], scenes=['sidebar'],
         why='A light sidebar option with the built-in Dark theme: the panels must follow the option, not the theme.'),
    dict(name='sidebar-dark-light', theme='firefox-compact-light@mozilla.org',
         enable=['sidebar_appearance_dark'], scenes=['sidebar'],
         why='A dark sidebar option with the built-in Light theme.'),
    dict(name='sidebar-lwt-dark-light', theme='firefox-compact-light@mozilla.org',
         enable=['sidebar_appearance_lwtheme_dark'], scenes=['sidebar'],
         why='The text color for dark themes with a light theme: it must not apply.'),
    dict(name='sidebar-lwt-bright-dark', theme='firefox-compact-dark@mozilla.org',
         enable=['sidebar_appearance_lwtheme_bright'], scenes=['sidebar'],
         why='The text color for bright themes with a dark theme: it must not apply.'),
    dict(name='huge-sidebar', enable=['buttons_on_navbar_huge_48px_size'], prefs=['sidebar.revamp=true'], scenes=['toolbox'],
         why='48px toolbar buttons with the Sidebars button of the new sidebar, a button with a badge.'),
    # Options that change the look a lot, taken from a real-world setup (2026-12-04)
    dict(name='winclassic', disable=['buttons_on_navbar_classic_appearance'],
         enable=['buttons_on_navbar_windows_classic_theme_appearance', 'icons_custom_icons_fx45'],
         scenes=['Core', 'bmmenu', 'appmenusub', 'bmfolders'],
         why='Windows Classic style toolbar buttons with the Firefox 4.5-era icon set: redraws every toolbar button.'),
    # classic_squared_tabs is on in the shipped file and userChrome.css says to use one tab
    # appearance at a time: turn it off with default_tabs_with_colors (review, 2026-12-05)
    dict(name='transparent', disable=['config/color_variables', 'classic_squared_tabs'],
         enable=['config/color_variables_transparent', 'top_toolbar_colors_tabs_on_top', 'default_tabs_with_colors'],
         scenes=['Core'],
         why='Semi-transparent color preset with colored top toolbars and tabs: the color variables reach most of the UI.'),
    dict(name='my-local-setup', disable_all=True, menubar=True, scenes=['Core', 'bmmenu', 'appmenusub', 'bmfolders'],
         disable=['config/color_variables'],
         enable=['config/color_variables_transparent', 'icons_custom_icons_fx45', 'buttons_on_navbar_windows_classic_theme_appearance',
                 'whatnew_button_always_hidden', 'firefox_view_button_hidden', 'appbutton_hidden', 'classic_squared_tabs', 'default_tabs_with_colors',
                 'tabs_below_navigation_toolbar', 'missing_tab_favicon_restored_default', 'tab_close_always_visible', 'tab_audio_icon_colorized',
                 'tab_icon_colors', 'tab_maxwidth', 'bookmark_icons_colorized', 'increase_ui_font_size', 'flex_space_on_navbar_replace_with_separator',
                 'statusbar_color', 'notification_old_size', 'popup_compact_menus', 'popup_animation_fade_time_reduced', 'findbar_close_at_findbars_start',
                 'close_icon_windows10redv2', 'searchbar_glassplus_indicator_hidden', 'searchbar_go_button_hidden', 'top_toolbar_colors_tabs_on_top',
                 'general_toolbar_colors', 'compact_mode_reduce_fontsize', 'identitybox_colors', 'identitybox_replace_search_icon_with_globe',
                 'identitybox_padlock_icon_modern', 'locationbar/icons_colorized', 'reader_alternative_icon', 'tracking_protection_alternative_icon',
                 'urlbar_icons_aero_appearance', 'starbutton_popup_preview_image_hidden', 'starbutton_alternative_icon_v2',
                 'megabar_expanding_breakout_disabled', 'urlbar_background_old_colors', 'ac_popup_megabar_url_and_title_50percent_width',
                 'ac_popup_megabar_compact_results', 'ac_popup_megabar_search_engines_hidden'],
         why='A real-world option set (only the shipped options and the Nova modules, not the personal CSS at the end), with the menu bar shown.'),
]

NAMES = [c['name'] for c in CASES]


def get(name):
    for c in CASES:
        if c['name'] == name:
            return c
    raise SystemExit(f'unknown case {name}')


def scenes_of(case):
    out = []
    for s in case['scenes']:
        out += CORE if s == 'Core' else [s]
    return out
