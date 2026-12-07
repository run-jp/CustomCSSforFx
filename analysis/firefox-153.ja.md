# Firefox 152 → 153

2026-12-05〜06 に手順書 `docs/agent-procedure.ja.md` で進め、2026-12-06〜07 に 153.0.4 でやり直した(下の「やり直し」)。実機の Firefox で画面と計算済みスタイル(styleprobe)を比べて判断し、静的チェックは候補の絞り込みに使った。

## 結論

- **153 の重さ:中。master パッチ 11 本(CSS のコミット 11)、やり直しで CSS のコミット 28。**
  1. **アドオン画面のカテゴリー一覧の作り直し**:153 で about:addons の左の一覧(`categories-box`)が、設定画面と同じ `moz-page-nav` / `moz-page-nav-button` になった。既定で有効な `addons_manager_alternative_appearance.css` の色(選択中・ホバーの背景、色付きのアイコン)が当たらなくなり、`addons_manager_alternative_appearance_compact_categories.css`(アイコンだけの細い一覧)は幅 8px につぶれた。カテゴリーを常に表示・最後に置く・隠すオプション 4 つ(`availableupdates_category_always_visible`、`availableupdates_category_last_category`、`recentupdates_category_always_visible`、`recommendations_category_always_hidden`)も当たらなくなった。新しい要素に、`--page-nav-button-*` の変数と、Shadow DOM の中で完結するセレクター(`img.page-nav-icon[src=…]`、`.page-nav-icon + slot` など)で当て直した。
  2. **一覧の下のリンクの作り直し**:同じ作り直しで、「アドオンのサポート」(`#help-button`)が `moz-page-nav-button[support-page="addons-help"]` になった。`addons_support_always_hidden.css` で新しい要素も隠した。
  3. **テーマの「有効にする」ボタン**:`moz-button` になった。`addonlists_show_buttons_instead_of_menu_popup.css` で、文字が「Enabl」で切れ、枠と色がずれた。`moz-button` の変数(`--button-border` など)で 152 と同じ見た目に戻した。
  4. **サイドバーのランチャーの箱**:`<sidebar-main>` の外側の箱が `#sidebar-container` になった。`sidebar_show_on_hover.css` は `#sidebar-main` を隠していたので、新しい箱の線が残った(`Aris-t2/CustomCSSforFx#722` の報告と同じ)。両方を隠すようにした。
  5. **アドレスバーの変数の改名・削除**:`--urlbar-container-padding` が消え、`--urlbar-input-container-padding` になった。`megabar_expanding_breakout_disabled.css` で新しい名前を先に読むようにした。about:addons の `--grey-30` も消えたので、`addonlists_replace_button_labels_with_icons.css` で 152 の値(`#d7d7db`)を予備の値にした。
  6. **アドレスバーのサイト情報の後ろの間隔**:153 で、サイト情報と URL の間の間隔が、`.urlbar-input-box` の `margin-inline-start`(4px)から、サイト情報の `margin-inline-end: var(--urlbar-input-gap)`(0.45em)に移った。既定で有効な `ac_popup_megabar_compact_results.css` が `#identity-box` の `margin-inline-end` を `unset` にしていたので、間隔がなくなり URL がサイト情報に付いた。`var(--urlbar-input-gap)` にした(152 にはない変数なので、152 では今までどおり `unset` と同じ)。
  7. **組み込みのダークテーマのページ内検索バー**(153 で変わったものではない):既定で有効な `general_toolbar_colors.css` が、`:root:not([lwtheme])` で検索バーに明るい背景を当てていた。組み込みのダークテーマは `[lwtheme]` を付けないので、ダークテーマでも白地に白い文字になり、ボタンも見えなかった(152 でも同じ。`Aris-t2/CustomCSSforFx#722` の 153.5 ESR の報告)。ほかのツールバーと同じく、`@media not (prefers-color-scheme: dark)` の中に入れた(最初は `-moz-toolbar-prefers-color-scheme` も並べたが、153 はこの特性を知らない。やり直しの 3)。
  8. **`menubar_color.css` のダークテーマ**(153 で変わったものではない):7 と同じ原因で、このオプションを有効にすると、ダークテーマでもメニューバーが白地に黒い文字になった(同じ報告)。背景、文字色、ウィンドウのボタンの色を、7 と同じ条件の中に入れた。
  9. **`tab_toolbar_colors_force_menubar_color.css` のダークテーマ**(153 で変わったものではない):タブ列をメニューバーの色(明るい色)にするオプション。ダークテーマでもタブ列が白くなり、2 つ目のピン留めタブのアイコンが見えなくなった。7・8 と同じ条件の中に入れた。7・8 と同じ書き方のほかの色のオプション(`top_toolbar_colors_tabs_on_top`、`_tabs_not_on_top`、`_tabs_not_on_top_v2`)は、利用者が選んだ濃い色に白い文字を当てるもので、ダークテーマでも読める(152 と 153 で撮って確かめた)ので変えていない。
  10. **`default_tabs_photon.css` / `default_tabs_photon_alt.css` のダークテーマ**(153 で変わったものではない):`:root:not([lwtheme])` で、選択中のタブに明るい背景(`--classic_squared_tabs_active_tab`、`#f9f9fa`)を当てていた。ダークテーマでは文字とアイコンが白のままなので、選択中のタブの中身が見えなかった(152 でも同じ)。明るい背景を 7〜9 と同じ条件の中に入れ、ダークテーマでは軽量テーマ(`[lwtheme]`)のときと同じくツールバーの色を当てた。ツールバーの色を当てる側は `(-moz-toolbar-prefers-color-scheme: dark) and (prefers-color-scheme: dark)` で囲んでいたため 153 では一度も当たっておらず、やり直しの 3 で効くようになった。
  11. **`selection_color_for_dark_bg.css` のダークテーマ**(153 で変わったものではない):アドレスバーが暗いと、システム色の `Highlight` が半透明の青緑(`rgba(0, 221, 255, 0.306)`)になる。このオプションはそれを選択範囲の文字色にしていたので、組み込みのダークテーマ、Alpenglow、暗い軽量テーマのどれでも、選んだ文字がほとんど読めなかった(152 でも同じ)。`[lwtheme]` では白地に `AccentColor`(不透明。明るいテーマで出ていた色と同じ)の文字にし、組み込みのダークテーマでは当てずに Firefox 自身の選択色を使うようにした(7〜9 と同じ条件)。明るいテーマでは変えていない。
- 外部の報告と照合した(下の「外部の報告との照合」)。見つかった崩れはすべて直した。
- 台帳:`privacy.userContext.enabled`(コンテナータブ)が 153 で正式版の既定で有効になった(release-flip)。`browser.privatebrowsing.felt-privacy-v1` は 153 で設定ごと消え、常に有効になった。
- 静的チェックのツールを 2 つ直した(下の「手順への反映」)。
- やり直しで、153 に要素や変数がない規則の削除、Firefox が読めないセレクターとメディア特性の書き換え、about:addons と設定画面の作り直しへの追随を加えた。master のコミットは下の「やり直し」の表。

## この段で入れたパッチ

