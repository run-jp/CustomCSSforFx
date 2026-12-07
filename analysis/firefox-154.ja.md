# Firefox 153 → 154

2026-12-06 に手順書 `docs/agent-procedure.ja.md` で進めた。実機の Firefox で画面と計算済みスタイル(styleprobe)を比べて判断し、静的チェックは候補の絞り込みに使った。

## 結論

- **154 の重さ:軽。master パッチ 5 本(CSS のコミット 5)。** 対応完了。153 の対応タグ `firefox-153-2026-12-07`(`67bbbbb`)の上でやり直した(下の「やり直し」)。改名された変数の古い名前は、153 の `8a77081` で消した(153 のメモのパッチ 15)。
  1. **設定・アドオン画面のカテゴリーの選択中の文字色**:154 で `moz-page-nav-button` の選択中の文字色が、`--page-nav-button-indicator-color` から新しい `--page-nav-button-text-color-selected` に分かれた(左の帯の色は `--page-nav-button-indicator-background-color` に改名)。既定で有効な `preferences_alternative_appearance.css`(と `_v2`)、`addons_manager_alternative_appearance.css` は前者で文字色を決めていたので、選択中のカテゴリーの文字が青(アクセントの色)になった。古い変数の指定を新しい変数に置き換えた(154 に古い変数はない)。帯は CustomCSSforFx が幅 0 にしているので、改名の影響はない。
  2. **アドレスバーの URL の前の間隔が倍になった**:153 では、サイト情報と URL の間の間隔がサイト情報の `margin-inline-end: var(--urlbar-input-gap)` だった(153 のパッチ 6 で、`ac_popup_megabar_compact_results.css` もこれを使う)。154 で Firefox は同じ間隔を `.urlbar-input-box` の `margin-inline-start` に移した。CustomCSSforFx がサイト情報の側にも入れているので、ページを開いた状態で間隔が 2 倍(6.22px → 12.43px)になった。ページを開いた状態(`pageproxystate="valid"`)だけ `.urlbar-input-box` の側を差し引いた。入力中はサイト情報が隠れて Firefox の間隔だけになるので、そのまま残す。
  3. **その他のツールに増えた「Edit PDF…」**(`#appmenu-edit-pdf-button`):アイコンがなく、文字が上の項目とそろわなかった。`appbutton_popup_icons.css` に `chrome://global/skin/icons/edit.svg` のアイコン、`appbutton_popup_icons_colorized.css` で同じ組の色を付けた。
  4. **154 に要素がなくなった規則**:アカウントのパネルの作り直しで、「今すぐ同期」「端末を接続」「同期の設定」「タブを送信」のボタン(`#PanelUI-fxa-menu-syncnow-button`、`-connect-device-button`、`-sync-prefs-button`、`-sendtab-button`)がなくなった。名前は Firefox の CSS にだけ残り、どの要素にも当たらない。`appbutton_popup_icons(_colorized)` と `send_to_device_menuitems_hidden` の規則を消した(`tools/prune_dead.py`)。
  5. **作り直されたアカウントのパネルと、≡ メニューの新しい項目**:アカウントのパネルに増えた項目(同期の状態、「今すぐ同期」の印、同期の設定、端末の追加・管理、見つからない端末の案内、端末の一覧の「すべてのタブを見る」「このページを送信」、「Get Firefox mobile」)と、≡ メニューの新しい項目(プロフィールの作成、プロフィールの一覧のパネルの 3 項目、友だちに紹介 `#appMenu-referrals-button`)にアイコンがなく、文字がほかの項目とそろわなかった。`appbutton_popup_icons.css` にアイコン、`appbutton_popup_icons_colorized.css` で同じ組の色を付けた。プロフィールのアバター(`#appMenu-profiles-button`)と 154 で増えたプロフィールの作成のボタンは、箱を 20×16px にし、Firefox が iconic な項目の文字の前に入れる 6px を消した。プロフィールの項目は、撮影用プロフィールを `profiles.ini` に登録して出した(下の「状態によってだけ出る項目」)。
- そのほかの Firefox の変化(Firefox View ボタンが新しいプロファイルのタブ列から外れた、アカウントのパネルの作り直し、全体の `:where([hidden]) { display: none !important }`、リロード・停止ボタンのアニメーションの廃止、ブックマークの文字の `display` が `flex` → `block`)は、実機で確かめて崩れがなかった。

## この段で入れたパッチ

