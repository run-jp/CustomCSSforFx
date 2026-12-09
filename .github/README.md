> [!NOTE]
> 🚧 **Under construction.** This fork is being set up. Its contents, structure and this README may change at any time.

> [!IMPORTANT]
> **This fork is not an official successor to CustomCSSforFx.**

# Keeping CustomCSSforFx alive, powered by AI (unofficial fork)

## Purpose

The original author announced the end of [CustomCSSforFx](https://github.com/Aris-t2/CustomCSSforFx) in December 2025 ([Discussion #790](https://github.com/Aris-t2/CustomCSSforFx/discussions/790)).

This fork exists to **keep CustomCSSforFx alive**, so that it continues to work on the latest Firefox releases for as long as possible.

Every Firefox release can change the browser's UI, and each change can break parts of CustomCSSforFx. This fork follows those changes one release at a time. There is no finish line: keeping it alive is the goal itself.

AI tracks Firefox UI changes, identifies which parts of CustomCSSforFx they affect, drafts the fixes and checks them on Firefox.

## Scope

- **Firefox 140 and later.** This fork aims to work with Firefox 140 and later. Each release is named after the newest Firefox version it was checked on; use the latest release.
- **Tested on Windows 11 only.** Each release is checked on Firefox for Windows 11. macOS and Linux are not tested.
- **Compatibility fixes only.** New features, new options and new tweaks will not be added.
- **Keeping the familiar look.** On Firefox with the new Nova UI, this fork imitates the previous Proton UI (shapes, sizes and colors), so CustomCSSforFx looks as it did before Nova. A few things cannot be changed, such as Nova's toolbar icon artwork and the parts that only exist in Nova.
- **No timely updates.** Fixes for a new Firefox release may take time, and some releases may never be covered.
- **No technical support.** No help with CSS questions or troubleshooting.

## About this fork

- This is an **unofficial, personal fork** of [Aris-t2/CustomCSSforFx](https://github.com/Aris-t2/CustomCSSforFx). It is not affiliated with or endorsed by the original author.
- It is provided **as is, with no warranty of any kind**. Use it at your own risk.
- The license is unchanged: dual-licensed under the GPLv3 and MPL 2.0 (see [LICENSE-GPL-v3](../LICENSE-GPL-v3) and [LICENSE-MPL-v2](../LICENSE-MPL-v2)).
- All credit for CustomCSSforFx goes to its original author and contributors.

## Install

### First install

1. Download `custom_css_for_fx_<Firefox_major_version>-<yyyy-mm-dd>.zip` (not "Source code") from the latest release on the **[Releases](https://github.com/run-jp/CustomCSSforFx/releases)** page.
2. Enable custom CSS in Firefox: see [Unlock custom CSS usage](../README.md#unlock-custom-css-usage) in the original README.
3. Find your Firefox profile folder: see [Where to find Firefox profile folder](../README.md#where-to-find-firefox-profile-folder-the-correct-location-for-user-styles) in the original README.
4. Extract the contents of the zip into the `chrome` folder of your Firefox profile.
5. Choose your options in `userChrome.css` and `userContent.css`: see [How to use custom user styles?](../README.md#how-to-use-custom-user-styles) in the original README.
6. To add your own CSS, create `my_userChrome.css` or `my_userContent.css` in the `chrome` folder. They are not in the zip, so updates keep them.
7. Restart Firefox.

### Update

1. Find your Firefox profile folder: see [Where to find Firefox profile folder](../README.md#where-to-find-firefox-profile-folder-the-correct-location-for-user-styles) in the original README.
2. Back up the `chrome` folder of your Firefox profile.
3. Download `custom_css_for_fx_<Firefox_major_version>-<yyyy-mm-dd>.zip` (not "Source code") from the latest release on the **[Releases](https://github.com/run-jp/CustomCSSforFx/releases)** page.
4. Extract the contents of the zip into the `chrome` folder, replacing the old files.
5. Reapply your option changes. If you use Firefox with Nova (`browser.nova.enabled` = true), keep `nova_classic_appearance.css` and `nova_classic_appearance_extra.css` enabled in `userChrome.css`, and `nova_classic_appearance_content.css` and `nova_classic_appearance_content_extra.css` in `userContent.css`. They are on by default and keep the pre-Nova look; without them, Nova's shapes and colors show through.
6. Copy over any custom CSS you added directly to the bundled files. `my_userChrome.css` and `my_userContent.css` are kept as they are.
7. Restart Firefox.

## Notes

- **Sidebar button.** CustomCSSforFx has no option to hide the sidebar button that Firefox adds to the navigation toolbar with the new sidebar (`sidebar.revamp` = true). Right-click the button and choose **Remove from Toolbar**.

## Feedback

- **Issues and pull requests are disabled.** Bug reports, feature requests and code contributions are not accepted here.
- **Discussions are open.** Feel free to share findings or ideas there, but they may or may not be taken into account, and replies are not guaranteed.
- **Discussions may be analyzed by AI.** Posts there may be fed to AI tools to help decide what to fix. Please don't post anything you would not want processed by AI services.

## Original README

The original project's README is kept unchanged: **[README.md](../README.md)**.
It covers installation, usage and everything else about CustomCSSforFx itself.

---

*Hopefully this repository will become unnecessary soon.*