| # | 内容 | ファイル |
| --- | --- | --- |
| 1 | `categories-box moz-page-nav-button` に `--page-nav-button-*` で選択中・ホバーの色、`img.page-nav-icon[src=…]` で色付きのアイコン。コンパクト版は幅、余白、見出しの非表示 | `addons_manager_alternative_appearance.css`、`addons_manager_alternative_appearance_compact_categories.css`、`availableupdates_category_always_visible.css`、`availableupdates_category_last_category.css`、`recentupdates_category_always_visible.css`、`recommendations_category_always_hidden.css` |
| 2 | `categories-box moz-page-nav-button[support-page="addons-help"]` も隠す | `addons_support_always_hidden.css` |
| 3 | `moz-button.theme-enable-button` の中のボタンを箱に収める | `addonlists_show_buttons_instead_of_menu_popup.css` |
| 4 | `:is(#sidebar-main, #sidebar-container)` を隠す | `sidebar_show_on_hover.css` |
| 5 | `var(--urlbar-input-container-padding, var(--urlbar-container-padding))`、`var(--grey-30, #d7d7db)` | `megabar_expanding_breakout_disabled.css`、`addonlists_replace_button_labels_with_icons.css` |
| 6 | `#identity-box` の `margin-inline-end: var(--urlbar-input-gap)` | `ac_popup_megabar_compact_results.css` |
| 7 | 検索バーの背景をダークの配色では当てない | `general_toolbar_colors.css` |
| 8 | メニューバーの背景・文字色・ウィンドウのボタンの色をダークの配色では当てない | `menubar_color.css` |
| 9 | タブ列の背景をダークの配色では当てない | `tab_toolbar_colors_force_menubar_color.css` |
| 10 | 選択中のタブの明るい背景をダークの配色では当てず、ツールバーの色にする | `default_tabs_photon.css`、`default_tabs_photon_alt.css` |
| 11 | 選択範囲の色:`[lwtheme]` は白地に `AccentColor`、組み込みのダークの配色では当てない | `selection_color_for_dark_bg.css` |

古い識別子(`#help-button`、`#sidebar-main`、旧カテゴリー一覧の `#categories` / `.category`、`--urlbar-container-padding`、`--grey-30`)は、やり直しで消した(リリースは 153 だけを対象にする)。

## 台帳

| pref | 正式版 | Nightly | 段階 |
| --- | --- | --- | --- |
| `privacy.userContext.enabled` | false → **true** | true → true | release-flip。タブとリンクの右クリックメニューに「新しいコンテナータブで開く」、新しいタブのボタンにコンテナーのメニュー、設定画面にコンテナーの項目が出る。CustomCSSforFx に、コンテナーを切り替えて変わる規則はない(`css 0/0`)。タブの右クリックメニューは A → B の差に出たが、項目が 1 つ増えただけで崩れはない。設定画面のコンテナーの項目(153 で作り直された)も撮って確かめた |
| `browser.privatebrowsing.felt-privacy-v1` | true → (設定なし) | true → (設定なし) | old-gone。152 から有効で、153 で設定ごと消えた。メモを更新した |
| `sidebar.revamp` | false | true | nightly-on(Nimbus で正式版でも有効。パッチ 4 は新サイドバーで確かめた) |
| `browser.nova.enabled` | false | false | off |
| `sidebar.updatedBookmarks.enabled` | false | true → false | off |

載せなかった候補:`privacy.userContext.ui.enabled`(上の `privacy.userContext.enabled` と一緒に有効になる、同じ UI の設定)、`browser.ml.chat.shortcuts.smartwindow`(AI ウィンドウ)、`browser.shareqrcode.embed_logo`(QR コードの中のロゴ)、`browser.urlbar.quicksuggest.ampTopPickUseNovaIconSize`(Nova 用)、`dom.forms.datetime.timepicker`(ページ内のフォーム部品)。既存の UI を置き換えるものではない。

## 実機での確認結果

2026-12-05〜06、Windows 11 実機の Firefox 153.0.4 en-US(インストーラーの SHA256 を `SHA256SUMS` と照合し、`SHA256SUMS.asc` の署名を Mozilla のリリース鍵で確認、Authenticode 署名も有効。`firefox.exe` の版も 153.0.4)と 152.0.6 en-US で確認した。ja 版も同じ方法で入れたが、文字の収まりに関わる変更がなかったので撮影には使っていない。

### 固定の画面の比較(5.5.1、15 ケース)

| 比べたもの | 結果 |
| --- | --- |
| A → B(152 と 153、どちらも 152 のタグ `firefox-152-2026-12-05`) | すべてのケースでアドレスバー(URL の位置、サイト情報の後ろの間隔)、タブの右クリックメニュー(項目が 1 つ増えた)。`default`・`dark`・`alpenglow` のアドオン画面、`dark` の設定画面とサイドバーの検索欄 |
| B → C(153 で 152 のタグと修正後のコミット) | アドレスバーの間隔(パッチ 6)とアドオン画面(パッチ 1〜3)だけが変わった。パッチ 7 のあとに撮り直した C2(`48907d5`)では、さらに `dark` の `sidebar` の画面に写る検索バーだけが暗くなった |
| A → C2(152 のタグの 152 と、修正後の 153) | 下の Firefox 側の変化を除いて 152 と同じ |
| 152 で 152 のタグと修正後のコミット(`default`・`dark`・`alpenglow`・`menus`・`urlbar`・`my-local-setup`) | `dark` の検索バー(パッチ 7)のほかは同じ。修正は 152 の見た目をほかに変えない(撮っていないケースがあるので、比較ツールは終了コード 1 を返した) |

Firefox 側の変化(152 と 153 を CustomCSSforFx なしで撮った `scratch-bare` でも同じものを確かめた):

- タブの右クリックメニューに「新しいコンテナータブで開く」が増えた(上の台帳)。
- アドオン画面が作り直された(上のパッチ 1〜3)。
- `dark` の設定画面とサイドバーの検索欄が少し明るくなった。
- アドレスバーの URL の文字が 1px ずれ、`.urlbar-input` の高さが 28 → 18px、検索モードの切り替えボタンの幅が 48 → 46px になった。`#sidebar-main` はなくなった(パッチ 4)。

C の画像を見直して、パッチ 7 の検索バーの崩れが `dark` の `sidebar` の画面に A・B・C のどれにも写っていたことに気づいた。A と B で同じだったので、比べた結果には出なかった(手順書 5.5.1 に足した)。

### 計算済みスタイルの比較(5.5.3)

- 15 ケースすべてで、A → B、B → C、C → C2 を `styleprobe.py compare --sizes` で比べた。比較できた識別子 672、要素ペア 286。
- A → B の差は上の Firefox 側の変化と同じ。B → C は差なし(パッチ 1〜3 は about:addons、パッチ 6 は styleprobe が測らないアドレスバーの中の余白)。片側だけの識別子が 7 つあり、どれも 153 で消えた・増えた要素。C → C2 も差なし(styleprobe は検索バーを開かない)。
- パッチ 6 の間隔は `scene.py run` で測った。サイト情報と URL の間は、152 で 4px、153 の修正前で 0px、修正後で 0.45em。

### 操作や設定を切り替えた状態の確認

1. **アドオン画面**:既定、`addons_manager_alternative_appearance_aero`、コンパクトな一覧、パッチ 3 のボタン、コンパクトなアドオン一覧(`addonlists_compact`)を、152(152 のタグ)と 153(修正後)で撮った。カテゴリーの色、アイコン、選択中・ホバーの色、下のリンクの色、テーマのボタンが 152 と同じ。コンパクトな一覧は、ボタンが x=5 にそろい、一覧のはみ出し(幅 45 / 表示 44)はスクロールバーを出さない。カテゴリーを常に表示・最後に置く・隠すオプションも新しい一覧に効く。
2. **設定画面のコンテナーの項目**:153 で作り直された(`setting-control`、`moz-box-group`)。`preferences_alternative_appearance.css` の `#backContainersButton` の規則は当たらなくなったが、新しい画面は崩れていない。
3. **`sidebar_show_on_hover`**(新サイドバー、`sidebar.revamp` を有効に):`InspectorUtils` で、`#sidebar-container` に `display: none` が当たることを確かめた。修正前は箱の線が残った。
4. **組み込みのダークテーマ**(`scene.py theme --theme firefox-compact-dark@mozilla.org`):
   - ページ内検索バー(`scene.py findbar`):152 と 153 のどちらも、修正前は白地に白い文字、修正後は CustomCSSforFx なしと同じ暗い配色。明るいテーマの検索バーは修正前と同じ。
   - メニューバーとフォーカスしたアドレスバー(既定の構成):CustomCSSforFx なしと同じ暗い配色。報告にある「メニューバーが白くなる」は既定の構成では起きない。
   - `menubar_color` を有効にした状態:修正前は 152 と 153 のどちらでも白地に黒い文字。修正後は暗い背景に白い文字、ウィンドウのボタンも白。明るいテーマでは修正前と画素単位で同じ。
