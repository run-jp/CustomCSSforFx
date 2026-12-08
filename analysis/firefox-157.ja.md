# Firefox 156 → 157

手順書 `docs/agent-procedure.ja.md` で進めた。修正と確認まで終えた(公開は依頼者の OK 待ち)。

## 結論

- **157 の重さ:重い。** Nova(`browser.nova.enabled`)と新しいサイドバー(`sidebar.revamp`)が正式版で既定で有効になり、アドレスバーは `[breakout]` から `popover` で開く作りに変わった。156 の対応タグ `firefox-156-2026-12-08` の上に積む。
- **直したもの**
  1. **アドレスバーが開いたときの規則が効かない**:`#urlbar[breakout]` / `[breakout-extend]` がなくなり、開いたアドレスバーは `#urlbar[popover-open]`。広がりは `--urlbar-input-growth-open-*`、`--urlbar-background-overhang-open` で決まる。`megabar_expanding_breakout_disabled` などの条件を書き換えた。Nova では候補の行が角丸になり、`ac_popup_megabar_result_separator` の線を内側の箱に移した(パッチ 1)。
  2. **候補の一覧の配置が崩れる**(`title_and_url_50percent_width`(既定)、`url_and_title_50percent_width`、`two_lines`、`url_only`):Nova の行は `.urlbarView-row-body-top` と no-wrap の箱で組み立て、タイトルと URL が重なったり、一覧が横にスクロールしたりした(157 は一覧が `overflow: auto`)。コンテナーのタブへの切り替えの行では、コンテナーの名前やアイコンがボタンに重なった。全配置を Nova 有効・無効の両方で直した(パッチ 2)。
  3. **`toolbar_mode_icons_and_text` のボタンの文字の端が欠ける**:文字の箱はボタンの角丸で切り取られ、Nova の丸いボタンで端が欠けた(パッチ 3)。
  4. **`custom_backforward_connected_to_location_bar` のアドレスバーの右端に白い角**:Nova のアドレスバーは角が丸く、後ろの箱の 11〜12px の角が外にはみ出した(パッチ 4)。
  5. **タブの色のモジュール**(`default_tabs_with_colors`、`default_tabs_photon`、`_alt`):Nova は選択中のタブの背景の 1 枚目を境界線の領域だけに塗り、`.tab-background` に透明の境界線を付ける。色が細い縁にしか出ず、photon ではコンテナーの線が内側にずれた(パッチ 5)。
  6. **`findbar_compact` の検索欄が縮まない**:Nova の最小の高さと丸い端(パッチ 6)。
  7. **`aboutconfig_compact_appearance` の `#search-container`**:about:config にない id(about:preferences のもの)。規則を消した(パッチ 7)。
  8. **`aboutnewtab/dark_appearance` の `#snippets`、`#snippet`、`#searchIcon`**:新しいタブページにない。消した(パッチ 8)。`#searchSubmit` と `#searchSuggestionTable` は検索欄のシャドウ DOM の中にあり、`userContent.css` の規則が当たる(実機で `fill`・背景を測定)ので残した。
- **Firefox 側の変化(修正不要)**:Nova 無効でも、はみ出すタイトルの端を Firefox が薄くする(`[overflow]` のマスク)。縦のタブ(展開)の高さが 2px 減る(`contain: size layout`)。about:preferences の検索欄が `display: flex` になり、管理の通知との間隔が変わる。
  9. **`sidebar_header_icons`(_colorized)の旧サイドバーのメニューで、設定で出るパネルにアイコンがない**:AI チャットボット、ページアシスタント、パスワード、リソースモニター(`#sidebar-switcher-genai-chat`、`-genai-page-assist`、`-megalist`、`-resourcemonitor`)。Firefox のパネルのアイコンと色を足した(パッチ 9)。
  10. **新しいサイドバーでは `sidebar_header_icons`(_colorized)が効かない**:JS が見出し `#sidebar-header` を隠す。`sidebar.visibility=hide-launcher`(横のタブでランチャーを隠す)のときだけ、各パネルの見出しにパネルの一覧(`sidebar-panel-switcher` の `panel-list`)が出る。項目には id も属性もないので、一覧での位置でアイコンを付ける。位置は、設定で出るパネル(`browser.ml.chat.enabled`、`browser.ml.pageAssist.enabled`、`sidebar.openTabsPanel.enabled`、`browser.contextual-password-manager.enabled`、`browser.resourceMonitor.enabled`)の有無でずれるので、`-moz-pref()` の組み合わせごとに書く(`tools/sidebar_switcher_icons.py` が生成)。アイコンは `--panel-item-icon`、色は `--panel-item-fill`。選択中のパネルは Firefox のチェックの印のまま。AI ウィンドウ(`browser.smartwindow.enabled` のときだけ使える)は一覧から AI チャットボットを外し、サイドバーの文書からは AI ウィンドウかどうかを見分けられないので、AI チャットボットが出ていて AI ウィンドウを使える設定のときは、位置で決める規則を当てない(最後の「サイドバーをカスタマイズ」だけ)(パッチ 10)。
  11. **_colorized などのダーク用の色が、既定のテーマのダーク表示と組み込みの Dark テーマで当たらない**:どちらも `:root` に `[lwtheme]` が付かない(157 で実測)。暗い背景用の色を `@media (-moz-content-prefers-color-scheme: dark)` / `(prefers-color-scheme: dark)` の中で `:root[lwtheme]:not([style*='--lwt-header-image'])` を条件に書いていたので、アイコンは明るい背景用の色のままで、暗い背景で見えにくかった。条件から `[lwtheme]` を外した(`tools/dark_media_default_theme.py`)。対象は `appbutton_popup_icons_colorized`、`buttons/icons_colorized`、`context_bfrsb_icons_colorized`、`sidebar_header_icons_colorized`、`locationbar/icons_colorized`、`identitybox_colors`、`tab_audio_icon_colorized`、`default_dark_theme_darker`、`menubar_color`。`appbutton_popup_icons_colorized` の紫の一覧に、ダーク用だけ抜けていた翻訳のボタンを足した(パッチ 11)。

