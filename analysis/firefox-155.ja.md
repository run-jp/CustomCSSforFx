# Firefox 154 → 155

2026-12-07 に手順書 `docs/agent-procedure.ja.md` で進めた。実機の Firefox で画面と計算済みスタイルを比べて判断し、静的チェックは候補の絞り込みに使った。

## 結論

- **155 の重さ:中。CSS のコミット 7 本。** 154 の対応タグ `firefox-154-2026-12-07`(`f977164`)の上に積んだ。新しい検索バーの「+」の印は隠せないことをモジュールに注記した。Nova で崩れるモジュールは一覧に残し、Nova が正式版で既定で有効になる版で直す(下の「Nova で崩れる項目」)。
  1. **ページ内検索バーを上に置く設定が効かない**:`.browserContainer` が名前付きの領域を持つ grid になり、検索バーは `grid-area: findbar` で一番下に置かれる。`findbar_on_top` の `order: -1` は効かなくなった。grid の領域の並びを上書きして検索バーを先頭の行にした。`findbar_compact` は 155 で増えた `min-height: var(--findbar-height)` を外した。
  2. **タブ列の右に空きができる**:`#TabsToolbar` から後ろの `titlebar-spacer[type="post-tabs"]` がなくなり(`#nav-bar` の末尾へ移った)、全タブボタンの前に可変スペース(`toolbarspring`、最小 28px、`flex: 1`)が入った。スペーサーを隠していた 6 モジュールで、カスタマイズ中を除いてこのスペースの幅を 0 にした(`tools/post_tabs_spring.py`)。タブ列に置いた可変スペースは、利用者が置いたものも幅 0 になる。
  3. **155 で要素がなくなった規則**:≡ メニューの「Report Broken Site」、アカウントのパネルの旧ヘッダー、設定画面の新デザインの案内、ソース表示のウィンドウ(`#viewSource`)の規則を消した(`tools/prune_dead.py`)。
  4. **`popup_menupopup_with_scrollbars` のスクロールバーが出ない**(`Aris-t2/CustomCSSforFx#722` の 2026-09-07 の報告):155 の `arrowscrollbox.css` が、縦にあふれたスクロールボックスに `scrollbar-width: none` を付ける。`scrollbar-width: auto` を足した。
  5. **≡ メニューのヘルプに増えた「Report Broken Site」**(`#appMenu_help_reportBrokenSite`、メニューバーのヘルプから複製される):アイコンがなく文字がそろわなかった。アイコン(`trending.svg`)と赤の色を付けた。
  6. **大きいボタンでダウンロードの進行表示が崩れる**(`buttons_on_navbar_huge_48px_size`):155 で外側の輪が 20px の SVG の背景になり、モジュールの `background-size: 36px` で輪が 4 つの点に割れた。内側の円グラフ(`conic-gradient`)にも同じ指定があり、154 でも進み具合が見えていなかった。どちらの `background-size` も消し、通常の大きさと同じ輪と円グラフにした。
- そのほかの Firefox の変化は崩れでないと確かめた:≡ メニューの並びと項目(サインインの案内、ヘルプが「Help and Report」)、アカウントのパネルの作り直し、ブックマーク・履歴のパネルの同期の案内、全タブボタンが 40px 右へ(CustomCSSforFx なしでも同じ)、`--urlbar-min-height` から `--urlbar-height` への変更、`0 0 1px` の影が薄く描かれる(下の確認)。

## パッチ

