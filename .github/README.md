> [!NOTE]
> 🚧 **Under construction.** This fork is being set up. Its contents, structure and this README may change at any time.

> [!IMPORTANT]
> **This fork is not a successor to CustomCSSforFx** and does not continue the original project.

# Keeping CustomCSSforFx alive, powered by AI (unofficial fork)

## Purpose

The original author announced the end of [CustomCSSforFx](https://github.com/Aris-t2/CustomCSSforFx) in December 2025 ([Discussion #790](https://github.com/Aris-t2/CustomCSSforFx/discussions/790)).

This fork exists to **keep CustomCSSforFx alive**, so that it continues to work on the latest Firefox releases for as long as possible.

Every Firefox release can change the browser's UI, and each change can break parts of CustomCSSforFx. This fork follows those changes one release at a time. There is no finish line: keeping it alive is the goal itself.

AI tracks Firefox UI changes, identifies which parts of CustomCSSforFx they affect, drafts the fixes and checks them on Firefox.

## Scope

- **Firefox 140 and later.** This fork aims to work with Firefox 140 and later. Each release is named after the newest Firefox version it was checked on; use the latest release.
- **Compatibility fixes only.** New features, new options and new tweaks will not be added.
- **No timely updates.** Fixes for a new Firefox release may take time, and some releases may never be covered.
- **No technical support.** The maintainer is not a CSS expert and cannot help with CSS questions or troubleshooting.

## Download

Get this fork from its **[Releases](https://github.com/run-jp/CustomCSSforFx/releases)**. Download the asset named `custom_css_for_fx_<Firefox_major_version>-<yyyy-mm-dd>.zip` (not "Source code") and extract its contents into the `chrome` folder of your Firefox profile.

For a first install, see [Unlock custom CSS usage](../README.md#unlock-custom-css-usage) and [Where to find Firefox profile folder](../README.md#where-to-find-firefox-profile-folder-the-correct-location-for-user-styles) in the original README.

When updating, back up your `chrome` folder first. After extracting the new files, reapply your option changes and copy over any custom CSS you added directly to the bundled files.

## About this fork

- This is an **unofficial, personal fork** of [Aris-t2/CustomCSSforFx](https://github.com/Aris-t2/CustomCSSforFx). It is not affiliated with or endorsed by the original author.
- It is provided **as is, with no warranty of any kind**. Use it at your own risk.
- The license is unchanged: dual-licensed under the GPLv3 and MPL 2.0 (see [LICENSE-GPL-v3](../LICENSE-GPL-v3) and [LICENSE-MPL-v2](../LICENSE-MPL-v2)).
- All credit for CustomCSSforFx goes to its original author and contributors.

## Feedback

- **Issues and pull requests are disabled.** Bug reports, feature requests and code contributions are not accepted here.
- **Discussions are open.** Feel free to share findings or ideas there, but they may or may not be taken into account, and replies are not guaranteed.
- **Discussions may be analyzed by AI.** Posts there may be fed to AI tools to help decide what to fix. Please don't post anything you would not want processed by AI services.

## Original README

The original project's README is kept unchanged: **[README.md](../README.md)**.
It covers installation, usage and everything else about CustomCSSforFx itself.

---

*The maintainer hopes this repository will become unnecessary as soon as possible.*