| # | 内容 | ファイル |
| --- | --- | --- |
| 1 | `--page-nav-button-indicator-color` の指定を `--page-nav-button-text-color-selected` に | `preferences_alternative_appearance.css`、`preferences_alternative_appearance_v2.css`、`addons_manager_alternative_appearance.css` |
| 2 | `#urlbar[pageproxystate="valid"] .urlbar-input-box` の `margin-inline-start` を `0` に | `ac_popup_megabar_compact_results.css` |
| 3 | `#appmenu-edit-pdf-button` のアイコンと色 | `appbutton_popup_icons.css`、`appbutton_popup_icons_colorized.css` |
| 4 | アカウントのパネルのなくなったボタンの規則を削除 | `appbutton_popup_icons.css`、`appbutton_popup_icons_colorized.css`、`send_to_device_menuitems_hidden.css` |
| 5 | アカウントのパネルと ≡ メニューの新しい項目のアイコンと色、プロフィールの項目の箱 | `appbutton_popup_icons.css`、`appbutton_popup_icons_colorized.css` |

## 台帳

変更なし。

| pref | 正式版 | Nightly | 段階 |
| --- | --- | --- | --- |
| `browser.nova.enabled` | false | false | off |
| `sidebar.revamp` | false | true | nightly-on(153 と同じ) |
| `sidebar.updatedBookmarks.enabled` | false | false → true | nightly-on。CustomCSSforFx に、この設定で変わる規則はない(`css 0/0`) |

載せなかった候補:`browser.aboutwelcome.experimentsGate.enabled`(初回起動の案内)、`browser.backup.archive.enabled` / `browser.backup.restore.enabled`(バックアップの機能)、`browser.smartwindow.autoTabGrouping.enabled`(AI ウィンドウ)。どれも `css 0/0` で、既存の UI を置き換えるものではない。`prefdiff` の `browser.compactmode.auto.threshold`(自動のコンパクト表示は Nova のときだけ)、`browser.tabs.contextmenu.altstructure.enabled`(正式版で false)、`browser.referrals.enabled`(正式版で false。≡ メニューの `#appMenu-referrals-button` は隠れたまま)も同じ。

## やり直し(2026-12-07)

153 のタグを `firefox-153-2026-12-06`(`91fa982`)に付け直したので、`work` に `master` を取り込み(`current/` は `91fa982` と同じ)、その上で 154 の修正を当て直した。

- パッチ 1〜3 は当て直し、154 だけを対象にする形に直した。パッチ 1 は古い変数の指定を残さず新しい変数に移し、パッチ 2 は 152 以前のための式をやめて `0` にした。
- パッチ 4・5 はこの段で足した。パッチ 4 は `tools/deadcheck.py --markup`(Firefox の CSS にだけ残る名前も出す)で見つけた。CCSS が自分で宣言して読む名前や Firefox の CSS に残る名前なので、`undefvarcheck.py` と以前の `deadcheck.py` には出なかった。`tools/oldvars.py`(前の版の Firefox にだけあった変数名)で見つけた古い変数名は、153 の名前なので 153 で消した。パッチ 5 はサインインしたプロフィールと `profiles.ini` の登録で見つけた。
- `master` は `firefox-153-2026-12-07`(`67bbbbb`)の上に、パッチ 1〜5 を `c0ea0ec`、`90a3eef`、`99985cd`、`4fac856`、`b3370ad` と `32919b5`(パッチ 5 の続き。≡ メニューの「プロフィールを作成」の色の付け忘れ)として積んだ。
- 最初の対応で入れた `addonlists_show_buttons_instead_of_menu_popup` の 154 の修正(`panel-list` の `--panel-padding-block`)は当て直さなかった。153 のやり直しでこのモジュールを書き直し、`panel-list` は `position: absolute` で行の高さに入らない。オプション(と `_compact_view`、`_more_compact_view` の組)を有効にしてテーマの一覧を 153 のタグの 153、154、修正後の 154 で測ると、カードの高さは 149 / 43 / 24px でどれも同じ、説明文も 153 と同じ位置に出る。`panel-list` の上下の余白は 7.5px → 4px に変わったが、高さには効かない。

### 確認(153.0.4 / 154.0.1、en-US と ja)

