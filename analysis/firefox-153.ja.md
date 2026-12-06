# Firefox 152 → 153

2026-12-05〜06 に手順書 `docs/agent-procedure.ja.md` で進めた。実機の Firefox で画面と計算済みスタイル(styleprobe)を比べて判断し、静的チェックは候補の絞り込みに使った。

## 結論

- **153 の重さ:中。master パッチ 11 本(CSS のコミット 11)。** 対応完了。
  1. **アドオン画面のカテゴリー一覧の作り直し**:153 で about:addons の左の一覧(`categories-box`)が、設定画面と同じ `moz-page-nav` / `moz-page-nav-button` になった。既定で有効な `addons_manager_alternative_appearance.css` の色(選択中・ホバーの背景、色付きのアイコン)が当たらなくなり、`addons_manager_alternative_appearance_compact_categories.css`(アイコンだけの細い一覧)は幅 8px につぶれた。カテゴリーを常に表示・最後に置く・隠すオプション 4 つ(`availableupdates_category_always_visible`、`availableupdates_category_last_category`、`recentupdates_category_always_visible`、`recommendations_category_always_hidden`)も当たらなくなった。新しい要素に、`--page-nav-button-*` の変数と、Shadow DOM の中で完結するセレクター(`img.page-nav-icon[src=…]`、`.page-nav-icon + slot` など)で当て直した。
  2. **一覧の下のリンクの作り直し**:同じ作り直しで、「アドオンのサポート」(`#help-button`)が `moz-page-nav-button[support-page="addons-help"]` になった。`addons_support_always_hidden.css` で新しい要素も隠した。
  3. **テーマの「有効にする」ボタン**:`moz-button` になった。`addonlists_show_buttons_instead_of_menu_popup.css` で、文字が「Enabl」で切れ、枠と色がずれた。`moz-button` の変数(`--button-border` など)で 152 と同じ見た目に戻した。
  4. **サイドバーのランチャーの箱**:`<sidebar-main>` の外側の箱が `#sidebar-container` になった。`sidebar_show_on_hover.css` は `#sidebar-main` を隠していたので、新しい箱の線が残った(`Aris-t2/CustomCSSforFx#722` の報告と同じ)。両方を隠すようにした。
  5. **アドレスバーの変数の改名・削除**:`--urlbar-container-padding` が消え、`--urlbar-input-container-padding` になった。`megabar_expanding_breakout_disabled.css` で新しい名前を先に読むようにした。about:addons の `--grey-30` も消えたので、`addonlists_replace_button_labels_with_icons.css` で 152 の値(`#d7d7db`)を予備の値にした。
  6. **アドレスバーのサイト情報の後ろの間隔**:153 で、サイト情報と URL の間の間隔が、`.urlbar-input-box` の `margin-inline-start`(4px)から、サイト情報の `margin-inline-end: var(--urlbar-input-gap)`(0.45em)に移った。既定で有効な `ac_popup_megabar_compact_results.css` が `#identity-box` の `margin-inline-end` を `unset` にしていたので、間隔がなくなり URL がサイト情報に付いた。`var(--urlbar-input-gap)` にした(152 にはない変数なので、152 では今までどおり `unset` と同じ)。
  7. **組み込みのダークテーマのページ内検索バー**(153 で変わったものではない):既定で有効な `general_toolbar_colors.css` が、`:root:not([lwtheme])` で検索バーに明るい背景を当てていた。組み込みのダークテーマは `[lwtheme]` を付けないので、ダークテーマでも白地に白い文字になり、ボタンも見えなかった(152 でも同じ。`Aris-t2/CustomCSSforFx#722` の 153.5 ESR の報告)。ほかのツールバーと同じく、`@media not (-moz-toolbar-prefers-color-scheme: dark), not (prefers-color-scheme: dark)` の中に入れた。
  8. **`menubar_color.css` のダークテーマ**(153 で変わったものではない):7 と同じ原因で、このオプションを有効にすると、ダークテーマでもメニューバーが白地に黒い文字になった(同じ報告)。背景、文字色、ウィンドウのボタンの色を、7 と同じ条件の中に入れた。
  9. **`tab_toolbar_colors_force_menubar_color.css` のダークテーマ**(153 で変わったものではない):タブ列をメニューバーの色(明るい色)にするオプション。ダークテーマでもタブ列が白くなり、2 つ目のピン留めタブのアイコンが見えなくなった。7・8 と同じ条件の中に入れた。7・8 と同じ書き方のほかの色のオプション(`top_toolbar_colors_tabs_on_top`、`_tabs_not_on_top`、`_tabs_not_on_top_v2`)は、利用者が選んだ濃い色に白い文字を当てるもので、ダークテーマでも読める(152 と 153 で撮って確かめた)ので変えていない。
  10. **`default_tabs_photon.css` / `default_tabs_photon_alt.css` のダークテーマ**(153 で変わったものではない):`:root:not([lwtheme])` で、選択中のタブに明るい背景(`--classic_squared_tabs_active_tab`、`#f9f9fa`)を当てていた。ダークテーマでは文字とアイコンが白のままなので、選択中のタブの中身が見えなかった(152 でも同じ)。明るい背景を 7〜9 と同じ条件の中に入れ、ダークテーマでは軽量テーマ(`[lwtheme]`)のときと同じくツールバーの色を当てた。
  11. **`selection_color_for_dark_bg.css` のダークテーマ**(153 で変わったものではない):アドレスバーが暗いと、システム色の `Highlight` が半透明の青緑(`rgba(0, 221, 255, 0.306)`)になる。このオプションはそれを選択範囲の文字色にしていたので、組み込みのダークテーマ、Alpenglow、暗い軽量テーマのどれでも、選んだ文字がほとんど読めなかった(152 でも同じ)。`[lwtheme]` では白地に `AccentColor`(不透明。明るいテーマで出ていた色と同じ)の文字にし、組み込みのダークテーマでは当てずに Firefox 自身の選択色を使うようにした(7〜9 と同じ条件)。明るいテーマでは変えていない。
