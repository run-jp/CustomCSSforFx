param([string]$Rev = 'master', [string]$Fx = '147', [string]$Name)
# Restart Firefox $Fx with CCSS $Rev, open about:addons on the theme list (built-in themes = addon cards), capture the window.
. $PSScriptRoot\Start-Fx.ps1 -Rev $Rev -Fx $Fx | Out-Null
$script:mnClient.ReceiveTimeout = 20000
Start-Sleep 2
Invoke-MnChrome @'
const w = Services.wm.getMostRecentWindow("navigator:browser"); const g = w.gBrowser; w.focus();
g.selectedTab = g.addTrustedTab("about:addons");
return (async () => {
  await new Promise(r => setTimeout(r, 2500));
  const cw = g.selectedBrowser.contentWindow;
  await cw.loadView("addons://list/theme");
  await new Promise(r => setTimeout(r, 2500));
  const c = cw.document.querySelector(".list > .addon");
  const s = c && cw.getComputedStyle(c);
  return { v: Services.appinfo.version, cards: cw.document.querySelectorAll(".list > .addon").length, addonCards: cw.document.querySelectorAll("addon-card").length,
           parent: cw.document.querySelector("addon-card")?.parentElement?.className, inner: cw.document.querySelector("addon-card .addon")?.className,
           border: s && (s.borderBottomWidth + " " + s.borderBottomStyle + " " + s.borderBottomColor),
           borderColorVar: cw.getComputedStyle(cw.document.documentElement).getPropertyValue("--border-color") };
})();
'@ | Out-Host
Start-Sleep 1
Save-Zoom "$Shots\$Name.png" 0 0 1300 760 1