| 確認 | 結果 |
| --- | --- |
| 15 ケースの撮影(B = 154 + `89e537d`、C = 154 + `e368fb8`、D = 154 + `f977164`) | B → C はアドレスバーの間隔(パッチ 2)、設定・アドオン画面の選択中のカテゴリー(パッチ 1)、その他のツール(パッチ 3)、≡ メニューの「プロフィールを作成」の文字の位置(パッチ 5)だけ。C → D は「プロフィールを作成」のアイコンが黒から青になっただけ(`alpenglow` の about:addons の文字の差は、同じコミットを撮り直すと消える撮影の揺れ)。en-US と ja で同じ。A → B の Firefox 側の変化は最初の対応と同じ(下の「固定の画面の比較」) |
| 計算済みスタイル(`default`、`--sizes`) | A → B は Firefox View ボタン、リロード・停止ボタンのアニメーション、タブの幅、`#urlbar-input` の高さだけ。B → C は差なし(識別子の増減はパッチ 3・4 の名前だけ) |
| 設定画面の検索欄のフォーカスの枠 | 154 で外側に 2px 離れた(`outline-offset: 0` → `2px`)。CustomCSSforFx なし(`toolkit.legacyUserProfileCustomizations.stylesheets` を false)でも同じなので Firefox 側の変化 |
| ハイコントラスト(`ui.useAccessibilityTheme=1`、明るい・暗いシステム配色) | `classic_squared_tabs`、`_australized`、`default_tabs_with_colors` のタブの色と文字色が 153 のタグの 153 と同じ。`toolbar_mode_icons_and_text` の文字の枠も 154 で消えている。Windows のコントラストテーマでの実機確認はしていない。154 はこの設定での再現で足りると判断した |
| `selector_check.js` | en・ja とも 0 件 |
| `undefvarcheck.py`、`oldvars.py` | 0 件 |
| `deadcheck.py --markup` | 残るのは実行時に組み立てる名前(`wrapper-firefox-view-button`、`category-*`、`urlbarView-button-*`、`urlbarView-dynamic-*`)、拡張機能の id、ほかのモジュールで定義する CCSS 自身の設定用の変数だけ。どれも 153 のツリーでも出る |
| `syntaxcheck.js`(`67bbbbb` → `f977164`) | 7 ファイルで、ルール数が減ったものはない。`appbutton_popup_icons.css` は 134 → 156(パッチ 4 で消し、パッチ 3・5 で足した)、`ac_popup_megabar_compact_results.css` は 7 → 8 |
| `colorized_pair_check.py` | `e368fb8` で `#appMenu-create-profile-button` に色がなかった(153 の対の「プロフィール」は青)。`32919b5` で青の組に入れた。残るのは `#appmenu-developer-tools-view`(パネルの入れ物で、中の項目の切り替えのアイコンだけを変える)と、`icons_custom_icons_fx88` の 2 つ(`#downloads-indicator-anchor` は親の `#downloads-button` の色を継ぐ。`#save-to-pocket-button` は 153 のパッチ 18 で消した) |
| `check-step.sh` | 修正後(`on-work/`)を含めて回し直した。最初の対応から増えた項目は、153 のやり直しで書き直した about:addons のモジュールが使う変数(下の表)。アカウントのパネルの名前と `--page-nav-button-indicator-color` は、修正後の結果から消えた |
| 外部の報告 | `Aris-t2/CustomCSSforFx` の Issues に、最初の対応のあとで増えた 154 の報告はない |


### 状態によってだけ出る項目

- **プロフィールの項目**:撮影用プロフィールは `-profile` で起動していて、`profiles.ini` に何もないと `SelectableProfileService` が無効になり、≡ メニューとアカウントのパネルにプロフィールの項目が出なかった。撮影用プロフィールを `profiles.ini` に登録して出した。154 では、プロフィールがないときのボタンが「プロフィールを作成」(`#appMenu-create-profile-button`、`#PanelUI-fxa-menu-create-profile-button`)になり、プロフィールの一覧のパネル(`#PanelUI-all-profiles`)が増えた。
- **サインインした状態**:使い捨てのプロフィールでアカウントにサインインし、ツールバーのアカウントのボタンからパネルを開いた(パネルのプロフィールの項目は、≡ メニューから開いたときは Firefox が隠す)。同期の状態、同期の設定、端末の一覧、「すべてのタブを見る」「このページを送信」、「Get Firefox mobile」を、CustomCSSforFx の有無と色付きアイコンのオプションで撮り、文字の位置を測った。同期を設定したときだけ出る項目は JS で出した。撮った画像にはアカウントのメールアドレスが写るので、リポジトリに置いていない。
- **≡ メニューの全項目**:`tools/visual/menu_sweep.py` で、≡ メニューのすべてのパネル(まだ開いていないパネルも)のすべての項目を出し、文字の始まりをアイコンのオプションの有無で比べた。`e368fb8` で en-US と ja とも 0 件。状態によってだけ出る項目(新しいクラシックウィンドウ、タブグループ、チャットの履歴、拡張機能、翻訳)は 153 にもあるので、153 で直した(153 のメモのパッチ 16・17)。
- **撮影の設定で出ない画面**(`e368fb8` と、すべてのオプションを外した状態を en-US で比べた):複数のタブを閉じるときの確認、≡ メニューのボタンに向けた機能の案内、ページの翻訳のパネル、初回起動の画面、情報バー、更新のバナー。どれも崩れはない。機能の案内は、153 と同じく「Firefox」ボタンの左下に出る。