| # | 内容 | ファイル | コミット |
| --- | --- | --- | --- |
| 1 | `.browserContainer` の grid の領域を上書き、検索バーの `min-height` を外す | `findbar_on_top.css`、`findbar_compact.css` | `4c5a640` |
| 2 | タブ列の `toolbarspring` を `flex: 0 0 0; min-width: 0` に | `classic_squared_tabs(_australized)`、`default_tabs_photon`、`tabs_below_navigation_toolbar`、`tabs_below_titlebar_above_navigation_toolbar`、`tabs_toolbar_adjustments` | `1f99d13` |
| 3 | なくなった要素の規則を削除 | `appbutton_popup_icons(_colorized)`、`preferences_alternative_appearance_v2`、`findbar_*`、`general_toolbar_colors` など 8 ファイル | `31b6b26` |
| 4 | 縦のスクロールボックスに `scrollbar-width: auto` | `popup_menupopup_with_scrollbars.css` | `8771c24` |
| 5 | `#appMenu_help_reportBrokenSite` のアイコンと色 | `appbutton_popup_icons(_colorized)` | `c5789f1` |
| 6 | ダウンロードの進行表示の `background-size` を削除 | `buttons_on_navbar_huge_48px_size.css` | `6224609` |
| 7 | 新しい検索バーの「+」の印は隠せないことを注記 | `searchbar_glassplus_indicator_hidden.css` | `5cd091f` |

ツール:`tools/post_tabs_spring.py`(新規、`01c2241`)、`shoot.py --pref`(`8e03cdb`)。

## 設定と影響

| pref | 正式版 | Nightly | 段階 |
| --- | --- | --- | --- |
| `browser.nova.enabled` | false | false → true | nightly-on(崩れの一覧は「Nova で崩れる項目」) |
| `sidebar.revamp.round-content-area` | true → なし | true → なし | old-gone。CustomCSSforFx に分岐はない(`manual-old-gone/`)。角の丸めは `sidebar.revamp` だけで決まるようになった |
| `sidebar.revamp`、`sidebar.updatedBookmarks.enabled` | false | true | nightly-on(154 と同じ) |

載せなかった候補:`browser.smartwindow.*`(AI ウィンドウ)、`browser.urlbar.trackerCount.enabled`(`trustPanel` の印の数。正式版の既定で隠れたまま)、`sidebar.openTabsPanel.hoverPreview.enabled`。どれも `css 0/0` で、既存の UI を置き換えない。

## 実機確認

Windows 11 実機の Firefox 155.0.1 と 154.0.1(en-US と ja。155 のインストーラーは `SHA256SUMS` の署名と SHA256、Authenticode を確認)。A = 154 + `f977164`、B = 155 + `f977164`、C = 155 + `6224609`。撮影は `run-155/` の外の作業フォルダーにあり、リポジトリには置いていない。

| 確認 | 結果 |
| --- | --- |
| 15 ケースの撮影、en・ja | A → B は上の Firefox の変化とパッチ 1・2・4〜6 の崩れ。A → C は Firefox の変化だけで、複数段のタブは 154 と画素単位で同じ。`default` の本文の差は文字の描画の揺れ |
| Nova を有効にした撮影(A・B・C、en・ja) | B → C はパッチの範囲だけ。A → B の差(ウィンドウの内側の余白、ツールバーの高さ、ブックマークの間隔)は CustomCSSforFx なしでも同じ。アドレスバーの候補の崩れは 154 からある(下の「Nova で崩れる項目」) |
| 計算済みスタイル(`default`、`--sizes`) | A → C はなくなった要素、`.browserContainer` の grid、`#urlbar` の `contain` だけ。タブの幅は 154 と同じ 198px |
| 個別の測定(`scene.py run`) | 検索バー:開くと上端 97px・高さ 22px、閉じても本文の位置は 98px(154 と同じ)。タブ列:全タブボタンの前の幅 0、最後のタブの位置と複数段の折り返しが 154 と同じ。スクロールバー:90 項目のブックマークでスクロールバーの幅 17px(154 と同じ)。ダウンロード:輪と円グラフが通常・大きいボタンとも出る。アドレスバーの高さ 32 / 66px(154 と同じ) |
| `0 0 1px` の影 | `default_tabs_photon` の選択中のタブの縁が薄くなった。計算値と位置は 154 と同じで、CustomCSSforFx に関係のない要素に同じ影を付けても 198 → 221 と薄くなる。Firefox の描画の変化 |
| `menu_sweep.py` | en・ja とも文字のずれ 0 件 |
| `selector_check.js`、`undefvarcheck.py`、`oldvars.py` | 0 件 |
| `deadcheck.py --markup` | 154 との差はパッチ 3 の名前だけ |
| `syntaxcheck.js`(`f977164` → `6224609`) | 減ったのは `buttons_on_navbar_huge_48px_size.css`(28 → 25、パッチ 6 で消した 3 規則) |
| `check-step.sh` | 修正後(`on-work/`)を回し直した。増えたのはパッチ 5 の id(下の表) |
| 外部の報告 | `Aris-t2/CustomCSSforFx#722` の 2026-09-07 の報告をパッチ 4 で直した。同じスレッドの 157・158・161 の報告と Issue #797(157)は、その版で照合する。この fork の Discussions に報告はない。`r/FirefoxCSS` で `CustomCSSforFx` を新しい順に検索し、155 の時期の投稿を読んだ(下の表) |

