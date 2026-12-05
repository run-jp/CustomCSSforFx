# Firefox 151 → 152

2026-12-05〜06 に手順書 `docs/agent-procedure.ja.md` で進めた。実機の Firefox で画面と計算済みスタイル(styleprobe)を比べて判断し、静的チェックは候補の絞り込みに使った。

## 結論

- **152 の重さ:中〜重。master パッチ 5 本(CSS のコミット 5 つ)と、一括書き換えのツール 1 本。** 対応完了。
  1. **Firefox の変数の大量改名**:152 でツールバー・タブ・パネルのデザイントークンの名前がそろえられた(Mozilla の bug 2034495)。`--toolbar-bgcolor` → `--toolbar-background-color`、`--tab-selected-bgcolor` → `--tab-background-color-selected`、`--panel-background` → `--panel-background-color`、`--toolbarbutton-inner-padding` → `--toolbarbutton-padding-inner`、`--toolbar-start-end-padding` → `--toolbar-padding-inline` など。CustomCSSforFx が読む・上書きする 13 個が当たらなくなり、ナビゲーションツールバーの左端の余白(2px → 8px)、`buttons` ケースのボタンの大きさ、ツールバー色を借りるタブやサイドバーの背景、アドレスバーの旧配色などが崩れた。`tools/compat_vars.py` で、使う側は `var(--新しい名前, var(--古い名前))`、上書きする側は両方の名前を書くようにした(対応表は `tools/maps/fx152-vars.txt`)。
  2. **ピン留めタブの幅**:152 で、ピン留めタブの左右の余白が固定の 10px から `(--tab-min-height − アイコンの大きさ) / 2` になった。タブの高さを下げる `default_tabs_photon.css`(28px)と `default_tabs_reduce_height.css`(29px)では、ピン留めタブが 8px 細くなり、後ろのタブが左にずれた。この 2 つで 151 と同じ 10px に戻した。
  3. **`-moz-Dialog` が白になった**:Windows で、システム色 `-moz-Dialog` が `rgb(240, 240, 240)` から `rgb(255, 255, 255)` になった(Firefox 側の変更。`ThreeDFace` は 240 のまま)。同梱の `userContent.css` で既定で有効な `addons_manager_alternative_appearance.css` の灰色のグラデーションと、設定画面の灰色の背景が白くなり、設定画面では選択中のカテゴリー(白地)が背景と区別できなくなった。`-moz-Dialog` を `ThreeDFace` に替えた。
  4. **設定画面の新デザイン**:`browser.settings-redesign.enabled` が正式版で既定で有効になった。カテゴリーは 15 個になり、「Sync」は「Account and sync」(id は同じ `category-sync`、アイコンはアカウントの `avatar-empty.svg`)になった。「組織が管理しています」のお知らせ(`nav-notice#policies-container-content`)が左の一覧から検索欄の上に移った。「Account and sync」にも独自のアイコンを当て、お知らせに検索欄と同じ余白を付けた。
  5. **設定画面の v2**:`preferences_alternative_appearance_v2.css` は、ページの見出しを検索欄の下に隠す(`#mainPrefPane` の `margin-top: -35px`)。152 では最初に一度だけ出る「Same settings, new look!」のお知らせの上の 35px が隠れたので、このお知らせにだけ上の余白を付けた。
- 外部の報告と照合した(下の「外部の報告との照合」)。見つかった崩れは 1 と同じ原因で、ほかに直していない崩れはない。
- 台帳:`browser.settings-redesign.enabled` と `browser.privatebrowsing.felt-privacy-v1` が 152 で正式版の既定で有効になった(release-flip)。メモを更新した。

## この段で入れたパッチ

| # | 内容 | ファイル |
| --- | --- | --- |
| 1 | 改名された 13 個の変数の新しい名前を追加(古い名前は 140〜151 用に残した) | 27 ファイル(`tools/compat_vars.py tools/maps/fx152-vars.txt current` の結果) |
| 2 | `:root:not([uidensity=compact], [sidebar-expand-on-hover]) .tab-content[pinned]` の左右の余白を 10px に | `default_tabs_photon.css`、`default_tabs_reduce_height.css` |
| 3 | `-moz-Dialog` → `ThreeDFace` | `addons_manager_alternative_appearance.css`、`preferences_alternative_appearance.css`、`preferences_alternative_appearance_v2.css` |
| 4 | `img.page-nav-icon[src=…avatar-empty.svg]` にも同期のアイコン、`#policies-container-content` に検索欄と同じ余白 | `preferences_alternative_appearance.css`、`preferences_alternative_appearance_v2.css` |
| 5 | `.settings-redesign-promo` に `margin-top: 35px` | `preferences_alternative_appearance_v2.css` |