## 実機での確認結果

2026-12-06、Windows 11 実機の Firefox 154.0.1 en-US(インストーラーの SHA256 を `SHA256SUMS` と照合し、`SHA256SUMS.asc` の署名を Mozilla のリリース鍵で確認、Authenticode 署名も有効。`firefox.exe` の版も 154.0.1)、153.0.4 en-US、152.0.6 en-US で確認した。ja 版も同じ方法で入れたが、文字の収まりに関わる変更がなかったので撮影には使っていない。

### 固定の画面の比較(5.5.1、15 ケース)

| 比べたもの | 結果 |
| --- | --- |
| A → B(153 と 154、どちらも 153 のタグ `firefox-153-2026-12-06`) | すべてのケースでタブ列(Firefox View ボタンがなくなり、タブが広がった)とアドレスバー(URL が約 6px 右へ)。`default`・`dark`・`alpenglow` の設定・アドオン画面(選択中のカテゴリーの文字が青)、≡ メニューの「その他のツール」(Edit PDF が増えた)、ブックマークメニュー、タブの右クリックメニュー |
| B → C(154 で 153 のタグと修正後のコミット `b2481b4`) | アドレスバーの間隔(パッチ 2。どの画面にも写るツールバーの部分)、設定・アドオン画面(パッチ 1)、「その他のツール」(パッチ 3)だけが変わった |
| A → C(153 のタグの 153 と、修正後の 154) | 下の Firefox 側の変化を除いて 153 と同じ。選択中のカテゴリーの文字は 153 と同じ黒(ダークでは白地に黒)に戻った |
| 153 で 153 のタグと修正後のコミット(15 ケース) | 画素単位で同じ。修正は 153(ESR の系列)の見た目を変えない |

Firefox 側の変化(154 を CustomCSSforFx なしで撮った `bare` でも同じものを確かめた):

- Firefox View ボタンが、新しいプロファイルの既定の配置から外れた(CustomizableUI の移行)。
- ブックマークメニューに「Sync Bookmarks to Mobile」(`#bookmarksRemoteTabsPromo`)が増えた。CustomCSSforFx にこのメニューのアイコンのモジュールはない。
- タブの右クリックメニューの「New」の印がなくなり、区切り線に id が付いた。
- 選択中のカテゴリーの文字が太字(`--font-weight-semibold`)になった。

C の画像(`dark` を含む)を一通り目で見て、新しい崩れはなかった。

### 計算済みスタイルの比較(5.5.3)

- 15 ケースすべてで、A → B、B → C、153 のタグ → 153 の修正後を `styleprobe.py compare --sizes` で比べた。
- A → B の差は、Firefox View ボタンがなくなったことによる要素の番号のずれとタブの幅、`#urlbar-input` の高さ(18 → 30px)だけ。B → C と、153 のタグ → 153 の修正後は差なし(パッチ 1 は about: のページ、パッチ 2 は styleprobe が測らないアドレスバーの中の余白、パッチ 3 は開いたメニュー)。
- パッチ 2 の間隔は `scene.py run` で、about:license、https のページ、入力中の 3 つの状態で測った。サイト情報と URL の間は、修正前が 152 で 4 / 4 / 4px、153 で 6.22px、154 で 12.43 / 12.43 / 6.22px。修正後は 152 で 4px、153 と 154 で 6.22px(どの状態も)。`identitybox_labels_hidden` を有効にしても同じ。

### 操作や設定を切り替えた状態の確認

