param(
  [Parameter(Mandatory)][string]$Case,
  [Parameter(Mandatory)][string]$Rev,
  [Parameter(Mandatory)][string]$Fx,
  [Parameter(Mandatory)][string]$OutDir,
  [string]$Root = 'C:\ClaudeCodeWork'
)
# One case: fresh profile + CCSS at $Rev with the case's options, start Firefox $Fx, capture every scene.
# Output: $OutDir\<scene>.png, $OutDir\case.json. Run through Shoot.ps1 (one process per case).
$ErrorActionPreference = 'Stop'
$env:Path += ';C:\Program Files\Git\cmd'
. "$PSScriptRoot\lib.ps1"
$repo = (Resolve-Path "$PSScriptRoot\..\..").Path
$def = (Import-PowerShellDataFile "$PSScriptRoot\cases.psd1").Cases | Where-Object { $_.Name -eq $Case }
if (-not $def) { throw "unknown case $Case" }
$scenes = @()
foreach ($s in $def.Scenes) { if ($s -eq 'Core') { $scenes += 'toolbox', 'window', 'appmenu', 'urlbar', 'pagecontext', 'tabcontext', 'menubar', 'sidebar' } else { $scenes += $s } }

New-Item -ItemType Directory -Force $OutDir | Out-Null
$fxDir = Join-Path $Root "fx$Fx"
$prof = Join-Path $Root "profiles\vis-fx$Fx"
Stop-Fx
if (Test-Path $prof) { Remove-Item -Recurse -Force $prof }
New-Item -ItemType Directory -Force $prof | Out-Null
Copy-Item "$PSScriptRoot\user.js" (Join-Path $prof 'user.js')
# the theme is chosen before the first start (switching it in a running window left the bookmarks toolbar half drawn)
if ($def.Theme) { Add-Content (Join-Path $prof 'user.js') "user_pref(`"extensions.activeThemeID`", `"$($def.Theme)`");" }
$log = Install-Ccss -Repo $repo -Rev $Rev -ProfileDir $prof -Enable @($def.Enable | Where-Object { $_ }) -Disable @($def.Disable | Where-Object { $_ }) -DisableAll:([bool]$def.DisableAll)
$log | Out-Host

$tabs = if ($def.Tabs) { $def.Tabs } else { 5 }
$menubar = if ($def.Menubar) { 'true' } else { 'false' }
$fxArgs = '-profile', $prof, '-no-remote', '-marionette', '-remote-allow-system-access'

# Bookmarks from distribution\policies.json arrive a while after startup, in no fixed order, and
# one more can still arrive at the next start. In both starts: wait until the toolbar stops changing,
# then sort it by title (Bookmark 1, 2, ...).
$bmSort = @"
  const {PlacesUtils} = ChromeUtils.importESModule('resource://gre/modules/PlacesUtils.sys.mjs');
  const BM = PlacesUtils.bookmarks;
  let kids = [], same = 0, last = -1;
  for (let i = 0; i < 60 && same < 6; i++) {
    kids = (await PlacesUtils.promiseBookmarksTree(BM.toolbarGuid)).children || [];
    same = (kids.length > 0 && kids.length == last) ? same + 1 : 0;
    last = kids.length; await sleep(500);
  }
  const key = t => (t || '').replace(/\d+/g, d => d.padStart(6, '0'));
  kids.sort((a, b) => key(a.title) < key(b.title) ? -1 : key(a.title) > key(b.title) ? 1 : 0);
  if (kids.length) await BM.reorder(BM.toolbarGuid, kids.map(k => k.guid));
"@

# 1st start: put the data in the profile (history, bookmark order), then quit cleanly.
# Capturing in the same session gave a half-drawn bookmarks toolbar now and then.
Start-Process (Join-Path $fxDir 'firefox.exe') -ArgumentList $fxArgs
Connect-Mn
$prep = Invoke-Js @"
return (async () => {
  for (let i = 0; i < 100 && !w.gBrowserInit?.delayedStartupFinished; i++) await sleep(100);
$bmSort
  // history for the address bar results (fixed titles and urls)
  const pages = [];
  for (let i = 1; i <= 8; i++) pages.push({url: 'https://example.org/visual-check/page-' + i, title: 'Visual check page ' + i + ' - a rather long title to see how the row cuts it', visits: [{date: new Date(Date.now() - i * 3600e3)}]});
  await PlacesUtils.history.insertMany(pages);
  return {bookmarks: kids.length};
})();
"@
"prep: $($prep | ConvertTo-Json -Compress)" | Out-Host
try { $null = Invoke-Js 'w.setTimeout(() => Services.startup.quit(Ci.nsIAppStartup.eAttemptQuit), 200); return 1' } catch {}
for ($i = 0; $i -lt 100 -and (Get-Process firefox -ErrorAction SilentlyContinue); $i++) { Start-Sleep -Milliseconds 200 }
Stop-Fx