## パッチ

| # | 内容 | ファイル | コミット |
| --- | --- | --- | --- |
| 1 | `[breakout]` を `[popover-open]` と変数に | `megabar_expanding_breakout_disabled`、`ac_popup_megabar_compact_results`、`urlbar_restore_visible_border`、`ac_popup_megabar_result_separator`、`increase_ui_font_size` | `c0373b4` |
| 2 | Nova の行と、コンテナーのタブへの切り替えの行の配置 | `ac_popup_megabar_title_and_url_50percent_width`、`_two_lines`、`ac_popup_megabar_url_and_title_50percent_width`、`ac_popup_megabar_url_only` | `f838b81` |
| 3 | 文字の箱の角を四角に | `toolbar_mode_icons_and_text` | `2ae9bf4` |
| 4 | 後ろの箱の角を `--urlbar-border-radius` に(Nova) | `custom_backforward_connected_to_location_bar` | `338aecd` |
| 5 | 選択中のタブの背景を `border-box` まで、photon の境界線とコンテナーの線 | `default_tabs_with_colors`、`default_tabs_photon`、`_alt` | `5437bb0` |
| 6 | 検索欄の最小の高さと内側の余白(Nova) | `findbar_compact` | `e3f3dd6` |
| 7 | about:config にない `#search-container` の規則を削除 | `aboutconfig_compact_appearance` | `f1e7003` |
| 8 | 新しいタブページにない id の規則を削除 | `aboutnewtab/dark_appearance` | `7229bd7` |
| 9 | 旧サイドバーのメニューの、設定で出るパネルのアイコンと色 | `sidebar_header_icons`、`_colorized` | `0e6bde4` |
| 10 | 新しいサイドバーのパネルの一覧(`hide-launcher`)のアイコンと色 | `sidebar_header_icons`、`_colorized`、`userChrome.css` の説明 | `96509dc`、`e92f52f` |
| 11 | ダーク用の色の条件から `[lwtheme]` を外す | 9 モジュール(結論の 11) | `92597d6` |

ツールと手順:`f6400cb`(`newtab_files.py`)、`0abd50b`(手順書 6 章)、`afd8529`・`98e3375`(`sidebar_switcher_icons.py`、パッチ 10 の生成)、`794bf43`(`dark_media_default_theme.py`、パッチ 11 の書き換え)、`85ad003`(手順書 5.5 章・6 章・付録)。

## 設定と影響

`browser.nova.enabled` と `sidebar.revamp` が release-flip(157 から正式版で既定で有効)。台帳の説明に追記した。新しい候補の `browser.highlightToSearch.*` は UI のファイルから参照されない(`firefox.js` だけ)。

## 実機確認

Windows 11 実機の Firefox 157.0.1 と 156.0.1(en-US と ja)。A = 156 + タグ、B = 157 + タグ、C = 157 + `fix157`(修正後)。撮影は作業フォルダーの `run-157/` にあり、リポジトリには置いていない。