5. **`ac_popup_megabar_title_and_url_two_lines`**(静的チェックの `--urlbarView-second-line-indent`):`userChrome.css` のとおり、既定で有効な `ac_popup_megabar_title_and_url_50percent_width` を無効にして(1 つだけ使うオプション)、152 と 153 で撮った。どの行も高さ 46px で、2 行目の URL と「Switch to Tab」などが行に収まり、画面も同じ。最初は 50percent_width を有効にしたまま撮り、2 行目が切れて見えた。これは 50percent_width が URL と操作の文字を `position: absolute` にするためで、2 つを同時に使ったときだけ起きる(`urlbar` ケースも 50percent_width を無効にしている)。
6. **ほかの色のオプションと組み込みのダークテーマ**:`top_toolbar_colors_tabs_on_top`、`_tabs_not_on_top`、`_tabs_not_on_top_v2`、`tab_toolbar_colors_force_menubar_color` を 1 つずつ有効にし、メニューバーを出して 152 と 153 で撮った。`top_toolbar_colors_*` は濃い青に白い文字で読める。`tab_toolbar_colors_force_menubar_color` はタブ列が白くなった(パッチ 9)。修正後は暗いタブ列になり、明るいテーマでは修正前と画素単位で同じ(`menubar_color` と併用して確認)。

7. **`:root:not([lwtheme])` で明るい色を当てるモジュールの洗い出し**(パッチ 7〜9 と同じ型):`current/` 全体で、ダークの配色を除く条件のないモジュール 8 つを、152 と 153 の組み込みのダークテーマで撮った。
   - 崩れていた:`default_tabs_photon`、`default_tabs_photon_alt`(パッチ 10)。修正後は、ピン留めのタブと通常のタブのどちらを選んでも、文字とアイコンが読める。明るいテーマと Alpenglow では、修正の前後で画素単位で同じ。
   - 崩れていない:`urlbar_background_old_colors`(既定で有効。`Field` がダークテーマでは `rgb(43, 42, 51)`、文字は明るい色)、`icons_white_icons`(暗い背景に白いアイコン)、`bookmarks_toolbar_above_navigation_toolbar`(境界線だけ)、`tabs_below_navigation_toolbar_higher_navbar_position`(背景を透明にするだけ)。
   - `selection_color_for_dark_bg` / `_for_bright_bg`:アドレスバーで文字を選んで撮った。`_for_dark_bg` は組み込みのダークテーマと Alpenglow で読めなかった(パッチ 11)。修正後はどちらでも読める。明るいテーマ、`_for_bright_bg`、オプションなしは、3 つのテーマのどれでも修正の前後で画素単位で同じ。
8. **暗い軽量テーマ**:色だけの静的テーマ(`frame` `#15141a`、`toolbar` `#2b2a33`、`toolbar_field` `#1c1b22`、`color_scheme: dark`)を作り、撮影用プロファイルに一時的なアドオンとして入れて、`[lwtheme]` が付くことを確かめてから撮った。152 と 153 で、`selection_color_for_dark_bg`(修正前は読めない、修正後は白地に青い文字)、`_for_bright_bg`、`default_tabs_photon` / `_alt`、既定の構成のページ内検索バー、`menubar_color`、`tab_toolbar_colors_force_menubar_color` を撮り、どれも読めることを確かめた。修正前後で変わったのは `selection_color_for_dark_bg` だけ。
9. **AMO の暗いテーマ**:利用者の多い暗い静的テーマ「Dark space」(`nicothin_space-1.1.2.xpi`、SHA-256 は AMO の値と一致。背景画像あり)を撮影用プロファイルに一時的なアドオンとして入れ、8 と同じモジュールを 152 と 153 で撮った。結果は 8 と同じ(修正前後で変わったのは `selection_color_for_dark_bg` だけで、修正後はどれも読める)。

### 機械チェック

- `node tools/syntaxcheck.js . firefox-152-2026-12-05 9cc0ee4`:変えた 15 ファイルで、ルール数が減ったものなし(`general_toolbar_colors.css`、`menubar_color.css`、`tab_toolbar_colors_force_menubar_color.css` は `@media` で分けた分だけ増えた。about:addons のファイルは Chromium が `@-moz-document` を読まないので 0 → 0)。
- パッチ 10・11:`node tools/syntaxcheck.js . firefox-153-2026-12-06 c6d89cd` で、変えた 3 ファイルのルール数は減っていない。`check-step.sh` を修正後の CSS で回し直した結果は、`on-work/` と同じだった(パッチ 10・11 は既存の変数とシステム色だけを使う)。
- `check-step.sh` を修正後の CSS と台帳で回し直した(`on-work/`)。残るのは、古い識別子(やり直しで消した)と、パッチで使い始めた 153 の変数(下の表)。

### 外部の報告との照合(7 章)

- **`Aris-t2/CustomCSSforFx#722`**(153 のころの書き込み、2026-08〜10):
  - 09-29、`sidebar_show_on_hover` で線が残る:パッチ 4 と同じ。返信の修正は `#sidebar-main` に当てるもので、この fork では新しい箱の `#sidebar-container` を隠した。
  - サイドバーの不要なスクロールバー:報告者のテーマによるもので、報告者が自分で解決した。
  - 検索バーで見つからないときの赤い色が出ない:Firefox 153 の不具合で、154 で直った(報告者の書き込みのとおり)。CustomCSSforFx の問題ではない。
  - 軽量テーマがカスタマイズ画面に漏れる:報告者のテーマのもの。
  - 10-13、153.5 ESR で暗いテーマ:検索バーが白くボタンが見えない(パッチ 7)、メニューバーが白地に黒い文字(既定の構成では再現せず、`menubar_color` を有効にすると再現。パッチ 8)、アドレスバーがフォーカスで黒くなる(報告者の独自の指定で白にしていたもので、既定の構成では CustomCSSforFx なしと同じ。報告者も自分で直したと書いている)。
  - 12-01、161 でアドオン画面が崩れる:後のバージョンの話。161 の段で確かめる。