# 2nd start: lay out the window and capture.
Start-Process (Join-Path $fxDir 'firefox.exe') -ArgumentList $fxArgs
Connect-Mn
$setup = Invoke-Js @"
return (async () => {
  for (let i = 0; i < 100 && !w.gBrowserInit?.delayedStartupFinished; i++) await sleep(100);
$bmSort
  w.moveTo(0, 0); w.resizeTo(1300, 760);
  // (not about:robots, about:credits or about:rights: their tab icons are animated)
  const urls = ['about:mozilla','about:logo','about:license','about:about','about:buildconfig'];
  const first = g.tabs[0];
  for (let i = 0; i < $tabs; i++) g.addTrustedTab(urls[i % urls.length]);
  g.removeTab(first);
  for (let i = 0; i < 2; i++) g.pinTab(g.tabs[i]);
  g.selectedTab = g.tabs[2];
  w.setToolbarVisibility(w.document.getElementById('toolbar-menubar'), $menubar, false);
  // Marionette stripes the address bar while under remote control; drop that so CCSS colors show
  w.document.documentElement.removeAttribute('remotecontrol');
  const items = w.document.getElementById('PlacesToolbarItems');
  for (let i = 0; i < 50 && items.children.length < kids.length; i++) await sleep(100);
  await sleep(2500);
  const {AddonManager} = ChromeUtils.importESModule('resource://gre/modules/AddonManager.sys.mjs');
  const theme = (await AddonManager.getAddonsByTypes(['theme'])).filter(a => a.isActive).map(a => a.id).join();
  return {bookmarks: items.children.length, theme, dpr: w.devicePixelRatio, tabs: g.tabs.length, version: Services.appinfo.version};
})();
"@
"setup: $($setup | ConvertTo-Json -Compress)" | Out-Host
$dpr = [double]$setup.dpr

function Get-WinRect {
  $r = Invoke-Js 'return [w.screenX, w.screenY, w.outerWidth, w.outerHeight, w.document.getElementById("navigator-toolbox").getBoundingClientRect().bottom, w.mozInnerScreenY - w.screenY];'
  @{ X = [int]($r[0] * $dpr); Y = [int]($r[1] * $dpr); W = [int]($r[2] * $dpr); H = [int]($r[3] * $dpr); Toolbox = [int](($r[4] + $r[5]) * $dpr) }
}
function Shot([string]$Scene) {
  # a feature callout, if one shows up anyway, would cover the tab strip
  $null = Invoke-Js 'w.document.querySelectorAll("#feature-callout").forEach(e => e.remove()); return 1'
  Hide-Cursor; Start-Sleep -Milliseconds 700
  $r = Get-WinRect
  $p = Join-Path $OutDir "$Scene.png"
  if ($Scene -eq 'toolbox') { Save-Rect $p $r.X $r.Y $r.W ([Math]::Min($r.H, $r.Toolbox + 4)) }
  else { Save-Rect $p $r.X $r.Y $r.W $r.H }
}
function Get-ScreenPoint([string]$Expr) {
  # $Expr: JS returning an element; gives its centre in screen pixels
  $r = Invoke-Js "const e=($Expr); const q=e.getBoundingClientRect(); return [w.mozInnerScreenX+q.x+q.width/2, w.mozInnerScreenY+q.y+q.height/2];"
  @([int]($r[0] * $dpr), [int]($r[1] * $dpr))
}