1. **アカウントのパネル**:154 で作り直され、「今すぐ同期」「端末を接続」「同期の設定」「タブを送信」のボタンがなくなり、同期の状態のボタン、「Get Firefox mobile」、端末の一覧が増えた。消えた id の規則は当たらなくなっただけ(下の表)。増えた項目は、サインインしたプロフィールで確かめてパッチ 5 で直した(下の「状態によってだけ出る項目」)。
2. **Firefox View ボタンを戻した状態**:新しいプロファイルで外れても、使っていた利用者のプロファイルには残る。ボタンをタブ列に戻し、既定の構成(`classic_squared_tabs` を含む)、`firefox_view_button_alternative_icon`、`default_tabs_photon`、`tabs_multiple_lines`、`tabs_below_navigation_toolbar`、`icons_colorized` を 1 つずつ有効にして、153 と 154 で撮った。ボタンの位置と大きさ(20 × 27px、`tabs_multiple_lines` で 28px)と見た目は 153 と同じ。
3. **ブックマークツールバーの文字**(`.bookmark-item > .toolbarbutton-text` の `display` が `flex` → `block`):オプションなし、`toolbar_mode_icons_and_text`、`toolbar_mode_text`、`bookmarks_toolbar_multiple_lines`、`buttons_on_bookmarks_toolbar_classic_appearance` で、153 と 154 の項目と文字の位置・大きさを測った。どれも 153 と同じ。
4. **about:addons のテーマのボタン**(`addonlists_show_buttons_instead_of_menu_popup`、`userContent.css` のオプションで既定では無効。静的チェックの `--button-text-color`):テーマの一覧を開き、`moz-button` の文字色を 153 と 154 で測った。同じ(`rgb(21, 20, 26)`、無効のボタンは `rgb(128, 128, 128)`)。画面も画素単位で同じ。
5. **アドレスバーの候補**:`urlbar` ケースの候補の一覧は、154 でも 153 と同じ(角は丸くなっていない)。外部の報告の「候補の角が丸い」(下)は 154 のものではない。
6. **新しいタブページのトップサイト**(`top_sites_larger_favicons.css`、`userContent.css` のオプションで既定では無効。静的チェックの `.top-site-outer`):`@import` を有効にした一時的なコミットで、撮影用プロファイルの新しいタブページとフィード、既定のトップサイトを有効にして、153 と 154 でオプションの有無を撮った。オプションでアイコンが大きくなる範囲は 153 と 154 で同じで、有効にした画面どうしの差は、タイルの部分で明るさ 1 段階の 360 画素だけ。違うのは「ショートカットを追加」が紫の丸いボタンになったことで、オプションなしでも同じ(Firefox 側の変化)。

### 機械チェック

- `node tools/syntaxcheck.js . firefox-153-2026-12-06 b2481b4`:変えた 6 ファイルで、ルール数が減ったものなし(`appbutton_popup_icons.css` は 125 → 127、`ac_popup_megabar_compact_results.css` は 7 → 8。about: のページのファイルは Chromium が `@-moz-document` を読まないので 0 → 0)。
- `check-step.sh` を修正後の CSS と台帳で回し直した(`on-work/`)。増えたのは、パッチ 1 で使い始めた `--page-nav-button-text-color-selected` だけ(下の表)。

### 外部の報告との照合(7 章)

- **`Aris-t2/CustomCSSforFx#722`**(154 のころの書き込み、2026-08〜10):
  - 08-21〜22、154 の公開の話:サイドバーと設定画面の検索欄のフォーカスの枠の位置は、報告者の好み(Firefox のデザインの変更)。ページ内検索で見つからないときの色の不具合は、154 で Firefox 側が直した。
  - 08-18、「154 でほぼ問題ない」という書き込み。