- この fork の Discussions に 153 の報告はなかった。`Aris-t2/CustomCSSforFx` の Issues(#768〜#797)にも 153 の報告はなかった。
- **`r/FirefoxCSS`**:サブレディット内を「CustomCSSforFx」で検索し、関連度順の結果から 2026 年 7 月以降の投稿を拾った。152〜153 のころのものは次の 2 件で、本文とコメントをすべて読んだ。
  - 「Help with CustomCSSforFx?」(コメント 7):相談してよいかの確認と、テーマの続け方の話が中心。具体的な崩れは、ページ内検索バーが上ではなく下に出るようになった、の 1 件だけ(版と構成は書かれておらず、報告者は別の場所で解決済み)。`findbar_on_top` を有効にして 152 と 153 で確かめた。検索バーはどちらも内容領域の上端に出る(`order: -1`、検索バーの上端 97px、ページの上端 138px)。無効のときは下端に出る。CustomCSSforFx の崩れは再現しなかった。
  - 「Whose Brave Enough To Take Over the Aris-t2 customcssforfx」(コメント 7):元のプロジェクトの引き継ぎの話。崩れの報告は「157 で崩れ始めた」という一般的な書き込みだけで、具体的な箇所はない。157 の段で照合する。
  - 後の版の投稿(155.0.1、159、160)は、その版の段で読む。

## 機械チェックの仕分け

| 項目 | 出どころ | 扱い | メモ |
| --- | --- | --- | --- |
| `#backContainersButton` | checks:gone | 影響なし | 設定画面のコンテナーの項目が作り直され、戻るボタンがなくなった。規則は余白を足すだけで、新しい画面は崩れていない(実機で確認)。やり直しで消した |
| `--grey-30` | checks:gone | パッチ | パッチ 5。152 の値 `#d7d7db` を予備の値に |
| `--urlbar-container-padding` | checks:gone | パッチ | パッチ 5。`--urlbar-input-container-padding` を先に読む |
| `#help-button` | checks:kind | パッチ | パッチ 2(隠す)とパッチ 1(アイコンの色は `img.page-nav-icon[src$="help.svg"]` で)。ツールの修正で出るようになった(「手順への反映」) |
| `#sidebar-main` | checks:kind | パッチ | パッチ 4。`<sidebar-main>` の外側の箱が `#sidebar-container` になった |
| `--grey-30` | checks:vardef | パッチ | パッチ 5 |
| `--urlbar-container-padding` | checks:vardef | パッチ | パッチ 5 |
| `hidden` | checks:attr | 影響なし | 増えた `toggleAttribute("hidden")` は検索モードの切り替えメニューの区切り線(`SearchModeSwitcher.mjs`)。CCSS の `[hidden="true"]` の規則は対象にしていない |
| `#categories` | checks:layout | パッチ | about:addons の旧一覧の `display: flex` が消えた(一覧の作り直し)。パッチ 1 |
| `.category` | checks:layout | パッチ | 同上。パッチ 1 |
| `.dialogBox` | checks:layout | 影響なし | `overflow: hidden` は 153 で消えた `unexpectedScriptLoad.css` のもの。設定画面の `.dialogBox` の指定は 152 と同じ |
| `.icon` | checks:layout | 影響なし | `box-sizing` が増えたのは `moz-box-common.css`(Shadow DOM の中)。CCSS の `.icon` は新しいタブページと通知バーの `fill` だけ |
| `.search-wrapper` | checks:layout | 影響なし | `position: sticky` は `.nova-enabled` のときだけ。Nova は正式版で無効 |
| `.searchmode-switcher` | checks:layout | 影響なし | CCSS は `urlbar_searchmode_switcher_hidden.css` でこの要素を隠すだけ |
| `--chrome-content-separator-color` | vardiff:borrowed | 影響なし | 新しい文脈(AI ウィンドウ、Nova など)の値だけが増えた |
| `--focus-outline-color` | vardiff:borrowed | 影響なし | Nova などの色の値が少し変わった。`urlbar` ケースのアドレスバーの枠は A → B で CCSS なしと同じ差だけ |
| `--grey-30` | vardiff:borrowed | パッチ | パッチ 5 |
| `--link-color` | vardiff:borrowed | 影響なし | `browser-colors.css` の定義が消え、同じ色(`--color-blue-60` = `rgb(0, 97, 224)`、`--color-cyan-30` = `rgb(0, 221, 255)`)が `tokens-platform.css` に移った。残りは Nova などの値の変化 |
| `--text-color` | vardiff:borrowed | 影響なし | Firefox のダークの文字色が `--color-gray-05`(`#F7F6FB`)から `--color-gray-0`(`#FCFBFF`)に少し明るくなった。A → B の `dark` の差と同じで、CCSS なしでも同じ |
| `--toolbar-background-color` | vardiff:borrowed | 影響なし | Firefox のダークの色が `--color-gray-05`(`#F7F6FB`)から `--color-gray-0`(`#FCFBFF`)に少し明るくなった。A → B の `dark` の差と同じで、CCSS なしでも同じ。ツールバーの背景の明るいほうの値(`#F7F6FB` → `#FCFBFF`) |
| `--toolbar-text-color` | vardiff:borrowed | 影響なし | Firefox のダークの文字色が `--color-gray-05`(`#F7F6FB`)から `--color-gray-0`(`#FCFBFF`)に少し明るくなった。A → B の `dark` の差と同じで、CCSS なしでも同じ |
| `--toolbarbutton-background-color-active` | vardiff:borrowed | 影響なし | 定義は 152 と同じ(`browser-shared.css`、`toolbarbuttons.css`、`tokens-shared.css`)。たどった先の `--background-color-box` などの色の値が変わっただけ |
| `--toolbarbutton-background-color-hover` | vardiff:borrowed | 影響なし | 同上 |
| `--urlbar-container-padding` | vardiff:borrowed | パッチ | パッチ 5 |
| `--urlbarView-second-line-indent` | vardiff:borrowed | 影響なし | アドレスバーの高さの式が変わった(`env(hairline)` で丸める)。`ac_popup_megabar_title_and_url_two_lines` を有効にして、152 と 153 で字下げが同じ 38px、画面も同じ(実機で確認) |
| `--button-background-color-ghost-hover` | vardiff:borrowed | 影響なし | 新しい文脈(AI ウィンドウ、Nova など)の値だけが増えた。`tab_audio_icon` の対象は変わらない |
| `--identity-icon-color` | vardiff:borrowed | 影響なし | 153 で増えたコンテナーの色「violet」(`.identity-color-violet`、`#764edd`)。既存の色の値は変わらない(Nova 用の値が足されたが Nova は無効) |
| `--identity-tab-color` | vardiff:borrowed | 影響なし | 同上 |
| `--background-color-canvas` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている。値の変化は Firefox のダークの色が `--color-gray-05`(`#F7F6FB`)から `--color-gray-0`(`#FCFBFF`)に少し明るくなった。設定・アドオン画面は撮影で確認 |
| `--button-border-color-ghost` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている。増えたのはパッチ 3 の `--button-border` をたどった値 |
| `--button-icon-fill` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている。Firefox のダークの文字色が `--color-gray-05`(`#F7F6FB`)から `--color-gray-0`(`#FCFBFF`)に少し明るくなった |
| `--content-search-handoff-ui-background-color` | vardiff:overridden | 影響なし | 152 の古い定義(プライベートブラウジングの旧ページ)が消えた。CCSS の指定は新しいタブページ(`about:newtab`)のもの |
| `--content-search-handoff-ui-caret-color` | vardiff:overridden | 影響なし | 同上 |
| `--content-search-handoff-ui-color` | vardiff:overridden | 影響なし | 同上 |
| `--content-search-handoff-ui-fill` | vardiff:overridden | 影響なし | 同上 |
| `--icon-color` | vardiff:overridden | 影響なし | Firefox のダークの文字色が `--color-gray-05`(`#F7F6FB`)から `--color-gray-0`(`#FCFBFF`)に少し明るくなった。A → B の `dark` の差と同じで、CCSS なしでも同じ |
| `--newtab-text-primary-color` | vardiff:overridden | 影響なし | Firefox のダークの文字色が `--color-gray-05`(`#F7F6FB`)から `--color-gray-0`(`#FCFBFF`)に少し明るくなった。A → B の `dark` の差と同じで、CCSS なしでも同じ。CCSS は新しいタブページの暗い配色で自分の値を入れている |
| `--newtab-text-secondary-text` | vardiff:overridden | 影響なし | 同上 |
| `--page-nav-button-background-color` | vardiff:overridden | パッチ | about:addons の一覧も `moz-page-nav-button` になり、パッチ 1 でこの変数を指定した。設定画面の指定は 152 と同じ |
| `--page-nav-button-background-color-hover` | vardiff:overridden | パッチ | 同上 |
| `--page-nav-button-indicator-color` | vardiff:overridden | パッチ | 同上 |
| `--page-nav-button-text-color` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている(設定画面)。値の変化は Nova などの文脈 |
| `--page-nav-button-text-color-hover` | vardiff:overridden | パッチ | パッチ 1 で about:addons の一覧にも指定した |
| `--panel-background-color` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている。Firefox のダークの色が `--color-gray-05`(`#F7F6FB`)から `--color-gray-0`(`#FCFBFF`)に少し明るくなった |
| `--panel-menuitem-margin` | vardiff:overridden | 影響なし | `0px` が `0` と書かれるようになっただけ |
| `--panel-text-color` | vardiff:overridden | 影響なし | Firefox のダークの文字色が `--color-gray-05`(`#F7F6FB`)から `--color-gray-0`(`#FCFBFF`)に少し明るくなった。A → B の `dark` の差と同じで、CCSS なしでも同じ |
| `--tab-background-color-selected` | vardiff:overridden | 影響なし | `rgb(255, 255, 255)` が `var(--color-white)` になっただけ(同じ白) |
| `--toolbar-field-background-color` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている(`urlbar_background_old_colors.css`) |
| `--toolbar-field-background-color-focus` | vardiff:overridden | 影響なし | 同上 |
| `--toolbar-field-border-color` | vardiff:overridden | 影響なし | 同上(150 で直した値)。アドレスバーの枠は A → B で CCSS なしと同じ差だけ |
| `--toolbar-field-border-color-focus` | vardiff:overridden | 影響なし | 同上 |
| `--toolbar-field-text-color` | vardiff:overridden | 影響なし | CCSS が自分の値(`FieldText`)を入れている。Firefox のダークの文字色が `--color-gray-05`(`#F7F6FB`)から `--color-gray-0`(`#FCFBFF`)に少し明るくなった |
| `--toolbar-field-text-color-focus` | vardiff:overridden | 影響なし | 同上 |
| `--button-border-radius` | vardiff:overridden | 影響なし | 新しい文脈(AI ウィンドウ、Nova など)の値だけが増えた。パッチ 3 の `0px` はテーマのボタンだけ |
| `--button-size-icon` | vardiff:overridden | 影響なし | 新しい文脈(AI ウィンドウ、Nova など)の値だけが増えた。パッチ 1 のコンパクトな一覧はこの変数の値で幅をそろえ、実機で x=5 にそろうことを確かめた |
| `#sidebar-header` | jshidden | 影響なし | 148 で対応済みの新サイドバーの分岐。`sidebar` の画面は同じ |
| `browser.design-tokens.nova` | ledger:unresolved | 誤検出 | 152 と同じ。残る参照はコメントだけ |
| `#sidebar-header` | pref:sidebar.revamp:jshidden | 影響なし | 148 で対応済みの新サイドバーの分岐。`sidebar` の画面は同じ |
| `--button-border-color-ghost` | pref:sidebar.revamp:on-vardiff | 影響なし | vardiff の同じ行と同じ(`sidebar.revamp` を切り替えても変わらない理由は同じ) |
| `--chrome-content-separator-color` | pref:sidebar.revamp:off-to-on-vardiff | 影響なし | vardiff の同じ行と同じ(`sidebar.revamp` を切り替えても変わらない理由は同じ) |
| `--button-border-color-ghost` | pref:sidebar.revamp:off-to-on-vardiff | 影響なし | vardiff の同じ行と同じ(`sidebar.revamp` を切り替えても変わらない理由は同じ) |
| `--button-text-color` | vardiff:borrowed | パッチ | 修正後(`on-work/`)に出る。パッチ 3 で使い始めた `moz-button` の文字色。値の変化は ダークの文字色(下の `--text-color` と同じ)。テーマのボタンは 152 と同じ見た目(実機で確認) |
| `--urlbar-input-container-padding` | vardiff:borrowed | パッチ | 修正後(`on-work/`)に出る。パッチ 5 で使い始めた新しい名前。152 にはないので、値がすべて「新しい値」になる |
| `--urlbar-input-gap` | vardiff:borrowed | パッチ | 修正後(`on-work/`)に出る。パッチ 6 で使い始めた 153 の変数(152 にはない) |
| `--button-border` | vardiff:overridden | パッチ | 修正後(`on-work/`)に出る。パッチ 3 で `none` を入れた(テーマのボタンの枠を消す) |
| `--button-border` | pref:sidebar.revamp:on-vardiff | パッチ | 修正後(`on-work/`)に出る。パッチ 3 で `none` を入れた(テーマのボタンの枠を消す) |
| `--button-border` | pref:sidebar.revamp:off-to-on-vardiff | パッチ | 修正後(`on-work/`)に出る。パッチ 3 で `none` を入れた(テーマのボタンの枠を消す) |

## やり直し(2026-12-06〜07)

153.0.4(en-US と ja)で、最初の対応(`firefox-153-2026-12-06` の `f539e99`)のあとに次を直した。リリースは 153 だけを対象にするので、152 以前でだけ使われる要素や変数の規則は残していない。

| # | master のコミット | 内容 |
| --- | --- | --- |
| 1 | `52672fe`、`f3fe215`、`dde38d0`、`249f0a6` | 153 に要素や変数がない規則と、どこからも読まれない変数の定義を消した。改名された変数は新しい名前に書き換えた(`tools/prune_dead.py`) |
| 2 | `b14c028`、`7245d97`、`d943c11`、`916b612`、`e12ca28`、`07e2ecb`、`320d466` | 当たらなくなっていた規則を、153 の要素(`.search-setting-button`、`menu::after`、`.titlebar-spacer` など)に向け直した。後の規則が打ち消している指定は消した |
| 3 | `58f67d7` | Firefox が知らないメディア特性:`-moz-toolbar-prefers-color-scheme` を `prefers-color-scheme` に、`-moz-windows-classic` / `-moz-windows-theme` の `@media` は規則ごと消した(20 ファイル、34 ブロック。`tools/media_feature_rewrite.py`)。未知の特性は真にも偽にもならず、`not` を付けても当たらないので、パッチ 7〜11 の `@media not (…)` のブロックも含め、これらのブロックは 153 で一度も当たっていなかった |
| 4 | `b30e412` | 値のない属性:`tabs-hidden`、`has-url`、`using-closing-tabs-spacer`、`clicktoscroll` を `[attr]` に(10 ファイル) |
| 5 | `9224936`、`6ca1d74` | Firefox が読めないセレクター:`:-moz-lwtheme-brighttext` と `:-moz-lwtheme` を、`:root` に付く `[lwtheme-brighttext]` / `[lwtheme]` に、`[lwt-toolbar-field-brighttext]` を `[lwt-toolbar-field="dark"]` に(145 か所。`tools/lwtheme_selector_rewrite.py`)。読めない疑似クラスを一つでも含む規則は規則ごと捨てられるので、これらの規則はすべて効いていなかった。`icons_colorized` の空の `:not()` と、`buttons_on_navbar_aero_appearance` の閉じていないコメントも直した |
| 6 | `f3c57ee` | 5 で効くようになった `classic_squared_tabs(_australized)` の軽量テーマ用のタブの色は、同じファイルの `@media (prefers-color-scheme: …)` のブロックと同じ指定で、明るいテーマ側の書き方の誤りで選択中のタブにも他のタブの色が当たった(選択中のタブが区別できない)。`@media` 側で効いているので、こちらを消した |
| 7 | `420d004` | `general_toolbar_colors` の背景画像のあるテーマ用のページ内検索バーの規則が `:root:not([lwtheme])[style*='--lwt-header-image']` で、どのテーマでも当たらなかった。`[lwtheme]` にした |
| 8 | `b5f0a43` | about:addons:ボタンを並べるオプション(とコンパクト表示)を、名前の行に anchor で置くように書き直した。ボタンをアイコンにするオプションは `panel-item.css` の隣の light DOM から大きさを決める。消えた要素(有効・無効の切り替え、有効化の確認、展開ボタン、旧カテゴリー一覧、サイドバーの下端、colorway の告知)の規則を消した。メニューのチェックは Firefox が描くので、重ねていた画像を消した |
| 9 | `7755f60` | 設定画面:`moz-page-nav`、`setting-group`、`moz-*` の部品で作り直されたので、旧カテゴリー一覧、groupbox、検索欄、XUL の部品、サブダイアログの枠の規則を消した。効くようにするとダイアログの OK/キャンセルが切れたため、サブダイアログの規則は戻さずに消した。権限のダイアログの行を詰める規則だけ残した |
| 10 | `ff9bd81` | `ac_popup_megabar_url_only`:タブの切り替えの候補で、Firefox が隠す URL を出し、ボタンを行の右端に置いた |
| 11 | `2bf1f2f` | `userChrome.css`:`sidebar_header_*` は旧サイドバー(`sidebar.revamp` が false)の見出しに当てるもので、新サイドバーでは何も起きないと説明に書いた。153.0.4 の正式版は、まっさらなプロフィールで起動して 5 秒以内に Nimbus のロールアウト(`upgraded-sidebar-rollout-without-messaging-145-156`)で `sidebar.revamp` が true になり、`#sidebar-header` は `hidden` |
| 12 | `4d2606b` | `sidebar_header_lwtheme`:旧サイドバーで暗い軽量テーマを使うと、見出しの文字と閉じるボタンが黒く、読めなかった(タグでも同じ)。元のプロジェクトが `#main-window:-moz-lwtheme-brighttext` を `:root[lwtheme]` に書き換えたときに詳細度が下がり、同じファイルの `@media (-moz-content-prefers-color-scheme: light)` の `#main-window #sidebar-box` に負けていた。`#main-window[lwtheme]…` に戻し、明るいテーマ用の規則も `:not([lwtheme-brighttext])` に戻した |
| 13 | `20dd817` | `classic_squared_tabs(_australized)`、`default_tabs_with_colors`:ハイコントラスト(`@media (forced-colors) or (prefers-contrast)`)では、選択していないタブと新しいタブのボタンを `ButtonFace` の背景に `ButtonText` の文字(影なし)、選択中のタブをツールバーの色の組(`--toolbar-text-color` / `--toolbar-background-color`)に `SelectedItem` の枠にした。`hcblack.theme` では、選択していないタブが黄色の枠の上の半透明のグラデーションに白い文字(影を除いたコントラスト比 3.5)、`_australized` は枠の上に直接白い文字だった。通常の配色は変えていない |
| 14 | `91fa982` | `toolbar_mode_icons_and_text`:ハイコントラストでは Firefox がボタンのアイコンと文字に枠(`--toolbarbutton-outline`)を描く。このモードでは文字の箱がボタンの高さ(47px)まで伸びるので、文字の上端だけに文字がある縦長の枠になった(タグでも同じ)。文字の枠だけを消した |

### やり直しの確認

- **読めないセレクターとメディア特性**:`tools/visual/selector_check.js` を 153 で実行した。`f539e99` では 127 件(セレクター 86、メディア特性 41)、`420d004` と `91fa982`(en-US と ja)では 0 件。
- **軽量テーマ**:色だけの暗いテーマ(`toolbar` `#2b2a33`)、明るいテーマ(`toolbar` `#f9f9fb`)、背景画像のあるテーマを撮影用プロファイルに一時的なアドオンとして入れ、`[lwtheme-brighttext]` と `lwt-toolbar-field` が付くことを確かめてから撮った。
  - 3 つの組(既定の構成、色付きアイコン・アドレスバー・メニューバー・暗いテーマを濃くするオプション、australized のタブ・古い枠の色・地球アイコン・サイドバーの見出し)を、5 の前(`43a5c4a`)と後で、en-US と ja の両方で撮り、計算済みの値を比べた。en-US と ja は同じ値。
  - 明るいテーマ:6 を直したあとは、既定の構成と 3 つ目の組で画素単位で同じ。2 つ目の組は、アドレスバーのサイト情報の盾のアイコンが紺から黒になった。`urlbar_background_color` のアドレスバーの文字色の規則(`#trust-icon-container` を含む)が 5 で効くようになり、`identitybox_colors` の色より後に読まれるため。どちらも作者が書いた指定どおりで、読める。
  - 暗いテーマ:ツールバーのボタン、メニューのアイコン、右クリックメニューの戻る・進むなどのアイコン、地球アイコンが明るい色になった(暗い背景で読める)。暗いテーマを濃くするオプションでツールバーとタブが黒くなり、選択中のタブが区別できる。サイト情報の盾は青い箱になった。どれも `[lwtheme-brighttext]` 用に書かれていた指定で、`-moz-content-prefers-color-scheme` で書き直された側は、このテーマでは偽(ページの配色は明るい)なので当たっていなかった。
  - ページ内検索バーを上に出すオプション:明るいテーマで見つからないときの赤、見つかった件数の緑が出るようになった。暗いテーマでは白。
  - 背景画像のあるテーマ:7 のあと、ページ内検索バーにテーマの画像が出る。ボタンの文字は明るい色に影。
- **ツールバーのボタンを aero 風にするオプション**:5 で効くようになった規則で、サイドバーのボタンなどバッジの箱のあるボタンのホバーが、二重の枠から一つの枠になった。
- **`color_variables_transparent`**:属性を `:root` に移したあと、テーマなしと暗いテーマで、修正前と同じ計算済みの値(画面は文字の描画の揺れだけ)。
- **3 で効くようになったブロック**:`default_tabs_photon(_alt)` の暗い配色のブロック(組み込みのダークテーマで、選択中のタブにツールバーの色)と、about:logins の明るい配色のブロックを撮って確かめた。
- **ページ内の強制カラー**(`ui.useAccessibilityTheme=1`、`browser.display.document_color_use=2`):about:addons、設定画面、about:logins を撮り、読めることを確かめた。
- **ブラウザーの枠の強制カラー**(Windows のコントラスト テーマ `hcblack.theme`):既定、暗いテーマ、`tabs-photon`、`tabs-compact`、メニュー、ボタン、アドレスバー、サイドバー、`my-local-setup` を、タグと `4d2606b` で、153 の en-US と ja で撮った。修正で読めなくなった所はない。
  - `default_tabs_photon`:タグでは選択中のタブが黄色の背景に薄い黄色の文字で読めなかった。修正後は暗い背景に白い文字(3 で効くようになった規則)。
  - `color_variables_transparent`(`my-local-setup`):ナビゲーションツールバーとブックマークツールバーが透明になり、メニューバーの紺が見える。白い文字で読める。ツールボックスは 1px 低くなり、通常の配色の高さと同じになった。
  - ほかの差は、通常の配色と同じもの(タブ一覧のボタン、サブメニューの矢印、about:addons の検索欄)。
  - `classic_squared_tabs` の選択していないタブは、タグでも `4d2606b` でも、黄色の枠に重なった半透明のグラデーションの上に、黒い影の付いた白い文字(影を除いたコントラスト比 3.8)だった。13 で直した。
- **13 の確認**:Firefox の設定による再現(撮影用プロフィールの `ui.useAccessibilityTheme=1` と `ui.systemUsesDarkTheme=1` / `0`、Windows のテーマは変えない)で規則が当たることを確かめたあと、Windows のコントラスト テーマ `hcblack.theme` と `hcwhite.theme` で、既定、暗いテーマ、`my-local-setup`、`classic_squared_tabs`、`_australized` を、タグと修正後で、153 の en-US と ja で撮り、タブの文字と背景のコントラスト比を測った。テーマは毎回、記録した写しから元に戻し、SHA256、`Flags`、明暗、壁紙、システム色が元どおりなことを確かめた。
  - 途中の版は 2 回崩れた。最初の版は選択中のタブに 152 で消えた `--toolbar-color` を使い、`hcblack.theme` で暗い灰色に黒い文字になった(Firefox の設定による再現ではシステム色が通常の色のままで、白い背景に黒い文字になって見えなかった)。`--tab-background-color-selected` はこのテーマでは空なので使えない。次の版は選択していないタブの文字を枠の文字色に継がせたが、タブがナビゲーションツールバーの下にある `my-local-setup` では、`hcwhite.theme` で `default_tabs_with_colors` の灰色のグラデーションに白い文字(2.3)になった。システムのボタンの色の組にして、`default_tabs_with_colors` にも同じ規則を足した。
  - `hcblack.theme`(`20dd817`):選択していないタブは黒に白い文字(16.3)、選択中のタブは暗い灰色に白い文字(10.2)。タグは、選択していないタブが 3.5(既定)、5.7(`my-local-setup`)。
  - `hcwhite.theme`(`20dd817`):選択していないタブは明るい背景に黒に近い文字(15.7)、選択中のタブは明るい背景に濃い灰色の文字(10.5)。タグは 11.8(既定)、10.3(`my-local-setup`)。
  - 通常の配色(テーマなし):既定と `my-local-setup` を `4d2606b` と `20dd817` で撮り、画素単位で同じ。
  - `my-local-setup` のブックマークツールバーの白い文字(`color_variables_transparent`)は、`hcwhite.theme` で 4.0、通常の配色で 4.2 と同じ程度で、コントラスト テーマで悪くなったものではない。
- **`hcwhite.theme` でのほかの構成**(`20dd817`、en-US と ja):`tabs-photon`、`tabs-compact`、メニュー、ボタン、アドレスバー、サイドバーを撮った。読めない所はなかった。ボタンの構成(`toolbar_mode_icons_and_text`)で、ボタンの文字が縦長の枠に入っていたので 14 で直した。Firefox の設定による再現(`ui.useAccessibilityTheme=1`)で同じ枠が出ることと、14 で消え、通常の配色が画素単位で変わらないことを確かめた。文字だけのモード(`toolbar_mode_text`)は枠が出ない。
- **設定画面**:16 のペインとダイアログを 9 の前後で撮り、画素単位で同じ。
- **新サイドバーの状態**:15 ケースの撮影と styleprobe は、撮影用プロフィールでも Nimbus が有効なので、ロールアウトの状態(新サイドバー)で撮れている。タグ(`firefox-153-2026-12-06`)と `420d004` を en-US と ja で比べ、サイドバーの部分に差はなかった。ほかの差は下の 15 ケースの比較と同じもの。
- **旧サイドバー**(`sidebar.revamp=false`、Nimbus 無効):`sidebar_header_icons`、`_icons_colorized`、`sidebar_header_lwtheme` を有効にし、テーマなし・暗い・明るい軽量テーマで、タグと修正後を en-US と ja で比べた。12 の崩れを直し、暗いテーマでは見出しが白い文字、アイコンが明るい青になった。テーマなしと明るいテーマはタグと同じ値。
- **サイト情報の盾のアイコン**(色付きアイコンとアドレスバーの色を併用、明るい軽量テーマ):5 のあと紺から黒になった。元のプロジェクトで両方が効いていたころも、アドレスバーの色の規則がアイコンの箱 `#identity-icon-box` に黒を当て、サイト情報の色は外側の `#identity-box` に当てていたので、アイコンは黒だった。148 で同じ扱いの `#trust-icon-container` を足したので、今の黒は当時と同じ組み合わせ。変えていない。
- **15 ケースの撮影と計算済みスタイル**:`f3fe215`(1 のあと)と `420d004`(最後)を、153 の en-US と ja で撮り、en-US で styleprobe を比べた。
  - 変わったのは次だけで、どれも上の修正の意図どおり。about:addons(8)。タブ一覧のボタンの位置(`tabs_toolbar_adjustments` が `.titlebar-spacer` を 0 幅にし、`.titlebar-buttonbox-container` の前を 2px にした。`tabs-compact` と `transparent` では 40px の空きがなくなった)。サブメニューの矢印(`popup_compact_menus`)。タブの区切り線(`multirow`、`my-local-setup`)。`transparent` と `my-local-setup` のメニューバーの文字の影(`color_variables_transparent` の `#main-window:not([lwtheme])` の規則が 5 で効くようになった)。
  - styleprobe の差は、タブの幅が 1px、`.toolbar-items` が 2px(既定の構成)または 38px(`tabs-compact`、`transparent`)広がったことと、`.titlebar-spacer` の幅が 40 → 0px になったことだけ。

### 状態によってだけ出る項目(2026-12-07)

154 の作業で、プロフィールを `profiles.ini` に登録すると ≡ メニューとアカウントのパネルにプロフィールの項目が出ることがわかった。撮影用プロフィールは `-profile` で起動していて、`profiles.ini` に何もないと `SelectableProfileService` が無効になり、この項目が出ていなかった。撮影用プロフィールを登録し、状態によってだけ出る項目を 153 でも確かめた。

| # | master のコミット | 内容 |
| --- | --- | --- |
| 15 | `8a77081` | 改名された変数の古い名前:`--toolbar-start-end-padding`(152 で `--toolbar-padding-inline`)、`--tab-selected-bgcolor`(152 で `--tab-background-color-selected`)、`--in-content-page-background`(143 で廃止)が、新しい名前の指定と並んで残っていた。効いていたのは新しい名前の側で、古い名前の行は何にも効いていない。消した(15 ファイル、`tools/prune_dead.py --decl`。`tools/oldvars.py` で見つけた) |
| 16 | `1c09043` | ≡ メニューの「プロフィール」(`#appMenu-profiles-button`、`#appMenu-empty-profiles-button`)と、アカウントのパネルのプロフィールの項目(`#PanelUI-fxa-menu-profiles-button`、`#PanelUI-fxa-menu-empty-profiles-button`):アイコンがない、または Firefox のアバターの幅(16px)のままで、文字がほかの項目とそろわなかった。項目がないときのボタンに `chrome://browser/skin/fxa/avatar-empty.svg`(153 に `users.svg` はない)、アバターの箱を 20×16px にし、Firefox が iconic な項目の文字の前に入れる 6px を消した |
| 17 | `5d7bbdd` | 状態によってだけ出る ≡ メニューの項目にアイコンがなく、文字がずれていた:「新しいクラシックウィンドウ」(`#appMenu-new-classic-window-button`)、「タブグループ」(`#appMenu-tab-groups-button`)、チャットの履歴(`#appMenu-chats-history-button`)、拡張機能ボタンをツールバーから外したときの「拡張機能」(`#appMenu-unified-extensions-button`)、翻訳(`#appmenu-abouttranslations-button`)。アイコンと色を足した。翻訳のアイコン(`translations.svg`)は 17px 幅で、「ページを翻訳」(`#appMenu-translate-button`)の文字が 1px ずれていたので、箱を 20×16px にした |
| 18 | `8e2c8e7` | Firefox にもうないツールバーのボタン(`#add-ons-button`、`#e10s-button`、`#feed-button`、`#pocket-button`、`#save-to-pocket-button`)の規則を消した(22 ファイル。既定で有効なのは `icons_colorized.css` だけで、`:is()` の中の id を消しただけ)。名前は `CustomizableUI.sys.mjs` の、保存されたツールバーの配置から消す処理にだけ残り、`deadcheck.py --markup` では生きている名前に数えられていた。153 と 154 で `CustomizableUI.getWidget()` が XUL の未知のウィジェットを返し、要素もないことを確かめた(`#developer-button` は DevTools が足すウィジェットで、残す)。使われなくなった `savetopocket` の画像 18 枚は残した(利用者の CSS が参照しているかもしれないため) |

`67bbbbb` は `tools/fork_header.py firefox-153-2026-12-07` でヘッダーを更新したコミット。下の確認の `89e537d` は、18 の前にヘッダーを更新したコミット(`5d7bbdd` + ヘッダー)。18 は `89e537d` と `67bbbbb` で比べた(下の最後の項目)。

- **≡ メニューの項目の並び**:`tools/visual/menu_sweep.py`(新規)で、≡ メニューのすべてのパネル(まだ開いていないパネルも)のすべての項目を出し、文字の始まりを CustomCSSforFx のアイコンのオプションの有無で比べた。`firefox-153-2026-12-06` では en-US で 8 項目(プロフィールの項目 2、16・17 の項目 6)がずれていた。`89e537d` では en-US と ja とも 0 件。
- **アカウントのパネル**:サインインしたプロフィールでツールバーのアカウントのボタンからパネルを開き、プロフィールの項目が 16 のとおりそろうことを確かめた(このパネルのプロフィールの項目は、≡ メニューから開いたときは Firefox が隠す)。
- **15 ケースの撮影**:`firefox-153-2026-12-06` と `89e537d` を 153 の en-US と ja で撮った。差は全ケースの `appmenu` の「プロフィール」の項目だけで、アイコンが付いて文字がほかの項目とそろった(16)。
- **`selector_check.js`**:`89e537d` で en-US と ja とも 0 件。
- **`syntaxcheck.js`**(`firefox-153-2026-12-06` → `89e537d`):ルール数が減ったファイルはない。`appbutton_popup_icons.css` は 120 → 134。
- **`deadcheck.py --markup`**:`89e537d` と `firefox-153-2026-12-06` で同じ 26 行(実行時に組み立てる名前など)で、`appbutton_popup_icons(_colorized)` の行はない。
- **撮影の設定で出ない画面**(`89e537d` と、すべてのオプションを外した状態を en-US で比べた):複数のタブを閉じるときの確認、≡ メニューのボタンに向けた機能の案内(feature callout)、ページの翻訳のパネル、初回起動の画面(about:welcome。撮影の設定ではポリシーで無効なので、その場で有効にした)、情報バー、更新のバナー。どれも崩れはない。CustomCSSforFx では ≡ メニューのボタンがタブ列の左の「Firefox」ボタンになるので、機能の案内はボタンの左下に出る(案内の位置は Firefox がメッセージごとに決め、画面の左端では矢印を隠して横にずらす)。
- **履歴の項目の文字の位置**:≡ メニューの履歴の画面で、サイトのアイコン付きの履歴の項目は、ほかの項目より文字が 4px 右になる。CustomCSSforFx なしでも Firefox はこの 2 種類の項目をそろえておらず(24px 違う)、`firefox-153-2026-12-06` でも同じ。Firefox の配置どおりとして直さない(確認済み)。`menu_sweep.py` は `.bookmark-item` の項目を比べない。
- **18 の確認**:`89e537d` と `67bbbbb` を 153 の en-US と ja の 15 ケースで撮り、画素単位で同じ。`syntaxcheck.js` で減ったルールは、18 ファイルの Pocket のボタンの 2 つずつだけ。

## 未観測の範囲

- macOS と Linux は確かめていない(これまでと同じ)。
- 153.5 ESR は確かめていない(正式版の 153.0.4 で確認した)。
- ブラウザーの枠の強制カラーは、コントラスト テーマ `hcblack.theme` と `hcwhite.theme` で確かめた(13 の確認は両方。ほかの構成は `hcblack.theme` で 9 構成、`hcwhite.theme` で 9 構成)。

## 手順への反映

(生データは `analysis/raw/firefox-153/`。`check-step.log` は 152 → 153 で回した `check-step.sh` の画面出力。`on-work/` は修正後の CSS と台帳で回し直した結果)

- `tools/vardiff.py`:変数をたどった値の集合を、上限(`MAXV`)で打ち切るときの順序が、実行ごとに変わっていた(`python3 -I` では文字列のハッシュの種が毎回変わる)。同じ入力で 2 回回すと、仕分けの表の行が増えたり減ったりした(`--urlbarView-second-line-indent` の 3 行)。集合を並べてからたどるようにし、2 回回して同じ結果になることを確かめた。
- `tools/uidiff.py`、`tools/kindcheck.py`:id を拾う正規表現が `data-l10n-id="help-button"` の後ろを id と見ていた。153 で about:addons の `#help-button` が消えたのに、l10n の id として残る語のせいで「まだある」と判断され、`checks:kind` に出なかった。`-id` の後ろは拾わないようにし、`#help-button` が出ることを確かめた。
- 手順書 5.5.1:比較は変化しか示さないので、修正後の画像を一通り目で見ることを足した(パッチ 7 の崩れは A と B で同じだった)。
- 手順書 5.5.2:「1 つだけ使う」組のオプションを有効にするときは、既定で有効なものを外すことを足した(上の「操作や設定を切り替えた状態の確認」の 5)。
- 手順書 6 章:組み込みのダークテーマは `[lwtheme]` を付けないので、`:root:not([lwtheme])` で明るい色を当てるモジュールはダークテーマでも当たることを足した。
- `tools/media_feature_rewrite.py`(新規):Firefox が知らないメディア特性を書き換える・消す(やり直しの 3)。
- `tools/lwtheme_selector_rewrite.py`(新規):`:-moz-lwtheme` などを `:root` の属性に書き換える。属性が `:root` 以外の要素に付いた行を `not on root` として出す(`color_variables_transparent` の `#nav-bar:not([lwtheme])` が、どのテーマでも当たる形になっていたため)。
- `tools/visual/selector_check.js`(新規):Firefox が読めないセレクターと、未知のメディア特性を一覧にする。未知のメディア特性は `@media` の構文を壊さず、`matchMedia().media` には出ないので、特性ごとに `(f: v)` と `not (f: v)` のどちらも偽になるものを拾う。
- 手順書 5.4:効いていない規則は書き換えて効くようにし、対象がないものと効かせると崩れるものは消すこと、効くようにした規則が同じファイルの `@media` 版と食い違わないか確かめることを足した。5.5:`selector_check.js` が 0 件になるまで直すことを足した。6 章:軽量テーマ用の規則を、暗い・明るい・背景画像のあるテーマで修正の前後で比べることを足し、組み込みのダークテーマの行の `@media` を `prefers-color-scheme` だけにした。
- `tools/undefvarcheck.py`(新規)と手順書 5.5:フォールバックのない `var()` で、Firefox も CCSS も定義しない名前を一覧にする。13 の途中の版が 152 で消えた `--toolbar-color` を使い、規則は残ったまま色だけが継承値に変わった。`selector_check.js` や `syntaxcheck.js` には出ないので足した。修正後の master は 0 件、その途中の版は 2 件。
- `tools/visual/menu_sweep.py`(新規)と手順書 5.5「状態によってだけ出る項目」:撮影用プロフィールを版ごとに `profiles.ini` に登録すること、≡ メニューの項目の並びを en-US と ja で 0 件まで直すこと、撮影の設定で出ない画面を CustomCSSforFx の有無で見ることを足した。プロフィールの項目は登録しないと出ず、15 ケースの撮影にも写らなかった。
- `tools/visual/vislib.py`:プロフィールを最後に使った Firefox より古い Firefox で起動しようとしたら止めるようにした。古い Firefox はダイアログで止まり、撮影が進まない。
- `tools/deadcheck.py --markup`:`CustomizableUI.sys.mjs` にだけ残る名前も、要素のない名前として数えるようにした(パッチ 18)。このファイルは、なくなったウィジェットを保存されたツールバーの配置から消すため、名前を持ち続ける。Firefox のツリーのうち CSS とテスト以外のどのファイルが名前を挙げるかを CCSS の全 id で調べ、移行の処理にだけ残る名前は 18 の 5 つ(と DevTools の `developer-button`)だけだった。