`preferences_alternative_appearance_aero.css` は `preferences_alternative_appearance.css` を読み込むので、パッチ 3・4 がそのまま効く(152 で撮影して確認)。

対応表(`tools/maps/fx152-vars.txt`)の 13 個は、CustomCSSforFx が使う名前のうち、152 で Firefox が定義も参照もしなくなったものを、静的チェック(`release-checks.txt`、`release-vardiff.txt`)とソースの比較で拾った。新しい名前がどれも 152 の `browser/themes`・`toolkit/themes` で使われていることも確かめた。`--toolbar-field-focus-color` は 152 でも `smartbar.css`(AI ウィンドウ)に 1 か所だけ残っているが、通常のアドレスバーは `--toolbar-field-text-color-focus` を読むので対応表に入れた。

## 台帳

| pref | 正式版 | Nightly | 段階 |
| --- | --- | --- | --- |
| `browser.settings-redesign.enabled` | false → **true** | false → true | release-flip。パッチ 4・5 |
| `browser.privatebrowsing.felt-privacy-v1` | false → **true** | false → true | release-flip。変わるのはプライベートブラウジングのページと、その内容領域のグラデーションだけ。CustomCSSforFx が扱う識別子はない。プライベートウィンドウを 151 と 152 で撮って、ツールバーとタブに差がないことを確かめた |
| `sidebar.updatedBookmarks.enabled` | false | false → true | nightly-on |
| `browser.nova.enabled` | false | false | off |
| `sidebar.revamp` | false | true | nightly-on(Nimbus で正式版でも有効。追加の崩れなし) |

載せなかった候補:`browser.toolbars.share-button.enabled`(共有ボタン `#share-tab-button` をカスタマイズの一覧に足すだけで、既定の置き場所はない)、`browser.urlbar.trustPanel.breachAlerts*`(トラストパネルの中の新しい表示)、`browser.ipProtection.fxa.useActivateFlow`、`browser.smartwindow.allowTables`、`distribution.mozillaonline.ignore`、`widget.macos.native-popovers`(macOS だけ)。既存の UI を置き換えるものではない。

## 実機での確認結果

2026-12-05〜06、Windows 11 実機の Firefox 152.0.6 en-US(インストーラーの SHA256 を `SHA256SUMS` と照合し、`SHA256SUMS.asc` の署名を Mozilla のリリース鍵で確認、Authenticode 署名も有効。`firefox.exe` の版も 152.0.6)と 151.0.4 en-US で確認した。ja 版も同じ方法で入れたが、文字の収まりに関わる変更がなかったので撮影には使っていない。

### 固定の画面の比較(5.5.1、15 ケース)

| 比べたもの | 結果 |
| --- | --- |
| A → B(151 と 152、どちらも 151 のタグ `firefox-151-2026-12-07`) | ほぼすべてのケースのツールバー(左端の余白、`buttons` の大きさ、`dark`・`alpenglow`・`my-local-setup` の色)、`tabs-photon`・`tabs-compact` のピン留めタブ、`dark` のアドレスバー候補、設定画面とアドオン画面 |
| B → C(152 で 151 のタグと修正後のコミット `5d20751`) | 上の崩れの箇所だけが変わった |
| A → C(151 のタグの 151 と、修正後の 152) | ツールバー・タブ・メニュー・サイドバー・アドオン画面は、下の Firefox 側の変化を除いて 151 と同じ。設定画面は新デザインの分だけ違う |
| 151 で 151 のタグと修正後のコミット(12 ケース) | すべての画面が同じ。修正は 151 の見た目を変えない(`bare`・`winclassic`・`transparent` は撮っていないので、比較ツールは片側だけのケースとして終了コード 1 を返した) |

Firefox 側の変化(151 と 152 を CustomCSSforFx なしで撮った `scratch-bare` でも同じものを確かめた):