- 外部の報告と照合した(下の「外部の報告との照合」)。見つかった崩れはすべて直した。
- 台帳:`privacy.userContext.enabled`(コンテナータブ)が 153 で正式版の既定で有効になった(release-flip)。`browser.privatebrowsing.felt-privacy-v1` は 153 で設定ごと消え、常に有効になった。
- 静的チェックのツールを 2 つ直した(下の「手順への反映」)。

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

古い識別子(`#help-button`、`#sidebar-main`、旧カテゴリー一覧の `#categories` / `.category`、`--urlbar-container-padding`)は 140〜152 用に残した。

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
- `check-step.sh` を修正後の CSS と台帳で回し直した(`on-work/`)。残るのは、140〜152 用に残した古い識別子と、パッチで使い始めた 153 の変数(下の表)。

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
| `#backContainersButton` | checks:gone | 影響なし | 設定画面のコンテナーの項目が作り直され、戻るボタンがなくなった。規則は余白を足すだけで、新しい画面は崩れていない(実機で確認)。140〜152 用に残した |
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

## 未観測の範囲

- macOS と Linux は確かめていない(これまでと同じ)。
- 153.5 ESR は確かめていない(正式版の 153.0.4 で確認した)。

## 手順への反映

(生データは `analysis/raw/firefox-153/`。`check-step.log` は 152 → 153 で回した `check-step.sh` の画面出力。`on-work/` は修正後の CSS と台帳で回し直した結果)

- `tools/vardiff.py`:変数をたどった値の集合を、上限(`MAXV`)で打ち切るときの順序が、実行ごとに変わっていた(`python3 -I` では文字列のハッシュの種が毎回変わる)。同じ入力で 2 回回すと、仕分けの表の行が増えたり減ったりした(`--urlbarView-second-line-indent` の 3 行)。集合を並べてからたどるようにし、2 回回して同じ結果になることを確かめた。
- `tools/uidiff.py`、`tools/kindcheck.py`:id を拾う正規表現が `data-l10n-id="help-button"` の後ろを id と見ていた。153 で about:addons の `#help-button` が消えたのに、l10n の id として残る語のせいで「まだある」と判断され、`checks:kind` に出なかった。`-id` の後ろは拾わないようにし、`#help-button` が出ることを確かめた。
- 手順書 5.5.1:比較は変化しか示さないので、修正後の画像を一通り目で見ることを足した(パッチ 7 の崩れは A と B で同じだった)。
- 手順書 5.5.2:「1 つだけ使う」組のオプションを有効にするときは、既定で有効なものを外すことを足した(上の「操作や設定を切り替えた状態の確認」の 5)。
- 手順書 6 章:組み込みのダークテーマは `[lwtheme]` を付けないので、`:root:not([lwtheme])` で明るい色を当てるモジュールはダークテーマでも当たることを足した。