| 確認 | 結果 |
| --- | --- |
| 15 ケースの撮影、en・ja(B → C) | 差は `urlbar` の全ケース(パッチ 1・2)、`tabs-photon`・`transparent`(パッチ 5)、`buttons`(パッチ 3・4)と、`default` のページの横スクロールバーのつまみ、ja の about:addons の文字の描画の揺れだけ |
| Nova 無効の撮影(B 無効 → C 無効、en) | 差は `urlbar`(パッチ 1・2)と上の揺れだけ。A → C 無効では、`urlbar` の差はタイトルの端の薄まり(Firefox 側)だけ |
| A → C(en・ja) | 全画面に Nova の差(色、角丸、余白)。修正した部分の崩れは残っていない |
| `scene.py suite`(B → C、A → C) | B → C:`urlbar-rows`(行の高さ 38 → 32px、URL の幅。パッチ 1・2)、`selected-tab-photon` の境界線(パッチ 5)、`findbar` の高さ 29 → 22px(パッチ 6)。ほかの 8 測定は同じ |
| `menu_sweep.py`(C、en・ja) | en・ja とも文字のずれ 0 件 |
| 候補の一覧(`scene.py run`、全配置 × Nova on/off、履歴・開いているタブ・コンテナーのタブ) | 一覧の `scrollWidth` が幅と同じ(はみ出しなし)。`two_lines` の Nova 有効で、Firefox が隠す切り替えの行の URL(`visibility: collapse`)だけが右に出るが、スクロールしない |
| ボタンの文字(`toolbar_mode_text`、`appbutton_on_navbar_icon_and_label`) | Nova 有効・無効とも欠けない |
| 縦のタブ(展開)× `classic_squared_tabs`、`_australized`、`default_tabs_reduce_height`、`increase_ui_font_size` | 156 と同じ見た目(高さ 2px 減は Firefox 側) |
| サイドバー(revamp 有効・無効 × Nova 有効・無効)、`sidebar_width_unrestricted`、`sidebar_show_on_hover` | 156 と同じ。幅の制限の解除も同じ |
| `findbar_on_top`(既定、Nova 無効、`tabs_below_main_content`、`tabs_below_navigation_toolbar`、縦のタブ、分割表示) | どれも上に出る |
| `tabs_below_navigation_toolbar`、`tab_audio_icon_colorized`、`default_tabs_tab_line_red_for_unloaded_tabs` | 156 と同じ(Nova の音声アイコンは 20px、Nova 自身の大きさ) |
| 新しいタブページ(`dark_appearance` ほか 3 モジュール) | 156 と同じ。パッチ 8 の前後で画素が同じ、シャドウ DOM の中の色も同じ |
| `syntaxcheck.js`(タグ → 修正後) | `megabar_expanding_breakout_disabled` の規則が 7 → 6(意図した削除)。ほかは同数か増 |
| `undefvarcheck.py` | 0 件 |
| `deadcheck.py --markup --all` | 157 で C を見た結果は、156 のタグを 156 で見た結果から 2 行減っただけ |
| `check-step.sh`(修正前・修正後) | どちらも完走(`check-step.done` あり)。生データは `analysis/raw/firefox-157/`(修正後は `on-work/`)。両方の全 228 項目を下の「機械チェックの仕分け」で仕分けた |
| 外部の報告(`r/FirefoxCSS`) | 下の表 |

`r/FirefoxCSS` の 157 の時期の投稿:

| 投稿の内容 | 扱い |
| --- | --- |
| サイドバーの見出しのアイコンが出ない、幅を変えられない | アイコンは新しいサイドバーで見出しが隠れるため。`hide-launcher` のパネルの一覧にアイコンを付けた(パッチ 10)。幅は CCSS の規則ではなく、`sidebar_width_unrestricted` は 156 と同じに効く |
| ページ内検索バーが上に出ない | `findbar_on_top` を有効にした全構成で上に出る。再現しない |
| 機能の一覧(タブ列の位置、タブの色、音声アイコン、ブックマーク、メニュー) | 上の表のとおり崩れなし。崩れたのは候補の一覧とタブの色(パッチ 2・5) |
| 縦のタブの間隔(Nova) | 上の表のとおり。高さ 2px 減は Firefox 側 |

**同じ型の洗い出し**(`samepattern.py a65ea93..HEAD`、`git grep`)