- ページとタブの右クリックメニュー、メニューバー、ブックマークメニューの余白が少し変わった(`menu.css` の値がデザイントークンの `--space-*` になった)。メニューバーを表示する `my-local-setup` では、メニューバーの項目が少し広くなり、ブックマークツールバーが 1px 右にずれた(`#PersonalToolbar` の `padding-inline: var(--space-small)`)。
- 設定画面は Firefox 自体が作り直された(上の台帳)。
- タブの 2 行目の表示(`.tab-secondary-label`、再生中・ミュートなどの文字)が消え、`.tab-label-container` の高さの指定もなくなった。

### 計算済みスタイルの比較(5.5.3)

- 15 ケースすべてで、A → B、B → C、A → C を `styleprobe.py compare --sizes` で比べた。比較できた識別子 663、要素ペア 286。
- A → B では、どのケースでもナビゲーションツールバーの左端の余白(`#sidebar-button` の幅 36 → 42px、アドレスバーの幅 −5px)が変わり、`buttons` ではボタンの大きさ、`tabs-compact`・`transparent` では `.tab-label-container` の高さも変わった。
- A → C で残ったのは、CustomCSSforFx なしの Firefox 同士の比較と同じ差(`.tab-secondary-label` の消滅、`.tab-label-container` の高さ 32 → 20px)と、`my-local-setup` のメニューバー(+9px)とブックマークツールバー(−1px、計測のたびに揺れる欄)だけ。
- styleprobe の起動直後のウィンドウにはピン留めタブがないので、ピン留めタブの幅は `scene.py run` で測った。`default_tabs_photon` で 151 は 37px、152(修正前)は 29px、パッチ 2 で 37px。
- 設定画面は Marionette で `.main-content` の `clientWidth` と `scrollWidth` を測った。標準、v2、aero のどれも 151 と 152 で 982 / 982(はみ出しなし)。

### 操作や設定を切り替えた状態の確認

1. **設定画面の 3 つの版**:標準、v2、aero を 151(151 のタグ)と 152(修正後)で撮った。どれも灰色の背景(`ThreeDFace`)、選択中のカテゴリーは白地(v2 は水色)、独自アイコンは「Account and sync」「Home and startup」「Search」「Privacy and security」に当たる。新しいカテゴリーのアイコンは Firefox のまま(151 の AI controls などと同じ扱い)。暗いテーマ(`dark` ケース)でも崩れはない。
2. **アドオン画面**:`scene.py addons` でテーマの一覧を、`addonlists_compact` と `addonlists_only_show_buttons_on_hover` を有効にした状態も、151 と 152 で撮った。背景の灰色のグラデーションを含めて同じ。
3. **メニューの背景**(`popup_menus_menu_background.css` を有効に):ツールバーの右クリックメニューを開いて、`--panel-background-color` と背景色を測った。152 では Firefox の既定の `Menu` と同じ値になるので、見た目では区別できないが、新しい名前にも値が入ることを確かめた。
4. **メニューバーを表示し、暗いテーマにした状態**(外部の報告の条件):Firefox ボタン、メニューバー、タブ列が重ならないこと、選択中のタブとナビゲーションツールバーの位置が 151 と同じことを確かめた。
5. **新しいタブページの暗い配色**(`dark_appearance.css`):151 と 152 で、ロゴ、検索欄、ショートカットが 151 と同じに出る。
6. **プライベートウィンドウ**:151 と 152 で撮った。違いはプライベートブラウジングのページの背景だけ。

### 機械チェック

- `node tools/syntaxcheck.js . firefox-151-2026-12-07 5d20751`:変えた 31 ファイルで、ルール数が減ったものなし(`default_tabs_photon.css` と `default_tabs_reduce_height.css` は 1 つ増えた)。
- `check-step.sh` を修正後の CSS と台帳で回し直した(`on-work/`)。残るのは、140〜151 用に残した古い名前の変数と識別子(下の表)。

### 外部の報告との照合(7 章)