- **`Aris-t2/CustomCSSforFx#795`**:09-04、アドレスバーの候補の角が丸い(「たぶん 155 か 154 で入った」)。154 では 153 と同じで丸くない(上の 5)。155 の段で照合する。
- `Aris-t2/CustomCSSforFx` の Issues(最新は #797、157 の話)とこの fork の Discussions に、154 の報告はなかった。`r/FirefoxCSS` は 153 の段で 2026 年 7 月以降の投稿を読み、154 のころのものはなかった。後の版の投稿(155.0.1、159、160)は、その版の段で読む。

## 機械チェックの仕分け

| 項目 | 出どころ | 扱い | メモ |
| --- | --- | --- | --- |
| `#PanelUI-fxa-menu-sync-prefs-button` | checks:gone | 影響なし | アカウントのパネルの作り直しで消えた。規則はアイコンを付けるだけで、新しいパネルは崩れていない(実機で確認)。パッチ 4 で消した |
| `#PanelUI-fxa-menu-connect-device-button` | checks:kind | 影響なし | 同上 |
| `#PanelUI-fxa-menu-sendtab-button` | checks:kind | 影響なし | 同上。「タブを送信」はサインインのときの端末の一覧に移った。`send_to_device_menuitems_hidden.css` の規則もパッチ 4 で消した |
| `#PanelUI-fxa-menu-syncnow-button` | checks:kind | 影響なし | 同上 |
| `.toolbar-items` | checks:kind | 影響なし | 要素はマークアップに残っている。消えたのは Firefox の CSS の AI ウィンドウの規則の中の言及だけ。タブ列の画面は 153 と同じ |
| `--page-nav-button-indicator-color` | checks:varuse | パッチ | パッチ 1。選択中の文字色は `--page-nav-button-text-color-selected`、帯の色は `--page-nav-button-indicator-background-color` に分かれた。帯は幅 0 なので文字色だけ新しい変数に移した |
| `hidden` | checks:attr | 影響なし | 減ったのは `browser-sync.js`(アカウントのパネル)と `moreFromMozilla.js` の `setAttribute("hidden", …)`。CCSS の `[hidden="true"]` の規則は `#whats-new-menu-button` だけで、対象にしていない |
| `overflowedItem` | checks:attr | 影響なし | 減ったのは Firefox の CSS の言及。`browser-addons.js` は今も `"true"` を付ける |
| `#stop-button` | checks:layout | 影響なし | リロード・停止ボタンのアニメーション(`.toolbarbutton-animatable-box`)がなくなった。CCSS の規則はアニメーションを隠す・色を付けるだけで、当たらなくなっただけ。ボタンの画面は 153 と同じ |
| `.icon` | checks:layout | 影響なし | `display: flex` が消えたのは AI ウィンドウの初回の画面(`firstrun.css`)。CCSS の `.icon` は新しいタブページと通知バー |
| `.panel-subview-body` | checks:layout | 影響なし | `:where(:not([hidden]))` の条件が外れただけ(全体の `[hidden]` の規則が入ったため)。値は同じ |
| `.search-one-offs` | checks:layout | 影響なし | 同上(`:not([hidden])` が外れただけ) |
| `.toolbarbutton-text` | checks:layout | 影響なし | `.bookmark-item > .toolbarbutton-text` が `flex` → `block`。4 つのモジュールで文字の位置と大きさが 153 と同じ(上の 3) |
| `.top-site-outer` | checks:layout | 影響なし | `position: relative` が外側の箱にも付いた(内側の `.top-site-inner` は前から)。`top_sites_larger_favicons.css` を有効にした新しいタブページのトップサイトは、153 と同じ(上の 6) |
| `--button-background-color-ghost-hover` | vardiff:borrowed | 影響なし | 値が `color-mix(… var(--background-color-box))` に変わった。Nova などの文脈の値も増えた。`tab_audio_icon` の対象は変わらない |
| `--button-text-color` | vardiff:borrowed | 影響なし | 変わったのはアドレスバーの中のボタンの文脈(`urlbar-searchbar.css`)。about:addons のテーマのボタンの文字色は 153 と同じ(上の 4) |
| `--chrome-content-separator-color` | vardiff:borrowed | 影響なし | 増えたのは AI ウィンドウの Nova のテーマ(`transparent`)だけ |
| `--focus-outline-color` | vardiff:borrowed | 影響なし | 定義は同じ。たどった先の Nova などの色の値が変わっただけ |
| `--text-color` | vardiff:borrowed | 影響なし | 定義が `var(--color-violet-desaturated-…, <153 と同じ色>)` になった。予備の値は 153 と同じで、設定画面の画面も同じ |
| `--toolbar-background-color` | vardiff:borrowed | 影響なし | 定義は同じ。たどった先の Nova などの値が変わっただけ。`dark` の画面は A → C で CCSS なしと同じ差だけ |
| `--urlbarView-second-line-indent` | vardiff:borrowed | 影響なし | `--urlbarView-favicon-width` が `--urlbarview-favicon-size` に改名され、式も追随した。値は同じ(`urlbar` ケースの候補の一覧は 153 と同じ) |
| `--background-color-canvas` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている。増えたのは Nova などの文脈の値 |
| `--button-border` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている(153 のパッチ 3)。たどった先の色の値が変わっただけ |
| `--button-border-color-ghost` | vardiff:overridden | 影響なし | 同上 |
| `--button-border-radius` | vardiff:overridden | 影響なし | 新しい文脈の値が変わっただけ。153 のパッチ 3 の `0px` はテーマのボタンだけ |
| `--button-icon-fill` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている。たどった先の色の値が変わっただけ |
| `--content-search-handoff-ui-caret-color` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている(新しいタブページ)。たどった先の色の値が変わっただけ |
| `--content-search-handoff-ui-color` | vardiff:overridden | 影響なし | 同上 |
| `--content-search-handoff-ui-fill` | vardiff:overridden | 影響なし | 同上 |
| `--icon-color` | vardiff:overridden | 影響なし | 同上 |
| `--newtab-text-primary-color` | vardiff:overridden | 影響なし | 同上 |
| `--newtab-text-secondary-text` | vardiff:overridden | 影響なし | 同上 |
| `--page-nav-button-background-color` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている。たどった先の Nova などの値が変わっただけ。画面は A → C で 153 と同じ |
| `--page-nav-button-background-color-hover` | vardiff:overridden | 影響なし | 同上 |
| `--page-nav-button-indicator-color` | vardiff:overridden | パッチ | パッチ 1(上の checks:varuse と同じ) |
| `--page-nav-button-indicator-width` | vardiff:overridden | 影響なし | `var(--dimension-4)` が `4px` になっただけ。CCSS は `0px` を入れている |
| `--page-nav-button-text-color` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている。たどった先の Nova などの値が変わっただけ |
| `--page-nav-button-text-color-hover` | vardiff:overridden | 影響なし | 同上 |
| `--panel-background-color` | vardiff:overridden | 影響なし | 変わったのは `#confirmation-hint`(「コピーしました」などの小さな表示)の色。`popup_menus_menu_background.css` の指定は 153 と同じに当たる |
| `--panel-border-radius` | vardiff:overridden | 影響なし | `16px` が `var(--border-radius-large)` と書かれるようになった文脈がある。CCSS(`popup_compact_menus_squared.css`)は自分の値を入れている |
| `--panel-padding` | vardiff:overridden | 影響なし | 変わったのは `#confirmation-hint` と AI ウィンドウのタブの整理のパネル。CCSS(`popup_compact_menus.css`)は自分の値を入れている |
| `--panel-text-color` | vardiff:overridden | 影響なし | `--panel-background-color` と同じ(`#confirmation-hint`) |
| `--tab-background-color-selected` | vardiff:overridden | 影響なし | 定義は同じ。たどった先の Nova などの値が変わっただけ |
| `--toolbar-field-background-color` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている(`urlbar_background_old_colors.css`)。たどった先の値が変わっただけ |
| `--toolbar-field-background-color-focus` | vardiff:overridden | 影響なし | 同上 |
| `--toolbar-field-border-color` | vardiff:overridden | 影響なし | 同上 |
| `--toolbar-field-border-color-focus` | vardiff:overridden | 影響なし | 同上 |
| `--toolbar-field-text-color` | vardiff:overridden | 影響なし | 同上 |
| `--toolbar-field-text-color-focus` | vardiff:overridden | 影響なし | 同上 |
| `--button-font-size` | vardiff:overridden | 影響なし | 新しい文脈(Nova、AI ウィンドウなど)の値だけが増えた |
| `--button-size-icon` | vardiff:overridden | 影響なし | 同上 |
| `--icon-size` | vardiff:overridden | 影響なし | 同上 |
| `--tab-min-height` | vardiff:overridden | 影響なし | 同上(自動のコンパクト表示は Nova のときだけ) |
| `--toolbarbutton-border-radius` | vardiff:overridden | 影響なし | 同上 |
| `--toolbarbutton-padding-inner` | vardiff:overridden | 影響なし | 同上 |
| `#category-general` | jshidden | 影響なし | `preferences.js` が新しい設定(`browser.shell.customIcon.enabled`)を読むようになって一覧に出ただけ。カテゴリーを隠す・出す処理は 153 と同じ |
| `#category-experimental` | jshidden | 影響なし | 同上 |
| `#category-more-from-mozilla` | jshidden | 影響なし | 同上 |
| `browser.theme.native-theme` | ledger:unresolved | 誤検出 | 増えた参照は `BuiltInThemeConfig.sys.mjs` のコメントだけ。`firefox.js` に既定値がない |
| `browser.design-tokens.nova` | ledger:unresolved | 誤検出 | 153 と同じ。残る参照はコメントだけ |
| `#sidebar-header` | pref:sidebar.revamp:jshidden | 影響なし | 148 で対応済みの新サイドバーの分岐。`sidebar` の画面は同じ |
| `#sidebar-header` | pref:sidebar.updatedBookmarks.enabled:jshidden | 影響なし | 同上 |
| `--button-border` | pref:sidebar.revamp:on-vardiff | 影響なし | vardiff の同じ行と同じ(`sidebar.revamp` を切り替えても変わらない理由は同じ) |
| `--button-border-color-ghost` | pref:sidebar.revamp:on-vardiff | 影響なし | 同上 |
| `--chrome-content-separator-color` | pref:sidebar.revamp:off-to-on-vardiff | 影響なし | 同上(増えたのは AI ウィンドウの Nova のテーマ) |
| `--button-border` | pref:sidebar.revamp:off-to-on-vardiff | 影響なし | 同上 |
| `--button-border-color-ghost` | pref:sidebar.revamp:off-to-on-vardiff | 影響なし | 同上 |
| `--button-background-color-hover` | vardiff:overridden | 影響なし | 153 のやり直しで書き直した `addons_manager_alternative_appearance.css`(既定で有効)が about:addons に自分の値(`Highlight`)を入れている。変わったのは Firefox の定義がたどる先の値だけ。about:addons の画面は A → C で Firefox 側の変化(タブ列、ブックマークのアイコン)を除いて同じ |
| `--button-min-height` | vardiff:overridden | 影響なし | 同じファイルが手動更新の見つかったときのボタンに `0px` を入れている。154 の `moz-button` も `min-height: var(--button-min-height)` で読む。増えたのは新しい文脈の値だけ |
| `--button-padding` | vardiff:overridden | 影響なし | 同上。154 で定義が `var(--button-padding-block) var(--button-padding-inline)` になったが、`moz-button` は今も `padding: var(--button-padding)` で読むので、CCSS の `0px` が効く |
| `--button-text-color-hover` | vardiff:overridden | 影響なし | 増えた定義はアドレスバーの中のボタンの文脈(`var(--urlbar-box-text-color-hover)`)。CCSS の値は about:addons の中だけ |
| `--message-bar-background-color` | vardiff:overridden | 影響なし | 増えたのは警告などの種類ごとの値。CCSS は明るい配色の about:addons の `moz-message-bar` に `white` を入れていて、154 の `moz-message-bar.css` も同じ変数で背景を決める |
| `--page-nav-button-text-color-selected` | vardiff:overridden | パッチ | 修正後(`on-work/`)に出る。パッチ 1 で入れた |

## 同じ型の洗い出し

- **`--page-nav-button-*`**:`current/` で使う 9 ファイルのうち、選択中の文字色を入れるのはパッチ 1 の 3 ファイルだけ。`addons_manager_alternative_appearance_compact_categories.css` などは幅・余白・表示だけで、変わった変数を使わない。
- **アドレスバーの間隔**:`--urlbar-input-gap` と `.urlbar-input-box` を使うのは、パッチ 2 のファイルと `identitybox_colors.css`(`border-image` を消すだけ)。`identitybox_labels_hidden` を有効にした間隔は上のとおり。
- **全体の `[hidden]` の規則**:Firefox の `!important`(作者のスタイル)は、CCSS の `!important`(利用者のスタイル)に負ける。影響するのは `!important` のない `display` の指定だけで、`current/` の 15 件はどれも `[hidden]` になる要素を対象にしていない。
- **新しいメニュー項目のアイコン**:154 で増えた項目のうち、CCSS がアイコンを付けるメニューにあるのは、「その他のツール」の「Edit PDF…」(パッチ 3)と、アカウントのパネルと ≡ メニューの項目(パッチ 5)。アカウントのパネルと、状態によってだけ出る ≡ メニューの項目は、撮影の状態では出ない。`menu_sweep.py` で全項目を出して、アイコンのオプションの有無で文字の始まりを比べ、en-US と ja とも 0 件にした(`#appMenu-referrals-button` は正式版で隠れているが、設定で出るので付けた)。`#menu_editPDF`(メニューバー)とブックマークメニューの項目は、アイコンを付けるモジュールのないメニュー。

## 未観測の範囲

- macOS と Linux は確かめていない(これまでと同じ)。
- 同期を設定した状態のアカウントのパネル(サインインまでは確かめた。同期を設定したときだけ出る項目は JS で出して見た)。

## 手順への反映

(生データは `analysis/raw/firefox-154/`。やり直しで回した結果に置き換えた。`check-step.log` は 153 → 154 で回した `check-step.sh` の画面出力。`on-work/` は修正後の CSS と台帳で回し直した結果)

- 手順書 5.5.2:`scene.py` の `--enable` / `--disable` は `userChrome.css` のオプションしか切り替えないので、`userContent.css` のオプションを一時的なコミットで有効にする方法と、新しいタブページを撮るときに足す設定(Marionette が中身を読み込まない設定にする)を足した(上の 6 で、最初はオプションが無効のまま、中身のない新しいタブページを撮っていた)。
- 手順書 5.4:N+1 に要素や変数がない規則を消す手順(`deadcheck.py --markup`、`prune_dead.py --decl`)と、改名された変数の古い名前を探す `oldvars.py` を足した(やり直しのパッチ 4・5 は、それまでのチェックに出なかった)。
- `tools/colorized_pair_check.py`(新規)と手順書 5.5「状態によってだけ出る項目」:アイコンのモジュールにあって `_colorized` のモジュールに色のない id を一覧にする。パッチ 5 で、アカウントのパネルの「プロフィールを作成」だけを色の組に入れ、≡ メニューの同じボタンを忘れていた。15 ケースの撮影で、≡ メニューのアイコンが黒いままなのを見つけた。