- パッチ 1:`[breakout`、`--urlbar-width`、`--urlbar-height`、`--urlbar-input-container-padding` はどこにも残っていない。`.urlbar-input-container` は 157 にもある。
- パッチ 2:`.urlbarView-*` を使うほかのモジュール(`background_logo`、`highlighting_aero`、`search_engines_hidden`、`searchwith_and_visit_items_hidden`、`suggest_label_hidden`、`result_font_size`)は、Nova 有効・無効ではみ出しなし。
- パッチ 5:選択中のタブの背景を塗るモジュールを洗い出した。`classic_squared_tabs`(_australized)はタブの背景を透明にして別の要素に塗り、`default_tabs_enhanced` は選択中のタブを塗らない。
- パッチ 3:ラベルを出すモジュールは上の表。
- パッチ 7・8:ページを限った規則の id を、そのページのソース(シャドウ DOM のテンプレートを含む)と照らした。ないのは実行時に組み立てる `category-*` だけ。

**手順とツールの抜け**

| 抜け | 再現した条件 | 反映 |
| --- | --- | --- |
| 新しいタブページの CSS とマークアップがツリーにない | 157 の Firefox のリポジトリには `activity-stream.css` と `activity-stream.bundle.js` がない(ビルド時に作る)。`check-step.sh` が `.top-site-outer` などを「消えた」と出し、`deadcheck.py` が使われている名前を「ない」と出した | `tools/newtab_files.py` で、インストール済みの Firefox の `omni.ja` からツリーへ写す(手順書 1 章の 4) |
| `deadcheck.py` がページを限った規則の空振りを見つけない | id が別の about: ページにあれば「ある」と数える(about:config の `#search-container`) | 手順書 6 章:ページのソースで確かめる |
| 撮影用プロファイルで新しいタブページが描かれない | 背景だけになる | 手順書 6 章:`--pref` を 3 つ付けて撮る |
| ダーク用の色が `[lwtheme]` を条件にしていて当たらない | 既定のテーマのダーク表示と組み込みの Dark テーマで `:root` に `[lwtheme]` がない。撮影のケースに OS のダークモードがない | 手順書 5.5 章・6 章:`dark_media_default_theme.py --check` で探す。OS のダークモードは `--pref ui.systemUsesDarkTheme=1` で撮る |

## 未確認・判断待ち

- 無し。パッチ 10 は、依頼者が位置で決める方式と AI ウィンドウの件を聞いたうえで「残す」と決めた。

**サイドバーのアイコンの実機確認**(157.0.1 英語版・日本語版)

| 構成 | 結果 |
| --- | --- |
| 旧サイドバー(`sidebar.revamp=false`)、en・ja、_colorized あり・なし | 全項目にアイコン。AI チャットボット、パスワード、ページアシスタント、リソースモニターにも付き、色も付く |
| `hide-launcher`、既定の設定、en・ja、_colorized あり・なし | AI チャットボット、他の端末からのタブ、ブックマーク、パスワード、サイドバーをカスタマイズにアイコン。選択中の履歴はチェックの印 |
| `hide-launcher`、AI チャットボット無効 | 位置がずれずに正しいアイコン |
| `hide-launcher`、設定で出るパネルを全部有効 | 9 項目すべて正しいアイコン |
| `hide-launcher`、AI チャットボットとパスワード無効、リソースモニター有効 | 正しいアイコン |
| `hide-launcher`、ダークテーマ、_colorized | ダーク用の色 |
| `hide-launcher`、AI ウィンドウを使える設定(`browser.smartwindow.enabled=true`)、en・ja | 「サイドバーをカスタマイズ」だけにアイコン。ほかは文字だけ(ずれたアイコンは出ない) |
| 同上で AI チャットボット無効 | 全項目に正しいアイコン |
| 既定(縦のランチャー) | 一覧は出ない(Firefox の作り)。モジュールは何もしない |

**ダーク用の色の実機確認**(パッチ 11、撮影と測定は作業フォルダーの `run-157/`)

| 構成 | 結果 |
| --- | --- |
| OS のダークモード(`ui.systemUsesDarkTheme=1`)、en・ja、`default` と `menus` | 修正前は全モジュールが明るい背景用の色(`#4169e1`、`#800080`、青、緑など)。修正後はダーク用の色(`#00d2ff`、`#ff00ff`、`lightgreen` など)。アプリのメニュー、右クリックメニュー、ツールバー、識別情報の背景、音声のアイコンで測定し、撮影で目視 |
| 組み込みの Dark テーマ、en | ツールバーなどのアイコンがダーク用の色に変わった(修正前は明るい背景用の色) |
| Alpenglow(背景画像のあるテーマ)、en | 変化なし |
| `default_dark_theme_darker`、OS のダークモード、en | 修正前はツールバーが黒くならなかった。修正後は `#nav-bar` と `#TabsToolbar` が黒。明るい表示では変化なし |
| 既定(明るい)、en・ja | 色の変化なし。差はページのスクロールバーなどの揺れだけ |

## 作業時間とトークン

