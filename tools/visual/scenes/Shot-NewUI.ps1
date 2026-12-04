param([string]$Rev = 'master', [string]$Fx = '148', [string]$Name, [switch]$NewUI, [string[]]$Enable = @(), [string[]]$Disable = @())
. $PSScriptRoot\Common.ps1
# Fx148: new search bar (browser.search.widget.new), trust panel (browser.urlbar.trustPanel.featureGate),
# revamped sidebar (sidebar.revamp). With -NewUI the three prefs are true, else false.
# Puts the search bar on the nav bar, shoots an https and an http page (toolbar area, zoomed) and the history sidebar.
$prof = "$Work\profiles\fx$Fx"
$base = Join-Path $prof 'user.base.js'
if (-not (Test-Path $base)) { Copy-Item (Join-Path $prof 'user.js') $base }
$v = if ($NewUI) { 'true' } else { 'false' }
$extra = @"
user_pref("browser.search.widget.new", $v);
user_pref("browser.urlbar.trustPanel.featureGate", $v);
user_pref("sidebar.revamp", $v);
user_pref("sidebar.verticalTabs", false);
user_pref("nimbus.rollouts.enabled", false);
user_pref("dom.security.https_first", false);
user_pref("network.dns.localDomains", "plain.test");
user_pref("browser.fixup.domainsuffixwhitelist.test", true);
user_pref("dom.security.https_first_schemeless", false);
user_pref("app.shield.optoutstudies.enabled", false);
"@
$lines = (Get-Content $base) | Where-Object { $_ -notmatch 'browser\.search\.widget\.new|trustPanel\.featureGate|"sidebar\.revamp"|sidebar\.verticalTabs|nimbus\.rollouts|optoutstudies|https_first|localDomains|suffixwhitelist' }
[IO.File]::WriteAllLines((Join-Path $prof 'user.js'), [string[]]($lines + ($extra -split "`r?`n")))
. $PSScriptRoot\Start-Fx.ps1 -Rev $Rev -Fx $Fx -Enable $Enable -Disable $Disable | Out-Null
$script:mnClient.ReceiveTimeout = 30000
Start-Sleep 2
$probe = @'
const w = Services.wm.getMostRecentWindow("navigator:browser"); const d = w.document; const g = w.gBrowser; w.focus();
const cs = (sel, props) => { const e = d.querySelector(sel); if (!e) return null; const s = w.getComputedStyle(e); const r = e.getBoundingClientRect();
  const o = { cls: e.className, disp: s.display, w: Math.round(r.width), h: Math.round(r.height) }; for (const p of props) o[p] = s.getPropertyValue(p); return o; };
return {
  v: Services.appinfo.version,
  prefs: ["browser.search.widget.new", "browser.urlbar.trustPanel.featureGate", "sidebar.revamp"].map(p => p + "=" + Services.prefs.getBoolPref(p, null)),
  searchbar: cs("#searchbar", ["background-color"]),
  searchbarNew: cs("#searchbar-new", ["font-size", "border-radius"]),
  searchbarNewBg: cs("#searchbar-new > .urlbar-background", ["background-color", "border-top-width", "border-top-color", "border-radius"]),
  searchbarNewGo: cs("#searchbar-new .urlbar-go-button", ["visibility"]),
  identityIcon: cs("#identity-icon", ["list-style-image"]),
  trust: cs("#trust-icon-container", ["list-style-image", "background-image", "color", "fill"]),
  trustIcon: cs("#trust-icon", ["list-style-image", "background-image", "content", "fill"]),
  sidebarMain: cs("#sidebar-main", ["background-color", "color"]),
  sidebarBox: cs("#sidebar-box", ["background-color", "color", "--sidebar-background-color"]),
};
'@
Invoke-MnChrome @'
const w = Services.wm.getMostRecentWindow("navigator:browser");
w.CustomizableUI.addWidgetToArea("search-container", "nav-bar");
const g = w.gBrowser; g.selectedTab = g.tabs[2];
g.loadURI(Services.io.newURI("https://example.com/"), { triggeringPrincipal: Services.scriptSecurityManager.getSystemPrincipal() });
return true;
'@ | Out-Null
Start-Sleep 5
"--- https" | Out-Host
Invoke-MnChrome $probe | ConvertTo-Json -Depth 5 | Out-Host
Save-Zoom "$Shots\$Name-https.png" 0 0 1300 130 2
Invoke-MnChrome @'
const w = Services.wm.getMostRecentWindow("navigator:browser"); const g = w.gBrowser;
g.fixupAndLoadURIString("http://plain.test:8765/", { triggeringPrincipal: Services.scriptSecurityManager.getSystemPrincipal() });
return true;
'@ | Out-Null
Start-Sleep 5
"--- http" | Out-Host
Invoke-MnChrome 'const d = Services.wm.getMostRecentWindow("navigator:browser").document; const e = d.querySelector("#trust-icon-container"); const i = d.querySelector("#identity-box"); return { trust: e && e.className, identity: i && i.className, url: d.defaultView.gBrowser.currentURI.spec };' | ConvertTo-Json | Out-Host
Save-Zoom "$Shots\$Name-http.png" 0 0 1300 130 2
Invoke-MnChrome @'
const w = Services.wm.getMostRecentWindow("navigator:browser");
return (async () => { await w.SidebarController.show("viewHistorySidebar"); return true; })();
'@ | Out-Null
Start-Sleep 3
"--- sidebar" | Out-Host
Invoke-MnChrome $probe | ConvertTo-Json -Depth 5 | Out-Host
Save-Screen "$Shots\$Name-sidebar.png" 0 0 1300 760