$done = @(); $failed = @()
foreach ($scene in $scenes) {
  try {
    $null = Invoke-Js 'w.focus(); g.selectedTab = g.tabs[2]; return 1'
    switch ($scene) {
      'toolbox' { Shot $scene }
      'window' { Shot $scene }
      'appmenu' {
        $null = Invoke-Js 'return (async()=>{ w.PanelUI.show(); for (let i=0;i<50 && w.PanelUI.panel.state!="open";i++) await sleep(100); return w.PanelUI.panel.state; })();'
        Shot $scene
        $null = Invoke-Js 'w.PanelUI.hide(); return 1'
      }
      'urlbar' {
        $null = Invoke-Js @'
return (async()=>{
  w.gURLBar.focus(); w.gURLBar.search('visual');
  for (let i=0;i<50 && !(w.gURLBar.view.isOpen && w.document.querySelectorAll('.urlbarView-row:not([hidden])').length>3);i++) await sleep(100);
  // results arrive in more than one batch: wait for the query to finish and the row count to settle
  try { await w.gURLBar.lastQueryContextPromise; } catch (e) {}
  let n = -1;
  for (let i=0;i<30;i++) { const m = w.document.querySelectorAll('.urlbarView-row:not([hidden])').length; if (m == n) break; n = m; await sleep(250); }
  w.gURLBar.view.selectedRowIndex = 1; await sleep(300); return 1; })();
'@
        Shot $scene
        $null = Invoke-Js 'w.gURLBar.view.close(); w.gURLBar.handleRevert(); g.selectedBrowser.focus(); return 1'
      }
      'pagecontext' {
        $pt = Get-ScreenPoint 'g.selectedBrowser'
        [VisInput]::RightClick($pt[0] - 300, $pt[1] - 100)
        $null = Invoke-Js 'return (async()=>{ const m=w.document.getElementById("contentAreaContextMenu"); for (let i=0;i<50 && m.state!="open";i++) await sleep(100); return m.state; })();'
        Shot $scene
        $null = Invoke-Js 'w.document.getElementById("contentAreaContextMenu").hidePopup(); return 1'
      }
      'tabcontext' {
        $pt = Get-ScreenPoint 'g.tabs[3]'
        [VisInput]::RightClick($pt[0], $pt[1])
        $null = Invoke-Js 'return (async()=>{ const m=w.document.getElementById("tabContextMenu"); for (let i=0;i<50 && m.state!="open";i++) await sleep(100); return m.state; })();'
        Shot $scene
        $null = Invoke-Js 'w.document.getElementById("tabContextMenu").hidePopup(); return 1'
      }
      'menubar' {
        $null = Invoke-Js @'
return (async()=>{
  w.setToolbarVisibility(w.document.getElementById('toolbar-menubar'), true, false); await sleep(400);
  const m = w.document.getElementById('view-menu'); m.openMenu(true);
  for (let i=0;i<50 && m.menupopup.state!='open';i++) await sleep(100); return 1; })();
'@
        Shot $scene
        $null = Invoke-Js "w.document.getElementById('view-menu').openMenu(false); w.setToolbarVisibility(w.document.getElementById('toolbar-menubar'), $menubar, false); return 1"
      }
      'bmmenu' {
        # the Bookmarks menu from the menu bar: folder and item icons (Firefox 143 moved menu icons to .menu-icon)
        $null = Invoke-Js @'
return (async()=>{
  w.setToolbarVisibility(w.document.getElementById('toolbar-menubar'), true, false); await sleep(400);
  const m = w.document.getElementById('bookmarksMenu'); m.openMenu(true);
  for (let i=0;i<50 && m.menupopup.state!='open';i++) await sleep(100);
  await sleep(500); return 1; })();
'@
        Shot $scene
        $null = Invoke-Js "w.document.getElementById('bookmarksMenu').openMenu(false); w.setToolbarVisibility(w.document.getElementById('toolbar-menubar'), $menubar, false); return 1"
      }
      'appmenusub' {
        # subviews of the app menu (the hamburger panel): bookmarks, history, more tools
        foreach ($sv in @(@('appmenu-bookmarks', 'appMenu-bookmarks-button'), @('appmenu-history', 'appMenu-history-button'), @('appmenu-moretools', 'appMenu-more-button2'))) {
          $null = Invoke-Js @"
return (async()=>{
  w.PanelUI.show(); for (let i=0;i<50 && w.PanelUI.panel.state!='open';i++) await sleep(100);
  await sleep(300); w.document.getElementById('$($sv[1])').click(); await sleep(1200); return 1; })();
"@
          Shot $sv[0]
          $null = Invoke-Js 'return (async()=>{ w.PanelUI.hide(); await sleep(500); return 1; })();'
        }
      }
      'bmfolders' {
        # a folder (with a subfolder, items and a separator) at the start of the bookmarks toolbar:
        # its toolbar button, its drop-down, and the Bookmarks menu > Bookmarks Toolbar submenu. Removed afterwards.
        $null = Invoke-Js @'
return (async()=>{
  const {PlacesUtils} = ChromeUtils.importESModule('resource://gre/modules/PlacesUtils.sys.mjs');
  const BM = PlacesUtils.bookmarks;
  const f = await BM.insert({parentGuid: BM.toolbarGuid, index: 0, type: BM.TYPE_FOLDER, title: 'Folder A'});
  const s = await BM.insert({parentGuid: f.guid, type: BM.TYPE_FOLDER, title: 'Subfolder'});
  await BM.insert({parentGuid: s.guid, url: 'https://example.org/visual-check/inner', title: 'Inner item'});
  await BM.insert({parentGuid: f.guid, url: 'https://example.org/visual-check/b', title: 'Item B'});
  await BM.insert({parentGuid: f.guid, type: BM.TYPE_SEPARATOR});
  await BM.insert({parentGuid: f.guid, url: 'https://example.org/visual-check/c', title: 'Item C'});
  w._bmfolder = f.guid;
  await sleep(1500);
  const b = w.document.querySelector('#PlacesToolbarItems > toolbarbutton[container]');
  b.open = true; for (let i=0;i<50 && b.menupopup?.state!='open';i++) await sleep(100);
  await sleep(500); return 1; })();
'@
        Shot 'bmfolder-toolbar'
        $null = Invoke-Js @'
return (async()=>{
  w.document.querySelector('#PlacesToolbarItems > toolbarbutton[container]').open = false; await sleep(400);
  w.setToolbarVisibility(w.document.getElementById('toolbar-menubar'), true, false); await sleep(400);
  const m = w.document.getElementById('bookmarksMenu'); m.openMenu(true);
  for (let i=0;i<50 && m.menupopup.state!='open';i++) await sleep(100);
  await sleep(400);
  const t = w.document.getElementById('bookmarksToolbarFolderMenu'); t.openMenu(true);
  for (let i=0;i<50 && t.menupopup.state!='open';i++) await sleep(100);
  await sleep(600); return 1; })();
'@
        Shot 'bmmenu-toolbarsub'
        $null = Invoke-Js @"
return (async()=>{
  w.document.getElementById('bookmarksMenu').openMenu(false);
  w.setToolbarVisibility(w.document.getElementById('toolbar-menubar'), $menubar, false);
  const {PlacesUtils} = ChromeUtils.importESModule('resource://gre/modules/PlacesUtils.sys.mjs');
  await PlacesUtils.bookmarks.remove(w._bmfolder); await sleep(800); return 1; })();
"@
      }
      'sidebar' {
        $null = Invoke-Js @'
return (async()=>{
  await w.SidebarController.show('viewBookmarksSidebar');
  const f = await g.getFindBar(); f.open(); f._findField.value = 'robot';
  await sleep(800); g.selectedBrowser.focus(); // no caret in the captures
  await sleep(400); return 1; })();
'@
        Shot $scene
        $null = Invoke-Js 'return (async()=>{ w.SidebarController.hide(); (await g.getFindBar()).close(true); await sleep(300); return 1; })();'
      }
      'aboutpages' {
        foreach ($pg in 'preferences', 'addons') {
          $null = Invoke-Js "return (async()=>{ g.selectedTab = g.addTrustedTab('about:$pg'); await sleep(4000); return 1; })();"
          Shot "about-$pg"
          $null = Invoke-Js 'g.removeTab(g.selectedTab); return 1'
        }
      }
      default { throw "unknown scene $scene" }
    }
    $done += $scene
  } catch {
    "scene $scene failed: $_" | Out-Host
    $failed += $scene
    try { [VisInput]::Esc() } catch {}
  }
}
$hash = git -C $repo rev-parse --short $Rev
@{ case = $Case; why = $def.Why; rev = $Rev; commit = $hash; firefox = $setup.version; options = @($log); scenes = $done; failed = $failed; time = (Get-Date).ToString('s') } |
  ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 (Join-Path $OutDir 'case.json')
Stop-Fx
"case $Case done: $($done.Count) scenes, failed: $($failed -join ',')"