| 段階 | 時間 | トークン |
| --- | --- | --- |
| 1・2. 確認と修正(2026-12-07 16:46〜21:55 UTC) | 約 5 時間 10 分(利用上限での停止を含む。最終の確認の実行が約 40 分) | 主のモデル:会話の文脈で約 35 万(途中で 1 回要約)。軽いモデル:約 42 万(check-step 2 回、撮影 2 回、最終の確認 1 回) |
| サイドバーのアイコン(パッチ 9・10、23:29〜23:50 UTC) | 約 20 分 | 主のモデル:約 6 万。軽いモデルは使わず、実機の確認は主のモデルで実行 |

156 の修正の段階は約 1 時間 20 分、主のモデル約 28 万、軽いモデル約 7 万。

## 機械チェックの仕分け

| 項目 | 出どころ | 扱い | メモ |
| --- | --- | --- | --- |
| `--urlbar-width` | checks:gone | パッチ | `[breakout]` の規則とともに使わなくなった。パッチ 1 |
| `--urlbarView-second-line-indent` | checks:gone | 実機で確認 | Nova の分岐(`view-proton.css`)にだけ定義が移った。`two_lines` は Nova 無効の分岐でだけ使い、Nova 無効の撮影と `scene.py run` で 2 行目の字下げが 156 と同じ |
| `.icon-wrapper` | checks:gone | 誤検出 | 修正前の実行では新しいタブページの CSS がツリーになかった(`newtab_files.py` の前)。修正後の実行には出ない。`top_sites_larger_favicons` は実機で 156 と同じ |
| `.top-site-outer` | checks:gone | 誤検出 | 同上 |
| `[breakout` | checks:gone | パッチ | アドレスバーは `[popover-open]` で開く。パッチ 1 |
| `[breakout-extend` | checks:gone | パッチ | 同上 |
| `.context-menu` | checks:kind | 誤検出 | 新しいタブページの CSS がツリーになかった(修正前の実行だけ) |
| `.tile` | checks:kind | 誤検出 | 同上 |
| `.urlbarView-userContext-icon` | checks:kind | 実機で確認 | Nova の行では `.urlbarView-user-context` に。`two_lines` のこの規則は Nova 無効の分岐だけで、コンテナーのタブへの切り替えの行を撮影と測定で確かめた。Nova はパッチ 2 |
| `.urlbarView-userContext-iconMode` | checks:kind | 実機で確認 | 同上 |
| `.urlbarView-userContext-textMode` | checks:kind | 実機で確認 | 同上 |
| `--urlbarView-second-line-indent` | checks:vardef | 実機で確認 | 同上 |
| `--newtab-background-card` | checks:varuse | 誤検出 | 新しいタブページの CSS がツリーになかった(修正前の実行だけ。`newtab_files.py` の後は Firefox が読む) |
| `--newtab-element-secondary-active-color` | checks:varuse | 誤検出 | 新しいタブページの CSS がツリーになかった(修正前の実行だけ。`newtab_files.py` の後は Firefox が読む) |
| `--newtab-element-secondary-color` | checks:varuse | 誤検出 | 新しいタブページの CSS がツリーになかった(修正前の実行だけ。`newtab_files.py` の後は Firefox が読む) |
| `--newtab-element-secondary-hover-color` | checks:varuse | 誤検出 | 新しいタブページの CSS がツリーになかった(修正前の実行だけ。`newtab_files.py` の後は Firefox が読む) |
| `--newtab-primary-element-text-color` | checks:varuse | 誤検出 | 新しいタブページの CSS がツリーになかった(修正前の実行だけ。`newtab_files.py` の後は Firefox が読む) |
| `--newtab-text-secondary-text` | checks:varuse | 誤検出 | 新しいタブページの CSS がツリーになかった(修正前の実行だけ。`newtab_files.py` の後は Firefox が読む) |
| `--newtab-wordmark-color` | checks:varuse | 誤検出 | 新しいタブページの CSS がツリーになかった(修正前の実行だけ。`newtab_files.py` の後は Firefox が読む) |
| `#appMenu-fxa-label2` | checks:hidden | 影響なし | サインインしていないときに Firefox が隠す 2 行目の文字。`appbutton_popup_icons` はアイコンを付けるだけで、`menu_sweep.py` は en・ja とも文字のずれ 0 件 |
| `.addon-description` | checks:hidden | 影響なし | テーマの一覧のカードでだけ Firefox が説明を隠す。モジュールは表示を強制しない |
| `.search-label` | checks:hidden | 影響なし | about:addons の検索欄のラベルを Firefox が隠す。モジュールは色と大きさだけ |
| `#browser` | checks:layout | 実機で確認 | `box-sizing`・`display: flex` の明示。`tabs_below_main_content` と `addonbar_move_bookmarks_toolbar_to_bottom` で `#browser`・タブ列・ブックマークツールバーの位置と大きさが 156 と同じ(Nova 有効は 1px 上、Nova 自身の差) |
| `#search-container` | checks:layout | パッチ | about:preferences は `display: flex` に。`preferences_alternative_appearance`(_v2)は検索欄と管理の通知の間が flex の `gap` に変わり、位置が 27px 上(v2 は 14px 下)。崩れではない(実機の測定)。about:config にはこの id がなく、`aboutconfig_compact_appearance` の規則を消した(パッチ 7) |
| `#sidebar-box` | checks:layout | 実機で確認 | `position: relative`。`sidebar_show_on_hover` の幅(8px)、`sidebar_width_unrestricted` の幅(120・900px)が 156 と同じ |
| `.addon-description` | checks:layout | 影響なし | 同上(`display: none`) |
| `.close-icon` | checks:layout | 誤検出 | 新しいタブページの CSS がツリーになかった(修正前の実行だけ) |
| `.icon` | checks:layout | 誤検出 | 同上 |
| `.meta` | checks:layout | 誤検出 | 同上 |
| `.panel-header` | checks:layout | 影響なし | `unified_extensions_button_popup_icons_only`(_horizontal)はこの見出しを隠すだけ |
| `.search-wrapper` | checks:layout | 誤検出 | 同上 |
| `.searchmode-switcher` | checks:layout | 影響なし | `urlbar_searchmode_switcher_hidden` は `display: none !important` で隠す |
| `.tab-content` | checks:layout | 実機で確認 | 縦のタブ(展開)の `contain: size layout`。`classic_squared_tabs`、`_australized`、`default_tabs_reduce_height`、`increase_ui_font_size` で文字が欠けない(高さ 2px 減、Nova の有無で同じ) |
| `.urlbarView` | checks:layout | 実機で確認 | 候補の一覧。パッチ 1・2 の後、全配置 × Nova on/off で横にはみ出さない(`scene.py run` の測定と撮影) |
| `.urlbarView-body-outer` | checks:layout | 実機で確認 | 同上 |
| `.urlbarView-row` | checks:layout | 実機で確認 | `position: relative`。同上 |
| `.urlbarView-row-body-top` | checks:layout | パッチ | Nova の行の組み立て。パッチ 2 |
| `--button-background-color-ghost-hover` | vardiff:borrowed | 影響なし | `tab_audio_icon` のホバーの色を Firefox(Nova)から借りる。借りるのが意図 |
| `--button-text-color` | vardiff:borrowed | 影響なし | about:addons のボタンの文字色を Firefox から借りる |
| `--chrome-content-separator-color` | vardiff:borrowed | 実機で確認 | Nova の色に。`tabs-photon` の撮影で崩れなし |
| `--focus-outline-color` | vardiff:borrowed | 影響なし | フォーカスの輪の色を Firefox から借りる |
| `--link-color` | vardiff:borrowed | 実機で確認 | Nova の色に。`two_lines` の行を撮影で確認 |
| `--space-small` | vardiff:borrowed | 実機で確認 | 定義の書き方が変わった。about:preferences の位置は上の `#search-container` |
| `--toolbar-background-color` | vardiff:borrowed | 実機で確認 | Nova の色に。default・dark・alpenglow の撮影で崩れなし |
| `--toolbar-text-color` | vardiff:borrowed | 実機で確認 | 同上 |
| `--toolbarbutton-background-color-active` | vardiff:borrowed | 実機で確認 | `buttons` の撮影で崩れなし(文字の欠けはパッチ 3) |
| `--toolbarbutton-background-color-hover` | vardiff:borrowed | 実機で確認 | 同上 |
| `--urlbar-height` | vardiff:borrowed | パッチ | パッチ 1 で使わなくなった |
| `--urlbar-input-container-padding` | vardiff:borrowed | パッチ | 同上 |
| `--urlbarView-second-line-indent` | vardiff:borrowed | 実機で確認 | Nova 無効の分岐だけで使う。Nova 無効の撮影で同じ |
| `--tabs-navbar-separator-color` | vardiff:borrowed | 実機で確認 | 同上(`default_tabs_photon_alt`、`scene.py run`) |
| `--background-color-canvas` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--button-background-color-hover` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--button-border` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--button-border-color-ghost` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--button-icon-fill` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--button-min-height-small` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--button-size-icon` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--button-size-icon-small` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--button-text-color-hover` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--content-search-handoff-ui-background-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--content-search-handoff-ui-caret-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--content-search-handoff-ui-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--content-search-handoff-ui-fill` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--icon-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--main-margin-start` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--message-bar-background-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--newtab-background-card` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--newtab-background-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--newtab-background-color-secondary` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--newtab-element-active-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--newtab-element-hover-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--newtab-element-secondary-active-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--newtab-element-secondary-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--newtab-element-secondary-hover-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--newtab-primary-element-text-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--newtab-text-primary-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--newtab-text-secondary-text` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--newtab-wordmark-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--page-nav-button-background-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--page-nav-button-background-color-hover` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--page-nav-button-text-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--page-nav-button-text-color-hover` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--page-nav-button-text-color-selected` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--panel-background-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--panel-menuitem-margin` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--panel-text-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--sidebar-width` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--tab-background-color-selected` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--tab-loading-fill` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--tab-min-height` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--toolbar-field-background-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--toolbar-field-background-color-focus` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--toolbar-field-border-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--toolbar-field-border-color-focus` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--toolbar-field-text-color` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--toolbar-field-text-color-focus` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--toolbarbutton-padding-inner` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--button-border-radius` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--button-padding` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--page-nav-button-background-color-selected` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--page-nav-button-indicator-width` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--panel-border-radius` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--panel-menuitem-padding` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--panel-padding` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `--toolbarbutton-border-radius` | vardiff:overridden | 影響なし | CCSS が自分で値を入れる。Firefox 側の定義の変化(主に Nova の既定化)は上書きされ、Firefox が読まなくなった変数は最終の check-step の varuse に出ていない |
| `#sidebar-header` | jshidden | パッチ | 新しいサイドバー(157 で既定)では JS が見出しを隠す。`hide-launcher` のパネルの一覧に規則を足した(パッチ 10) |
| `browser.theme.native-theme` | ledger:unresolved | 誤検出 | 156 と同じ。既定値がない |
| `browser.design-tokens.nova` | ledger:unresolved | 誤検出 | 156 と同じ。参照はコメントだけ |
| `browser.privateWindowRedesign.enabled` | ledger:unresolved | 影響なし | 156 と同じ。既定値も CSS の分岐もない |
| `.urlbarView` | pref:browser.nova.enabled:on:layout | 実機で確認 | 同上 |
| `#sidebar-header` | pref:sidebar.revamp:jshidden | パッチ | 同上 |
| `#sidebar-header` | pref:sidebar.updatedBookmarks.enabled:jshidden | 影響なし | 正式版では無効のまま(台帳) |
| `--button-background-color-ghost-hover` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-text-color` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--chrome-content-separator-color` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--focus-outline-color` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--link-color` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--tabs-navbar-separator-color` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-background-color` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-text-color` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbarbutton-background-color-active` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbarbutton-background-color-hover` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--urlbar-height` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--urlbar-input-container-padding` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--background-color-canvas` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-background-color-hover` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-border` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-border-color-ghost` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-icon-fill` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-text-color-hover` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--content-search-handoff-ui-background-color` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--content-search-handoff-ui-caret-color` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--content-search-handoff-ui-color` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--content-search-handoff-ui-fill` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--icon-color` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--message-bar-background-color` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--newtab-text-primary-color` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--newtab-text-secondary-text` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--page-nav-button-background-color` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--page-nav-button-background-color-hover` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--page-nav-button-background-color-selected` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--page-nav-button-text-color` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--page-nav-button-text-color-hover` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--page-nav-button-text-color-selected` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--panel-background-color` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--panel-text-color` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--tab-background-color-selected` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--tab-loading-fill` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--tab-min-height` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-field-background-color` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-field-background-color-focus` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-field-border-color` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-field-border-color-focus` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-field-text-color` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-field-text-color-focus` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbarbutton-padding-inner` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-padding` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--panel-menuitem-padding` | pref:browser.nova.enabled:on-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-background-color-ghost-hover` | pref:browser.nova.enabled:off-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-text-color` | pref:browser.nova.enabled:off-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--chrome-content-separator-color` | pref:browser.nova.enabled:off-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--focus-outline-color` | pref:browser.nova.enabled:off-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--link-color` | pref:browser.nova.enabled:off-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-background-color` | pref:browser.nova.enabled:off-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-text-color` | pref:browser.nova.enabled:off-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbarbutton-background-color-active` | pref:browser.nova.enabled:off-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbarbutton-background-color-hover` | pref:browser.nova.enabled:off-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--urlbar-height` | pref:browser.nova.enabled:off-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--urlbar-input-container-padding` | pref:browser.nova.enabled:off-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--urlbarView-second-line-indent` | pref:browser.nova.enabled:off-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--background-color-canvas` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-background-color-hover` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-border` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-border-color-ghost` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-border-radius` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-icon-fill` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-padding` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--button-text-color-hover` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--content-search-handoff-ui-background-color` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--icon-color` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--message-bar-background-color` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--page-nav-button-background-color` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--page-nav-button-background-color-hover` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--page-nav-button-text-color` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--page-nav-button-text-color-hover` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--page-nav-button-text-color-selected` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--panel-background-color` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--panel-border-radius` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--panel-menuitem-padding` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--panel-text-color` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--tab-background-color-selected` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--tab-loading-fill` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--tab-min-height` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-field-background-color` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-field-background-color-focus` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-field-border-color` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-field-border-color-focus` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-field-text-color` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-field-text-color-focus` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbar-padding-inline` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbarbutton-border-radius` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--toolbarbutton-padding-inner` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--chrome-content-separator-color` | pref:sidebar.revamp:on-vardiff | 実機で確認 | 新しいサイドバーの有無で値が変わる。ブックマークのサイドバーを revamp 有効・無効、Nova 有効・無効で撮り、156 と同じ |
| `--button-border` | pref:sidebar.revamp:on-vardiff | 実機で確認 | 新しいサイドバーの有無で値が変わる。ブックマークのサイドバーを revamp 有効・無効、Nova 有効・無効で撮り、156 と同じ |
| `--button-border-color-ghost` | pref:sidebar.revamp:on-vardiff | 実機で確認 | 新しいサイドバーの有無で値が変わる。ブックマークのサイドバーを revamp 有効・無効、Nova 有効・無効で撮り、156 と同じ |
| `--chrome-content-separator-color` | pref:sidebar.revamp:off-vardiff | 実機で確認 | 新しいサイドバーの有無で値が変わる。ブックマークのサイドバーを revamp 有効・無効、Nova 有効・無効で撮り、156 と同じ |
| `--tabs-navbar-separator-color` | pref:sidebar.revamp:off-vardiff | 実機で確認 | 新しいサイドバーの有無で値が変わる。ブックマークのサイドバーを revamp 有効・無効、Nova 有効・無効で撮り、156 と同じ |
| `--button-border` | pref:sidebar.revamp:off-vardiff | 実機で確認 | 新しいサイドバーの有無で値が変わる。ブックマークのサイドバーを revamp 有効・無効、Nova 有効・無効で撮り、156 と同じ |
| `--button-border-color-ghost` | pref:sidebar.revamp:off-vardiff | 実機で確認 | 新しいサイドバーの有無で値が変わる。ブックマークのサイドバーを revamp 有効・無効、Nova 有効・無効で撮り、156 と同じ |
| `--toolbar-field-border-color` | pref:sidebar.revamp:off-vardiff | 実機で確認 | 新しいサイドバーの有無で値が変わる。ブックマークのサイドバーを revamp 有効・無効、Nova 有効・無効で撮り、156 と同じ |
| `--urlbar-border-radius` | vardiff:borrowed | パッチ | パッチ 4 で Nova のアドレスバーの角に合わせて読む |
| `--urlbar-background-overhang-open` | vardiff:overridden | パッチ | パッチ 1 で入れた値(Firefox の開いたときの広がり) |
| `--urlbar-input-growth-open-block` | vardiff:overridden | パッチ | パッチ 1 で入れた値(Firefox の開いたときの広がり) |
| `--urlbar-input-growth-open-inline` | vardiff:overridden | パッチ | パッチ 1 で入れた値(Firefox の開いたときの広がり) |
| `--urlbarView-margin-block` | vardiff:overridden | パッチ | パッチ 1 で入れた値(Firefox の開いたときの広がり) |
| `--urlbarView-margin-inline` | vardiff:overridden | パッチ | パッチ 1 で入れた値(Firefox の開いたときの広がり) |
| `--urlbar-border-radius` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--urlbar-border-radius` | pref:browser.nova.enabled:off-vardiff | 実機で確認 | Nova の有無で値が変わる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--newtab-background-card` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--newtab-background-color` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--newtab-background-color-secondary` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--newtab-element-active-color` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--newtab-element-hover-color` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--urlbar-input-growth-open-block` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--urlbar-input-growth-open-inline` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--urlbarView-margin-block` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
| `--urlbarView-margin-inline` | pref:browser.nova.enabled:off-vardiff | 影響なし | CCSS が自分で値を入れる。最終の撮影で Nova 有効(既定、`cf-en`・`cf-ja`)と無効(`cfoff-en`)の両方を見た |
