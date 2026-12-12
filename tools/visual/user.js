// Prefs for the visual check profile (a fresh profile per case). Firefox UI prefs keep their defaults.
user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);
user_pref("app.update.auto", false);
user_pref("app.update.enabled", false);
user_pref("app.update.checkInstallTime", false);
user_pref("extensions.update.enabled", false);
user_pref("browser.shell.checkDefaultBrowser", false);
user_pref("browser.aboutwelcome.enabled", false);
user_pref("browser.startup.homepage_override.mstone", "ignore");
user_pref("startup.homepage_welcome_url", "");
user_pref("startup.homepage_welcome_url.additional", "");
user_pref("browser.startup.homepage", "about:blank");
user_pref("browser.startup.page", 1);
user_pref("browser.sessionstore.resume_from_crash", false);
user_pref("datareporting.policy.dataSubmissionPolicyBypassNotification", true);
user_pref("datareporting.policy.firstRunURL", "");
user_pref("datareporting.healthreport.uploadEnabled", false);
user_pref("toolkit.telemetry.reportingpolicy.firstRun", false);
user_pref("browser.tabs.warnOnClose", false);
user_pref("browser.warnOnQuit", false);
user_pref("browser.translations.automaticallyPopup", false);
user_pref("browser.search.suggest.enabled", false);
user_pref("browser.newtabpage.enabled", false);
// make captures repeatable: bookmarks toolbar always shown, no animations, steady caret
user_pref("browser.toolbars.bookmarks.visibility", "always");
user_pref("ui.prefersReducedMotion", 1);
user_pref("toolkit.cosmeticAnimations.enabled", false);
user_pref("ui.caretBlinkTime", -1);
user_pref("browser.tabs.inTitlebar", 1);
// about:addons opens on the extension list, not the online Recommendations pane
user_pref("extensions.getAddons.showPane", false);
user_pref("extensions.htmlaboutaddons.recommendations.enabled", false);
// classic scrollbars: Windows 11 overlay scrollbars fade in and out
user_pref("widget.windows.overlay-scrollbars.enabled", false);
// no feature callouts (a tab groups tip popped up over the tab strip once)
user_pref("browser.newtabpage.activity-stream.asrouter.userprefs.cfr.features", false);
user_pref("browser.newtabpage.activity-stream.asrouter.userprefs.cfr.addons", false);
// no Troubleshoot Mode prompt: the tools end Firefox with taskkill, which can count as a startup crash
user_pref("toolkit.startup.max_resumed_crashes", -1);
// no remote messages (notification bars, infobars, spotlights from the messaging system): the
// remote-settings and experiment providers off. Nimbus itself stays on, so rollouts keep their
// state
user_pref("browser.newtabpage.activity-stream.asrouter.providers.cfr", "{\"id\":\"cfr\",\"enabled\":false,\"type\":\"remote-settings\",\"collection\":\"cfr\",\"updateCycleInMs\":3600000}");
user_pref("browser.newtabpage.activity-stream.asrouter.providers.message-groups", "{\"id\":\"message-groups\",\"enabled\":false,\"type\":\"remote-settings\",\"collection\":\"message-groups\",\"updateCycleInMs\":3600000}");
user_pref("browser.newtabpage.activity-stream.asrouter.providers.messaging-experiments", "{\"id\":\"messaging-experiments\",\"enabled\":false,\"type\":\"remote-experiments\",\"updateCycleInMs\":3600000}");
// no actions that raise an OS-level consent prompt (pin to taskbar, set as default) on a first start
user_pref("browser.bypassAutoTriggerActions", true);