`r/FirefoxCSS` の 155 の時期の投稿:

| 投稿 | 扱い |
| --- | --- |
| Move the "Find in Page" search bar to the top(155.0.1、Windows 10) | `findbar_on_top` の `order: -1` が効かない。パッチ 1 で直した崩れと同じ |
| Firefox 155, the highlighted text lost in the address bar(`general_toolbar_colors`) | アドレスバーで選んだ文字に背景が付かない。CSS を使わない新しいプロファイルでも起き、154 beta から出た Firefox の不具合(`r/firefox` の「Highlighting URL bar doesn't show up」)。155.0.1 の実機では CustomCSSforFx のあり・なしとも選択の背景が出る。直さない |
| Classic Theme Working On Firefox 155.0.1 | 別のテーマの紹介で、崩れの報告ではない |

**同じ型の洗い出し**

- パッチ 1:`order` で `.browserContainer` の子の順を変える規則は `findbar_on_top` のほかにない(`samepattern.py`)。
- パッチ 2:`titlebar-spacer[type="post-tabs"]` を名指す規則は 6 モジュールすべてを `post_tabs_spring.py` で置き換えた。`pre-tabs` の規則は 155 でも要素があり、変えていない。
- パッチ 3:`deadcheck.py --markup --all` で 154 との差を全モジュールで見た。
- パッチ 4:`arrowscrollbox` のあふれ方を変える規則はこのモジュールだけ。
- パッチ 5:≡ メニューのヘルプの項目に色やアイコンを付けるモジュールは `appbutton_popup_icons(_colorized)` だけ。
- パッチ 6:ダウンロードの進行表示に `background-size` を付ける規則はこのモジュールだけ(`buttons_on_navbar_*` のほかの大きさにはない)。

**手順への反映**(`14babb6`)

- `deadcheck.py` は JS の識別子にだけ出る名前(`viewSource`)と属性値のセレクターの名前を見落とす。消えたウィンドウや属性値は `menu_sweep.py` と実機の DOM で確かめる。
- ≡ メニューに増えた項目は `menu_sweep.py` でしか見つからない。毎版回す。
- ダウンロードの表示を確かめるときは `browser.download.autohideButton` を false にする。

## 未確認・判断待ち

- **Nova**:Nightly で既定になった(正式版は既定で無効)。CustomCSSforFx には Nova 用の規則がない。Nova が正式版で既定で有効になる版(157 の見込み)で、下の「Nova で崩れる項目」をすべて直す。
- **新しい検索バーの「+」の印**:`searchbar_glassplus_indicator_hidden` で隠せない。`::part()` は利用者のスタイルで無視される(155 で確認)。隠せないことをモジュールに注記した(`5cd091f`)。シャドウツリーの中を広く当てる規則は足さない。

**Nova で崩れる項目**

`browser.nova.enabled` を true にした撮影(A・B・C・修正後、en・ja、`run-155/` の `na`・`nb`・`nc`・`nc2`)と個別の確認で見つけたもの。154 でも同じ。Nova が正式版で既定で有効になる版(157 の見込み)で直す。

| モジュール | 崩れ |
| --- | --- |
| `ac_popup_megabar_title_and_url_50percent_width`(既定で有効) | アドレスバーの候補の行が `.urlbarView-row-body` で組まれ、タイトルと URL の間が詰まって続けて表示され、長いタイトルでは重なる |
| `ac_popup_megabar_title_and_url_two_lines` | 検索の候補の行(虫眼鏡と語)が縦に割れ、行の高さがそろわない |

崩れではないが、その版で合わせ直す見た目:Nova はウィンドウの内側に余白と枠を付け、ツールバーを高くし、ブックマークの間隔を広げる(CustomCSSforFx なしでも同じ)。タブ、ツールバー、ブックマークのモジュールはこの寸法に合わせていない。

## 機械チェックの仕分け

| 項目 | 出どころ | 扱い | メモ |
| --- | --- | --- | --- |
| `#appMenu-report-broken-site-button` | checks:gone | パッチ | ≡ メニューの項目がなくなった。パッチ 3 で規則を消した |
| `#fxa-manage-account-button` | checks:gone | パッチ | アカウントのパネルの作り直しで消えた。パッチ 3 |
| `.settings-redesign-promo` | checks:gone | パッチ | 設定画面の案内が消えた。パッチ 3 |
| `addengines` | checks:attr | 実機で確認 | 増えた `toggleAttribute` は新しい検索バーの切り替えボタンの「+」の印。`::part()` が利用者のスタイルで効かないため、`searchbar_glassplus_indicator_hidden` で隠せない。隠せないことをモジュールに注記した(`5cd091f`) |
| `#sidebar-box` | checks:hidden | 影響なし | 隠すのは AI ウィンドウの初回の画面だけ |
| `#sidebar-container` | checks:hidden | 影響なし | 同上 |
| `#sidebar-container` | checks:layout | 影響なし | 同上 |
| `#tabs-newtab-button` | checks:layout | 影響なし | `position: relative` が付いただけ。タブ列の撮影は 154 と同じ |
| `.browserContainer` | checks:layout | パッチ | grid になった。パッチ 1 |
| `--button-background-color-ghost-hover` | vardiff:borrowed | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--focus-outline-color` | vardiff:borrowed | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--link-color` | vardiff:borrowed | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--toolbar-background-color` | vardiff:borrowed | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--toolbarbutton-background-color-active` | vardiff:borrowed | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--toolbarbutton-background-color-hover` | vardiff:borrowed | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--urlbar-height` | vardiff:borrowed | 影響なし | `--urlbar-min-height` が CSS のトークン `--urlbar-height` になった。`megabar_expanding_breakout_disabled` の高さは 154 と同じ(32 / 66px) |
| `--background-color-canvas` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--button-background-color-hover` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--button-border` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--button-border-color-ghost` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--button-border-radius` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--button-icon-fill` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--icon-size` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--message-bar-background-color` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--page-nav-button-background-color` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--page-nav-button-background-color-hover` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--page-nav-button-text-color-hover` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--page-nav-button-text-color-selected` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--panel-background-color` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--panel-border-radius` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--tab-background-color-selected` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--toolbar-field-background-color` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--toolbar-field-background-color-focus` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--toolbar-field-border-color-focus` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--toolbarbutton-border-radius` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `--button-padding` | vardiff:overridden | 影響なし | 定義は同じか、たどった先の Nova・AI ウィンドウ・テーマの値が変わっただけ。15 ケースの撮影(default・dark・alpenglow を含む)は 154 と同じ |
| `browser.theme.native-theme` | ledger:unresolved | 誤検出 | 154 と同じ。既定値がない |
| `browser.design-tokens.nova` | ledger:unresolved | 誤検出 | 154 と同じ。参照はコメントだけ |
| `--urlbarView-second-line-indent` | pref:browser.nova.enabled:off-to-on:gone | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.urlbarView-userContext-icon` | pref:browser.nova.enabled:off-to-on:kind | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.urlbarView-userContext-iconMode` | pref:browser.nova.enabled:off-to-on:kind | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.urlbarView-userContext-textMode` | pref:browser.nova.enabled:off-to-on:kind | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--urlbarView-second-line-indent` | pref:browser.nova.enabled:off-to-on:vardef | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `#appMenu-fxa-label2` | pref:browser.nova.enabled:off-to-on:hidden | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `#browser` | pref:browser.nova.enabled:off-to-on:layout | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `#customization-container` | pref:browser.nova.enabled:off-to-on:layout | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `#sidebar-container` | pref:browser.nova.enabled:off-to-on:layout | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.panel-header` | pref:browser.nova.enabled:off-to-on:layout | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.tab-context-line` | pref:browser.nova.enabled:off-to-on:layout | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.urlbarView-row-body-top` | pref:browser.nova.enabled:off-to-on:layout | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.urlbarView-userContext-icon` | pref:browser.nova.enabled:on:kind | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.urlbarView-userContext-iconMode` | pref:browser.nova.enabled:on:kind | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.urlbarView-userContext-textMode` | pref:browser.nova.enabled:on:kind | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.panel-header` | pref:browser.nova.enabled:on:layout | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.tab-context-line` | pref:browser.nova.enabled:on:layout | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `#sidebar-box` | pref:sidebar.revamp:on:layout | 影響なし | 154 と同じ分岐。sidebar の撮影は 154 と同じ |
| `#sidebar-header` | pref:browser.nova.enabled:jshidden | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `#sidebar-header` | pref:sidebar.revamp:jshidden | 影響なし | 154 と同じ分岐。sidebar の撮影は 154 と同じ |
| `#sidebar-header` | pref:sidebar.updatedBookmarks.enabled:jshidden | 影響なし | 154 と同じ分岐。sidebar の撮影は 154 と同じ |
| `--button-background-color-ghost-hover` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--focus-outline-color` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--link-color` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbarbutton-background-color-active` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbarbutton-background-color-hover` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--tabs-navbar-separator-color` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--urlbar-height` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--background-color-canvas` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-background-color-hover` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-border` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-border-color-ghost` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-icon-fill` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-background-color-hover` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-background-color-selected` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-text-color-hover` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-text-color-selected` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--panel-border-radius` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--tab-loading-fill` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-field-border-color-focus` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-padding` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--panel-background-color` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-background-color-ghost-hover` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-text-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--chrome-content-separator-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--focus-outline-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--link-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-background-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbarbutton-background-color-active` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbarbutton-background-color-hover` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--urlbar-input-container-padding` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--urlbarView-second-line-indent` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--tabs-navbar-separator-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-text-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--urlbar-height` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--background-color-canvas` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-background-color-hover` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-border` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-border-color-ghost` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-icon-fill` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-size-icon` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-text-color-hover` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--content-search-handoff-ui-caret-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--content-search-handoff-ui-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--content-search-handoff-ui-fill` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--icon-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--message-bar-background-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--newtab-text-primary-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--newtab-text-secondary-text` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-background-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-background-color-hover` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-text-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-text-color-hover` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-text-color-selected` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--panel-background-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--panel-text-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--tab-background-color-selected` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--tab-min-height` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-field-background-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-field-background-color-focus` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-field-border-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-field-border-color-focus` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-field-text-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-field-text-color-focus` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbarbutton-padding-inner` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--content-search-handoff-ui-background-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-background-color-selected` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-indicator-width` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--panel-border-radius` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--panel-padding` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--tab-loading-fill` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化。Nova を有効にした撮影で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-border` | pref:sidebar.revamp:on-vardiff | 影響なし | 154 と同じ分岐。sidebar の撮影は 154 と同じ |
| `--button-border-color-ghost` | pref:sidebar.revamp:on-vardiff | 影響なし | 154 と同じ分岐。sidebar の撮影は 154 と同じ |
| `--chrome-content-separator-color` | pref:sidebar.revamp:off-to-on-vardiff | 影響なし | 154 と同じ分岐。sidebar の撮影は 154 と同じ |
| `--button-border` | pref:sidebar.revamp:off-to-on-vardiff | 影響なし | 154 と同じ分岐。sidebar の撮影は 154 と同じ |
| `--button-border-color-ghost` | pref:sidebar.revamp:off-to-on-vardiff | 影響なし | 154 と同じ分岐。sidebar の撮影は 154 と同じ |
| `#appMenu_help_reportBrokenSite` | checks:kind | 誤検出 | JS が `"appMenu_" + node.id` で作る id。155 からヘルプのパネルに出る(パッチ 5)。menu_sweep で要素を確認 |