- **`Aris-t2/CustomCSSforFx#722`(2026-06-18 の書き込み)**:152 で `classic_squared_tabs` の選択中のタブが透明になり、Firefox ボタンがタブ列に重なるという報告。返信の回避策は `--tab-selected-bgcolor` → `--tab-selected-background-color`、`--toolbar-bgcolor` → `--toolbar-background-color` などの置き換えで、パッチ 1 と同じ原因(返信の `--tab-selected-background-color` は誤りで、152 の名前は `--tab-background-color-selected`)。この fork の修正後のコミットで、メニューバーを表示し暗いテーマにした状態を撮り、重なりがないことを確かめた(上の 4)。重なりは報告者の CSS(`Aris-t2/CustomCSSforFx` の版)でのもので、この fork では再現しなかった。
- **elevenforum の「Firefox ignores css style for all menu backgrounds after upgrade to v152」**:メニューの背景の指定が効かなくなった報告。サイトが自動取得を拒否したため本文は読めなかったが、検索結果の要約では、パネルの背景の変数を新しい名前にして直ったとある。パッチ 1 の `--panel-background` → `--panel-background-color` と同じ。
- **Mozilla の bug 2034495**:ツールバーのトークン名をそろえた変更。152 で入った。パッチ 1 の対応表はこの改名の範囲。
- **`r/FirefoxCSS`**:152 と CustomCSSforFx、152 と改名された変数の組み合わせで探した。関係する投稿は見つからなかった。
- この fork の Discussions に 152 の報告はなかった。`Aris-t2/CustomCSSforFx` の Issues(#768〜#797)にも 152 の報告はなかった。

## 機械チェックの仕分け

| 項目 | 出どころ | 扱い | メモ |
| --- | --- | --- | --- |
| `#policies-container` | checks:gone | パッチ | 新しい `#policies-container-content` も同じ余白に(パッチ 4)。古い id は 140〜151 用に残した |
| `#urlbar-searchmode-switcher` | checks:gone | 影響なし | 151 で `.searchmode-switcher` も隠すようにしてある。古い id は 140〜150 用 |
| `--tab-selected-bgcolor` | checks:gone | パッチ | パッチ 1。古い名前は 140〜151 用に残した |
| `--toolbar-bgcolor` | checks:gone | パッチ | パッチ 1 |
| `--toolbar-color` | checks:gone | パッチ | パッチ 1 |
| `--toolbar-start-end-padding` | checks:gone | パッチ | パッチ 1 |
| `--toolbarbutton-active-background` | checks:gone | パッチ | パッチ 1 |
| `--toolbarbutton-hover-background` | checks:gone | パッチ | パッチ 1 |
| `.tab-secondary-label` | checks:gone | 影響なし | Firefox がタブの 2 行目の表示をなくした。規則は 140〜151 用に残した |
| `[secondarytext-unsupported` | checks:gone | 影響なし | 属性がなくなり `:not([secondarytext-unsupported])` は常に当たるが、中身の `height: unset` は Firefox が高さの指定をやめたので何も変えない。styleprobe でも CCSS なしと同じ差だけ |
| `--tab-selected-bgcolor` | checks:vardef | パッチ | パッチ 1 |
| `--toolbar-bgcolor` | checks:vardef | パッチ | パッチ 1 |
| `--toolbar-color` | checks:vardef | パッチ | パッチ 1 |
| `--toolbar-start-end-padding` | checks:vardef | パッチ | パッチ 1 |
| `--toolbarbutton-active-background` | checks:vardef | パッチ | パッチ 1 |
| `--toolbarbutton-hover-background` | checks:vardef | パッチ | パッチ 1 |
| `--panel-color` | checks:varuse | パッチ | パッチ 1(`--panel-text-color`) |
| `--tab-selected-bgcolor` | checks:varuse | パッチ | パッチ 1 |
| `--toolbar-field-color` | checks:varuse | パッチ | パッチ 1 |
| `--toolbar-field-focus-background-color` | checks:varuse | パッチ | パッチ 1 |
| `--toolbar-field-focus-border-color` | checks:varuse | パッチ | パッチ 1 |
| `--toolbar-start-end-padding` | checks:varuse | パッチ | パッチ 1 |
| `--toolbarbutton-inner-padding` | checks:varuse | パッチ | パッチ 1 |
| `hidden` | checks:attr | 影響なし | 増えた `toggleAttribute` は AI ウィンドウの `memories-icon-button` とサイトの不具合報告(`ReportBrokenSite`)のもの。画面の比較で差なし |
| `.card` | checks:layout | 影響なし | `moz-card` の Shadow DOM の中の `.moz-card` が `display: flex` に。CCSS の `.addon.card` は about:addons の別の要素。アドオン画面(通常と `addonlists_compact`)は 151 と同じ |
| `--button-background-color-ghost-hover` | vardiff:borrowed | 影響なし | 増えた値は AI ウィンドウのもの。`tab_audio_icon` の対象は変わらない |
| `--focus-outline-color` | vardiff:borrowed | 影響なし | 色の値の一部が新しいパレットに(Nova など)。`my-local-setup` のアドレスバーは 151 と同じ |
| `--link-color` | vardiff:borrowed | 影響なし | 同上。`urlbar` ケースの候補の画面は 151 と同じ |
| `--text-color` | vardiff:borrowed | 影響なし | 設定画面の文字色。画面で確認 |
| `--toolbar-bgcolor` | vardiff:borrowed | パッチ | パッチ 1 |
| `--toolbar-color` | vardiff:borrowed | パッチ | パッチ 1 |
| `--toolbarbutton-active-background` | vardiff:borrowed | パッチ | パッチ 1 |
| `--toolbarbutton-hover-background` | vardiff:borrowed | パッチ | パッチ 1 |
| `--chrome-content-separator-color` | vardiff:borrowed | 影響なし | 新しい文脈の値だけが増えた |
| `--lwt-additional-images` | vardiff:borrowed | 影響なし | 新しいテーマ(AI ウィンドウなど)の値だけが増えた |
| `--background-color-canvas` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている。設定・アドオン画面は撮影で確認 |
| `--button-border-color-ghost` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている |
| `--button-icon-fill` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている |
| `--content-search-handoff-ui-background-color` | vardiff:overridden | 影響なし | 新しいタブページの暗い配色で指定している。151 と 152 で撮影して同じ |
| `--content-search-handoff-ui-caret-color` | vardiff:overridden | 影響なし | 同上 |
| `--content-search-handoff-ui-color` | vardiff:overridden | 影響なし | 同上 |
| `--content-search-handoff-ui-fill` | vardiff:overridden | 影響なし | 同上 |
| `--icon-color` | vardiff:overridden | 影響なし | 新しいタブページの定義は 152 にも残っている(`vardiff` が拾えなかっただけ)。撮影で同じ |
| `--newtab-background-card` | vardiff:overridden | 影響なし | 同上 |
| `--newtab-background-color-secondary` | vardiff:overridden | 影響なし | 同上 |
| `--newtab-element-active-color` | vardiff:overridden | 影響なし | 同上 |
| `--newtab-element-hover-color` | vardiff:overridden | 影響なし | 同上 |
| `--newtab-primary-element-text-color` | vardiff:overridden | 影響なし | 同上 |
| `--newtab-text-primary-color` | vardiff:overridden | 影響なし | 同上 |
| `--newtab-text-secondary-text` | vardiff:overridden | 影響なし | 同上 |
| `--page-nav-button-background-color` | vardiff:overridden | 影響なし | CCSS が指定している変数。設定画面の 3 つの版で確認 |
| `--page-nav-button-background-color-hover` | vardiff:overridden | 影響なし | 同上 |
| `--page-nav-button-indicator-color` | vardiff:overridden | 影響なし | 同上 |
| `--page-nav-button-text-color` | vardiff:overridden | 影響なし | 同上 |
| `--page-nav-button-text-color-hover` | vardiff:overridden | 影響なし | 同上 |
| `--panel-background` | vardiff:overridden | パッチ | パッチ 1(`--panel-background-color`) |
| `--panel-color` | vardiff:overridden | パッチ | パッチ 1(`--panel-text-color`) |
| `--panel-padding` | vardiff:overridden | 影響なし | `var(--dimension-16)` が `16px` と書かれるようになっただけ |
| `--tab-loading-fill` | vardiff:overridden | 影響なし | Firefox の色が少し変わった。CCSS は `!important` で上書きしている |
| `--tab-selected-bgcolor` | vardiff:overridden | パッチ | パッチ 1 |
| `--toolbar-field-border-color` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている(150 で直した値)。アドレスバーの画面は同じ |
| `--toolbar-field-color` | vardiff:overridden | パッチ | パッチ 1 |
| `--toolbar-field-focus-background-color` | vardiff:overridden | パッチ | パッチ 1 |
| `--toolbar-field-focus-border-color` | vardiff:overridden | パッチ | パッチ 1 |
| `--toolbar-field-focus-color` | vardiff:overridden | パッチ | パッチ 1(`--toolbar-field-text-color-focus`) |
| `--toolbar-start-end-padding` | vardiff:overridden | パッチ | パッチ 1 |
| `--toolbarbutton-inner-padding` | vardiff:overridden | パッチ | パッチ 1 |
| `--button-border-radius` | vardiff:overridden | 影響なし | 新しい文脈の値だけが増えた |
| `--button-size-icon` | vardiff:overridden | 影響なし | 同上。設定画面の幅 950px 以下の規則で使う値は変わらない |
| `--panel-border-radius` | vardiff:overridden | 影響なし | 同上 |
| `--tab-min-height` | vardiff:overridden | パッチ | 値の追加は新しい文脈のものだが、152 でピン留めタブの余白がこの変数から決まるようになった(パッチ 2) |
| `--toolbar-field-background-color` | vardiff:overridden | 影響なし | 新しい文脈の値だけが増えた |
| `--toolbarbutton-border-radius` | vardiff:overridden | 影響なし | 同上 |
| `#category-experimental` | jshidden | 影響なし | 新デザインでも同じ id。CCSS のカテゴリーを隠すモジュールは表示の切り替えに関係なく `display: none` |
| `#category-general` | jshidden | 影響なし | 新デザインでは隠れる(中身は「Account and sync」などに分かれた)。アイコンの規則は 140〜151 用に残した |
| `#category-more-from-mozilla` | jshidden | 影響なし | `#category-experimental` と同じ |
| `browser.theme.native-theme` | ledger:unresolved | 影響なし | 151 と同じ。`firefox.js` に既定値がない |
| `browser.design-tokens.nova` | ledger:unresolved | 誤検出 | `firefox.js` から消え、残る参照はコメントだけ |
| `#sidebar-header` | pref:sidebar.revamp:jshidden | 影響なし | 148 で対応済みの新サイドバーの分岐。`sidebar` の画面は同じ |
| `#sidebar-main` | pref:sidebar.revamp:jshidden | 影響なし | 同上 |
| `#sidebar-header` | pref:sidebar.updatedBookmarks.enabled:jshidden | 影響なし | 正式版では無効 |
| `#sidebar-main` | pref:sidebar.updatedBookmarks.enabled:jshidden | 影響なし | 同上 |
| `--content-search-handoff-ui-background-color` | pref:browser.privatebrowsing.felt-privacy-v1:on-vardiff | 影響なし | プライベートブラウジングのページの検索欄。CCSS の指定は新しいタブページ(`about:newtab`)だけ |
| `--content-search-handoff-ui-caret-color` | pref:browser.privatebrowsing.felt-privacy-v1:on-vardiff | 影響なし | 同上 |
| `--content-search-handoff-ui-color` | pref:browser.privatebrowsing.felt-privacy-v1:on-vardiff | 影響なし | 同上 |
| `--content-search-handoff-ui-fill` | pref:browser.privatebrowsing.felt-privacy-v1:on-vardiff | 影響なし | 同上 |
| `--content-search-handoff-ui-background-color` | pref:browser.privatebrowsing.felt-privacy-v1:off-vardiff | 影響なし | 同上 |
| `--content-search-handoff-ui-caret-color` | pref:browser.privatebrowsing.felt-privacy-v1:off-vardiff | 影響なし | 同上 |
| `--content-search-handoff-ui-color` | pref:browser.privatebrowsing.felt-privacy-v1:off-vardiff | 影響なし | 同上 |
| `--content-search-handoff-ui-fill` | pref:browser.privatebrowsing.felt-privacy-v1:off-vardiff | 影響なし | 同上 |
| `--background-color-canvas` | pref:browser.settings-redesign.enabled:on-vardiff | 影響なし | CCSS が自分の値を入れている。設定画面を撮影で確認 |
| `--panel-background` | pref:browser.settings-redesign.enabled:on-vardiff | パッチ | パッチ 1 |
| `--background-color-canvas` | pref:browser.settings-redesign.enabled:off-vardiff | 影響なし | 旧デザインの側。152 の正式版では使われない |
| `--toolbar-field-background-color` | pref:browser.settings-redesign.enabled:off-vardiff | 影響なし | 同上 |
| `--chrome-content-separator-color` | pref:sidebar.revamp:off-to-on-vardiff | 影響なし | vardiff:borrowed と同じ |
| `--toolbar-background-color` | vardiff:borrowed | パッチ | 修正後(`on-work/`)に出る、パッチ 1 の新しい名前。151 にはない名前なので、152 の値がすべて「新しい値」になる。画面は 151 と同じ |
| `--toolbar-text-color` | vardiff:borrowed | パッチ | 修正後(`on-work/`)に出る、パッチ 1 の新しい名前。151 にはない名前なので、152 の値がすべて「新しい値」になる。画面は 151 と同じ |
| `--toolbarbutton-background-color-active` | vardiff:borrowed | パッチ | 修正後(`on-work/`)に出る、パッチ 1 の新しい名前。151 にはない名前なので、152 の値がすべて「新しい値」になる。画面は 151 と同じ |
| `--toolbarbutton-background-color-hover` | vardiff:borrowed | パッチ | 修正後(`on-work/`)に出る、パッチ 1 の新しい名前。151 にはない名前なので、152 の値がすべて「新しい値」になる。画面は 151 と同じ |
| `--panel-background-color` | vardiff:overridden | パッチ | 同上(パッチ 1 で上書きする側にも新しい名前を書いた) |
| `--panel-text-color` | vardiff:overridden | パッチ | 同上(パッチ 1 で上書きする側にも新しい名前を書いた) |
| `--tab-background-color-selected` | vardiff:overridden | パッチ | 同上(パッチ 1 で上書きする側にも新しい名前を書いた) |
| `--toolbar-field-background-color-focus` | vardiff:overridden | パッチ | 同上(パッチ 1 で上書きする側にも新しい名前を書いた) |
| `--toolbar-field-border-color-focus` | vardiff:overridden | パッチ | 同上(パッチ 1 で上書きする側にも新しい名前を書いた) |
| `--toolbar-field-text-color` | vardiff:overridden | パッチ | 同上(パッチ 1 で上書きする側にも新しい名前を書いた) |
| `--toolbar-field-text-color-focus` | vardiff:overridden | パッチ | 同上(パッチ 1 で上書きする側にも新しい名前を書いた) |
| `--toolbar-padding-inline` | vardiff:overridden | パッチ | 同上(パッチ 1 で上書きする側にも新しい名前を書いた) |
| `--toolbarbutton-padding-inner` | vardiff:overridden | パッチ | 同上(パッチ 1 で上書きする側にも新しい名前を書いた) |
| `--toolbar-background-color` | pref:browser.settings-redesign.enabled:off-vardiff | パッチ | 同上。旧デザインの側の値で、152 の正式版では使われない |
| `--panel-background-color` | pref:browser.settings-redesign.enabled:off-vardiff | パッチ | 同上。旧デザインの側の値で、152 の正式版では使われない |
| `--tab-background-color-selected` | pref:browser.settings-redesign.enabled:off-vardiff | パッチ | 同上。旧デザインの側の値で、152 の正式版では使われない |
| `--toolbar-field-background-color-focus` | pref:browser.settings-redesign.enabled:off-vardiff | パッチ | 同上。旧デザインの側の値で、152 の正式版では使われない |

## 未観測の範囲

- macOS と Linux は確かめていない(これまでと同じ)。
- `ThreeDFace` は、Windows のハイコントラストでは利用者のシステム色になる(151 の `-moz-Dialog` も同じだった)。

## 手順への反映

(生データは `analysis/raw/firefox-152/`。`check-step.log` は 151 → 152 で回した `check-step.sh` の画面出力。`on-work/` は修正後の CSS と台帳で回し直した結果)

- 変数の改名が多い段のために `tools/compat_vars.py` を足した。`rename_vars.py` と違い、古い名前を残す(手順書 5.4 の書き方)。何度実行しても同じ結果になる。
- システム色の値の変化(`-moz-Dialog`)は、静的チェックには出ない。画面の比較で見つけ、`scene.py run` で Firefox 151 と 152 のシステム色の値を測って確かめた。手順書 6 章に足した。
