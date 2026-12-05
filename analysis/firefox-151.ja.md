# Firefox 150 → 151

2026-12-05〜06 に手順書 `docs/agent-procedure.ja.md` で進めた。151 からは、実機の Firefox で画面と計算済みスタイル(styleprobe)を比べて判断した。静的チェックは候補の絞り込みに使った。

## 結論

- **151 の重さ:中。master パッチ 5 本(CSS のコミット 5 つ)。** 対応完了。
  1. **タブ列の区切り線**:Firefox 151 で、タブの前の区切り線が `#tabbrowser-tabs` の枠・余白から `#tabbrowser-tabs::before` に移った。`default_tabs_photon.css`、`tabs_below_navigation_toolbar.css`、`tabs_multiple_lines.css` で、消していた区切り線がまた出て、タブが 5px 右にずれた(複数段では 1 段目だけがずれて、2 段目以降と揃わなくなった)。実機の画面の比較で見つけた。
  2. **パネルの項目の余白の変数**:`--arrowpanel-menuitem-margin/-padding` が `--panel-menuitem-margin/-padding` に改名された。`popup_compact_menus.css` に新しい名前を足した(古い名前は 140〜150 用に残した)。
  3. **設定画面(about:preferences)**:左のカテゴリーの一覧が `moz-page-nav`(Shadow DOM の部品)になり、検索欄が `#search-container` に移った。同梱の `userContent.css` で既定で有効な `preferences_alternative_appearance.css` で、ページが横にはみ出して横スクロールバーが出た。検索欄の配置と、カテゴリーの色(選択中は白地、ホバーは強調色)を直した。
  4. **設定画面の v2**:`preferences_alternative_appearance_v2.css` も同じように、検索欄の後ろに白い四角が出ていた。背景色とカテゴリーの色を直した。
  5. **検索モードの切り替えボタン**:`#urlbar-searchmode-switcher` が id のない `<moz-button class="searchmode-switcher">` になり、`urlbar_searchmode_switcher_hidden.css` で隠れなくなった。クラスでも隠すようにした。
- 設定画面のカテゴリーの独自アイコン(PNG)は、ここでは「戻せない」と判断したが誤りだった。タグの後に直した(下の「タグの後の修正」)。
- 台帳に `sidebar.updatedBookmarks.enabled` を足した(151 で現れた。正式版・Nightly とも無効。有効にすると JavaScript が `#sidebar-header` を隠す)。`browser.nova.enabled` と `browser.settings-redesign.enabled` は、やり直しのときに台帳に載せてあり、どちらも無効のまま。
- タグ `firefox-151-2026-12-05` を、この 5 本を入れた master(951e8ac)に打った。150 のタグの後に master に入った README と Issue テンプレートの変更も、このタグに含まれる。

## この段で入れたパッチ

| # | 内容 | ファイル |
| --- | --- | --- |
| 1 | `#tabbrowser-tabs[orient="horizontal"]::before` を、photon では消し、下置きでは枠だけ消し、複数段では消して 150 までと同じ枠と余白を `#tabbrowser-tabs` に戻す(`:where()` で詳細度を 0 にし、photon と併用したときは photon の指定が勝つ) | `default_tabs_photon.css`、`tabs_below_navigation_toolbar.css`、`tabs_multiple_lines.css` |
| 2 | `--panel-menuitem-margin`、`--panel-menuitem-padding` を追加 | `popup_compact_menus.css` |
| 3 | `#search-container` に `.sticky-container` と同じ幅・余白・`position: relative`、上の 40px の余白を 5px に、`#searchInput` の幅から左右の余白を引く。カテゴリーの色は `--page-nav-button-*` 変数で指定 | `preferences_alternative_appearance.css` |
| 4 | `#search-container` に背景色と幅・余白、カテゴリーの色を `--page-nav-button-*` 変数で指定 | `preferences_alternative_appearance_v2.css` |
| 5 | `.searchmode-switcher` も隠す | `urlbar_searchmode_switcher_hidden.css` |

`preferences_alternative_appearance_aero.css` は `preferences_alternative_appearance.css` を読み込むので、パッチ 3 がそのまま効く。`.navigation` の背景色は当たらなくなったが、同じ規則の `window > stack > hbox` で左側も水色になる(151 で撮影して確認)。

## 台帳

| pref | 正式版 | Nightly | 段階 |
| --- | --- | --- | --- |
| `browser.nova.enabled` | false | false | off |
| `browser.settings-redesign.enabled` | false | false | off |
| `sidebar.updatedBookmarks.enabled` | false | false | off(**151 で追加**) |
| `browser.design-tokens.nova` | — | — | 151 で `firefox.js` から消えた。残る参照はコメントだけ(`prefledger.py` は unresolved と出す) |
| `browser.urlbar.nova.featureGate` | — | — | old-gone。CCSS 側で片付けるものはない |
| `sidebar.revamp` | false | true | nightly-on(Nimbus で正式版でも有効。追加の崩れなし) |

載せなかった候補:`browser.newtabpage.activity-stream.nova.enabled`(新しいタブページの中。Shadow DOM で CCSS から届かない)、`browser.smartwindow.*`(AI ウィンドウ)、`browser.privatebrowsing.resetPBM.enabled`、`browser.contentsharing.*` ほか。既存の UI を置き換えるものではない。

## 実機での確認結果

2026-12-05〜06、Windows 11 実機の Firefox 151.0.4 en-US(インストーラーの SHA256 を `SHA256SUMS` と照合し、`SHA256SUMS.asc` の署名を Mozilla のリリース鍵で確認、Authenticode 署名も有効。`firefox.exe` の版も 151.0.4)と 150.0.3 en-US で確認した。ja 版も同じ方法で入れたが、文字の収まりに関わる変更がなかったので撮影には使っていない。

### 固定の画面の比較(5.5.1、15 ケース)

| 比べたもの | 結果 |
| --- | --- |
| A → B(150 と 151、どちらも 150 のタグ `firefox-150-2026-12-05`) | 下の Firefox 側の変化のほか、`tabs-photon`・`tabs-below`・`tabs-multirow`・`my-local-setup` のタブ列、`default`・`dark`・`alpenglow` の設定画面 |
| B → C(151 で 150 のタグと修正後のコミット) | 変わったのは上のタブ列と設定画面、`menus` の ≡ メニューの「Sync and save data」行とブックマークフォルダーのポップアップの余白(パッチ 2 で 150 と同じ詰め方に戻った)だけ。ほかの 8 ケースは同じ |
| A → C(150 のタグの 150 と、修正後の 151) | タブ列は 150 と同じ位置に戻った。残る差は下の Firefox 側の変化だけ |
| 150 で 150 のタグと修正後のコミット(7 ケース) | すべての画面が同じ。修正は 150 の見た目を変えない |

Firefox 側の変化(150 と 151 を CustomCSSforFx なしで撮った `scratch-bare` でも同じものを確かめた):

- アドレスバーの候補の行が少し低くなった(36px → 34px)。
- サイドバーを閉じたあと、サイドバーのランチャー(左端のアイコン列)が 151 では表示されたまま残らない。150 ではメニューを撮る場面でランチャーが残っていて、その分ページが右にずれていた。
- アドレスバーの入力欄の幅が 2px 狭くなった(`.urlbar-input-container` などが `hbox` から `div` に)。
- 設定画面は Firefox 自体が作り直された(左の一覧、検索欄の位置、AI controls など)。

### 計算済みスタイルの比較(5.5.3)

- `default` ほか 14 ケースで、A → B、B → C、A → C を `styleprobe.py compare --sizes` で比べた。比較できた識別子 663、要素ペア 288。
- A → B で、CustomCSSforFx なしの Firefox 同士の比較と同じ差:`#urlbar-searchmode-switcher` が消えた(1 → 0)、`.urlbar-background` と `.urlbar-input-container` のタグが `hbox` → `div`、入力欄の幅 -2px、`#tabbrowser-tabs` の幅 +2px。
- `tabs-photon`・`tabs-below`・`tabs-multirow`・`my-local-setup` だけ、`#tabbrowser-arrowscrollbox` が 5px 狭く、各タブが 1px 狭くなっていた(区切り線のずれ)。B → C で 150 と同じ値に戻った。
- 設定画面は styleprobe の対象外(ブラウザーウィンドウだけを測る)なので、Marionette で `.main-content` の `clientWidth` と `scrollWidth` を測った。150 のタグでは 982 / 987(横にはみ出す)、パッチ 3 で 982 / 982。aero も同じ(982 / 989 → 982 / 982)。v2 ははみ出していなかった。

### 操作や設定を切り替えた状態の確認

1. **検索モードの切り替えボタン**(`urlbar_searchmode_switcher_hidden.css` を有効に):150 のタグでは、150 で隠れ、151 で表示された。パッチ 5 では 151 でも 150 でも隠れた(`scene.py run` でアドレスバーを撮影し、`getComputedStyle` の `display` を確認)。
2. **設定画面の 3 つの版**:標準(`default`・`dark`・`alpenglow`)、aero、v2 を 151 で撮った。標準は、選択中のカテゴリーが白地に黒字(暗いテーマでも 150 と同じく白地)、ホバーは強調色。v2 は選択中が水色(`#c1d2ee`)。カテゴリーのアイコンだけは Firefox のまま。
3. **タブ列**:`tabs-photon`、`tabs-below`、`tabs-multirow`、`my-local-setup` を拡大して比べ、区切り線とタブの位置が 150 と同じになったことを確かめた。

### 機械チェック

- `node tools/syntaxcheck.js . firefox-150-2026-12-05 <修正後のコミット>`:変えた 6 ファイルで、ルール数が減ったものなし。
- `check-step.sh` を修正後の CSS と台帳で回し直した(`on-work/`)。残るのは、140〜150 用に残した古い識別子と変数(下の表)。

### 外部の報告との照合(7 章)

- **`Aris-t2/CustomCSSforFx#795`(「Firefox 151 Breakages」)**:≡ メニューとブックマークのメニューの項目の余白が効かなくなった報告。原因は `--arrowpanel-*` から `--panel-*` への改名で、パッチ 2 と同じ。`[type=arrow]` が消えたという書き込みもあったが、151 のソースにも `menupopup[type="arrow"]` は残っていて、`popup_compact_menus.css` の該当規則は効いている(`menus` ケースの画面が 150 と同じ)。同じ Discussion の URL バーの枠と角丸の話は、Nova(`browser.nova.enabled`、151 では無効)を有効にした場合のもの。
- **Mozilla サポート(questions/1582774)**:151 で ≡ メニューと履歴の一覧の余白が効かなくなった報告。解決策は `--panel-menuitem-padding` への置き換えで、パッチ 2 と同じ。
- **`r/FirefoxCSS`**:151 と CustomCSSforFx、151 とタブ・メニューの組み合わせで探した。上の 2 件以外に関係する投稿は見つからなかった。
- この fork の Discussions に 151 の報告はなかった。`Aris-t2/CustomCSSforFx` の Issues(#768〜#797)にも 151 の報告はなかった。

## 機械チェックの仕分け

| 項目 | 出どころ | 扱い | メモ |
| --- | --- | --- | --- |
| `.sticky-inner-container` | checks:gone | パッチ | 設定画面の作り直し。パッチ 3。古い規則は 140〜150 用に残した |
| `#urlbar-go-button` | checks:kind | 影響なし | CCSS は `.urlbar-go-button` も指定している |
| `#urlbar-searchmode-switcher` | checks:kind | パッチ | パッチ 5。実機で確認 |
| `.navigation` | checks:kind | 影響なし | aero の背景色。同じ規則の `window > stack > hbox` で同じ色になる(151 で撮影) |
| `--arrowpanel-background` | checks:varuse | 影響なし | 同じ規則で `--panel-background` も指定している |
| `--arrowpanel-border-radius` | checks:varuse | 影響なし | 同じ規則で `--panel-border-radius` も指定している |
| `--arrowpanel-color` | checks:varuse | 影響なし | 同じ規則で `--panel-color` も指定している |
| `--arrowpanel-menuitem-margin` | checks:varuse | パッチ | パッチ 2。古い名前は 140〜150 用に残した |
| `--arrowpanel-menuitem-padding` | checks:varuse | パッチ | パッチ 2。古い名前は 140〜150 用に残した |
| `_moz-menuactive` | checks:attr | 影響なし | 減ったのは `common-shared.css` のコメントの 1 か所 |
| `hidden` | checks:attr | 影響なし | `toggleAttribute` の数は変わらない(8 → 8)。画面の比較で差なし |
| `#sidebar-button` | checks:hidden | 影響なし | AI ウィンドウの没入表示のときだけ隠れる |
| `.search-one-offs` | checks:hidden | 影響なし | AI ウィンドウ(`.smartbar`)の中だけ |
| `#categories` | checks:layout | 影響なし | about:addons の `#categories` の規則は `:not(moz-page-nav)` 付きに移っただけ。about:addons の画面は 150 と同じ(差はランチャーの有無だけ) |
| `.meta` | checks:layout | 影響なし | 新しいタブページの Nova(`.nova-enabled`)の中だけ。about:logins の CSS は 150 と同じ |
| `.search-wrapper` | checks:layout | 影響なし | 新しいタブページの Nova(`.nova-enabled`)の中だけ |
| `.urlbar-input-container` | checks:layout | 影響なし | `hbox` → `div` で `display: flex` を明示。styleprobe でも CCSS なしと同じ差だけ |
| `--border-color` | vardiff:borrowed | 影響なし | 増えた値は Nova と新しい部品のもの。about:addons の画面は 150 と同じ |
| `--button-background-color-ghost-hover` | vardiff:borrowed | 影響なし | 増えた値は Nova のもの(151 では無効) |
| `--chrome-content-separator-color` | vardiff:borrowed | 影響なし | `light-dark()` で暗い配色の値が分かれただけ。明るい配色の値は同じ。`dark` ケースの画面も同じ |
| `--focus-outline-color` | vardiff:borrowed | 影響なし | 増えた値は Nova と AI ウィンドウのもの。URL バーの画面は同じ |
| `--text-color` | vardiff:borrowed | 影響なし | 設定画面の文字色。画面で確認(パッチ 3 の範囲) |
| `--urlbarView-second-line-indent` | vardiff:borrowed | 影響なし | `0px` が `0` と書かれるようになっただけ。`urlbar` ケースの画面は同じ |
| `--link-color` | vardiff:borrowed | 影響なし | 新しい文脈(Nova など)の値だけが増えた |
| `--toolbarbutton-active-background` | vardiff:borrowed | 影響なし | 新しい文脈の値だけが増えた。`buttons` ケースの画面は同じ |
| `--arrowpanel-background` | vardiff:overridden | 影響なし | checks:varuse と同じ |
| `--arrowpanel-border-radius` | vardiff:overridden | 影響なし | checks:varuse と同じ |
| `--arrowpanel-color` | vardiff:overridden | 影響なし | checks:varuse と同じ |
| `--arrowpanel-menuitem-margin` | vardiff:overridden | パッチ | パッチ 2 |
| `--arrowpanel-menuitem-padding` | vardiff:overridden | パッチ | パッチ 2 |
| `--background-color-canvas` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている。設定・アドオン画面は撮影で確認 |
| `--button-border-color-ghost` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている |
| `--button-icon-fill` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている |
| `--page-nav-button-background-color` | vardiff:overridden | パッチ | パッチ 3・4 で CCSS が指定した変数 |
| `--page-nav-button-background-color-hover` | vardiff:overridden | パッチ | パッチ 3・4 で CCSS が指定した変数 |
| `--page-nav-button-indicator-color` | vardiff:overridden | パッチ | パッチ 3・4 で CCSS が指定した変数 |
| `--page-nav-button-indicator-width` | vardiff:overridden | パッチ | パッチ 3・4 で CCSS が指定した変数 |
| `--panel-background` | vardiff:overridden | 影響なし | `var(--arrowpanel-background)` 経由をやめて値を直接書くようになった。CCSS の値が勝つ |
| `--panel-border-radius` | vardiff:overridden | 影響なし | 同上 |
| `--panel-color` | vardiff:overridden | 影響なし | 同上 |
| `--panel-padding` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている。`menus` ケースの画面は 150 と同じ |
| `--panel-menuitem-margin` | vardiff:overridden | パッチ | パッチ 2 で CCSS が指定した変数 |
| `--panel-menuitem-padding` | vardiff:overridden | パッチ | パッチ 2 で CCSS が指定した変数 |
| `--tab-loading-fill` | vardiff:overridden | 影響なし | 定義が `tab.tokens.css` に移った。CCSS は `:root` で `!important` 付きで上書きしている |
| `--toolbar-field-border-color` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている(150 で直した値)。URL バーの画面は同じ |
| `--toolbar-field-focus-border-color` | vardiff:overridden | 影響なし | CCSS が自分の値を入れている |
| `#sidebar-header` | jshidden | 影響なし | `sidebar.updatedBookmarks.enabled`(無効)のときだけ隠れる。台帳に追加 |
| `#sidebar-main` | jshidden | 影響なし | 同じ pref の分岐。無効 |
| `browser.design-tokens.nova` | ledger:unresolved | 誤検出 | `firefox.js` から消え、残る参照はコメントだけ |
| `#sidebar-header` | pref:sidebar.revamp:jshidden | 影響なし | 148 で対応済みの新サイドバーの分岐。`sidebar` の画面は同じ |
| `#sidebar-main` | pref:sidebar.revamp:jshidden | 影響なし | 同上 |
| `--urlbarView-second-line-indent` | pref:sidebar.revamp:on-vardiff | 影響なし | vardiff:borrowed と同じ(`0px` → `0`) |
| `--chrome-content-separator-color` | pref:sidebar.revamp:off-to-on-vardiff | 影響なし | vardiff:borrowed と同じ |
| `--urlbarView-second-line-indent` | pref:sidebar.revamp:off-to-on-vardiff | 影響なし | vardiff:borrowed と同じ |

## タグの後の修正(2026-12-06)

### ブックマークの編集パネルの「保存場所」のアイコン

- **崩れ**:`bookmark_icons_colorized.css`(同梱の `userChrome.css` で既定で有効)で、ブックマークの追加・編集パネルの「保存場所」の欄に、「ブックマークツールバー」「ブックマークメニュー」「他のブックマーク」を選んでも、いつも黄色いフォルダーのアイコンが出ていた。ドロップダウンの中の項目のアイコンは正しかった。150 の段の遡り実行で見つけ、手順書 6 章に書いただけで直していなかった。
- **原因**:モジュールは `#editBMPanel_folderMenuList[label="Bookmarks Toolbar"] .menulist-icon` のように、表示名と `.menulist-icon` で選んでいた。`.menulist-icon` はメニューリストの Shadow DOM の `image[part=icon]` に移っていて、どの言語でも当たらない。一方、同じモジュールの `.folder-icon { list-style-image: …folder-item.png !important }` がメニューリスト自身(`class="folder-icon"`)に当たり、Firefox の `#editBMPanel_folderMenuList[selectedGuid="toolbar_____"]` の `!important` に勝っていた。
- **直し**:表示名の代わりに、Firefox と同じ `selectedGuid` 属性(`toolbar_____`、`menu________`、`unfiled_____`)でメニューリスト自身に `list-style-image` を指定した。Shadow DOM の中のアイコンに継承される。表示名を使わないので、言語に依存しない。
- **確認**(Windows 11 実機、Firefox 151.0.4 en-US と ja):パネルを開いて「保存場所」を切り替え、Shadow DOM のアイコンの計算済みの `list-style-image` を測った。直す前は 3 つとも `folder-item.png`、直した後は `bookmarksToolbar.png`、`bookmarksMenu.png`、`unsortedBookmarks.png`。普通のフォルダーは前後とも `folder-item.png`。ドロップダウンの項目のアイコンは前後で同じ。画面でもアイコンが替わったことを確かめた。`node tools/syntaxcheck.js . master <修正>`:ルール数 40 → 40。
- このパネルは起動直後のウィンドウに無いので、固定の画面の比較と styleprobe には入らない。変えたのはメニューリストのセレクターだけ。
- この直しを入れた master にタグ `firefox-151-2026-12-06` を付け、151 のリリースをこのタグと ZIP に差し替えた。`firefox-151-2026-12-05` は動かしていない(同じ UTC の日付のタグが既にあったため、翌日の日付にした)。

### 「記録だけ」で残っていた崩れの修正(2026-12-06)

141〜151 の作業メモで、直さずに記録だけしていたものを洗い出し、すべて扱った。確認はどれも Windows 11 実機の Firefox 151.0.4 en-US で行い、140 にも影響しうるものは 140.0.4 en-US でも確かめた。

| 記録した段 | 内容 | 扱い |
| --- | --- | --- |
| 151 | 設定画面のカテゴリーの独自アイコンが出ない | 直した(下の 1) |
| 148 | 新しいタブページの暗い配色(`dark_appearance`)で検索欄が直らない | 直した(下の 2)。実際には検索欄だけでなく、ロゴの文字とショートカットの名前も暗い背景に暗い色で、140 の時点で崩れていた |
| 150 | `sidebar-bars` のタブの文字がグレースケールの描き方になる | 直した(下の 3) |
| 147 | about:addons の `.list > .addon` が何にも当たらない | 削除した。今の一覧は同じモジュールの `.addon.card` の規則が扱っている |
| 146 | タブのモジュールの `var(--toolbar-bgimage)`(Firefox にもう無い変数) | `none` にした。選択中のタブの計算済みの `background-image` は前から `none` で、色だけのテーマを入れた 140 と 151 で、変更の前後とも同じ |
| 141 | `[haspinnedtabs]:not([positionpinnedtabs])` を使うルール | 残す。140 では `#tabbrowser-tabs` に `haspinnedtabs` が付く(実機で確認)ので、140 の利用者にはまだ効いている |
| 151 | 設定画面のほかのページとサブダイアログ、プライベートウィンドウを撮っていない | 確認した(下の 4)。崩れはなかった |

1. **設定画面のカテゴリーのアイコン**(`preferences_alternative_appearance.css`、`_v2.css`)。アイコンは `moz-page-nav-button` の Shadow DOM の `<img class="page-nav-icon">`。`userContent.css` のルールは、セレクターの全体が Shadow DOM の中で完結していれば、中の要素にも当たる(同じモジュールの `button` の汎用ルールが中のボタンに当たっていたことで気づいた)。`img.page-nav-icon[src="…category-general.svg"]` のように `src` で選んで `content` で差し替え、カテゴリーのアイコンを `--icon-size: 32px` にした(150 までと同じ大きさ)。幅が 950px 以下でアイコンだけになるときは、ボタンの幅(`--button-size-icon`)を広げた。151 で、標準と v2、幅 900px の画面を撮って確かめた。
2. **新しいタブページの暗い配色**(`dark_appearance.css`、`dark_appearance_alternative_background.css`)。`:root` に `color-scheme: dark` とページの色の変数(`--newtab-background-color`、`--newtab-text-primary-color`、`--newtab-wordmark-color` など)を指定し、検索欄の色は `content-search-handoff-ui` の変数で指定した(変数は Shadow DOM の中に継承される)。151 と 140 で、ロゴの文字、検索欄、ショートカットの名前と「+」が読めることを確かめた。140 ではカスタマイズのパネルも暗い色になる。テスト用の `user.js` は新しいタブページを無効にしているので、確認のときだけ有効にした。そのとき、Marionette が既定で入れる設定(`browser.newtabpage.activity-stream.testing.shouldInitializeFeeds`)も戻す必要があった。
3. **`sidebar-bars` のタブの文字**(`addonbar_move_bookmarks_toolbar_to_bottom.css`)。原因は `#navigator-toolbox { z-index: 3 }` だった。150 から、これがタブとナビゲーションツールバーの文字をグレースケールにし、ツールバーの下の区切り線も隠していた(`position: fixed` のブックマークツールバーと `contain: paint` ではなかった)。この指定を消し、Firefox 自身の `z-index` に戻した。下に置いたブックマークツールバーは、`#browser` に空けた余白に表示され続ける。151 と 149 で、`sidebar-bars` の差はタブ・ナビゲーションツールバーの文字の描き方と区切り線だけになった。140 では、ページ内検索を上に出す `findbar_on_top` と併用したときだけ、検索バーの上の線が出なくなる。`findbar_on_top` を単独で使ったときと同じ見た目なので、そのままにした。
4. **確認だけしたもの**。設定画面の Home、Search、Privacy、Sync のページと、接続設定とフォントのサブダイアログを、150(150 のタグ)と 151(修正後)で撮って比べた。崩れやはみ出しはない(ページの横幅はどれも画面に収まる)。プライベートウィンドウでは、Firefox View ボタンが隠れ、Firefox もタブ列の前の区切り線(`::before`)を描かない。既定、`default_tabs_photon`、`tabs_below_navigation_toolbar`、`tabs_multiple_lines` のどれでも、区切り線が余計に出たり、タブがずれたりはしなかった。

`node tools/syntaxcheck.js . firefox-151-2026-12-06 <修正後>`:減ったのは、`z-index` の規則を消した `addonbar_move_bookmarks_toolbar_to_bottom.css` の 1 つだけ。

この修正を入れた master にタグ `firefox-151-2026-12-07` を付け、151 のリリースをこのタグと ZIP、書き直したリリースノートに差し替えた。前のタグは動かしていない(UTC ではまだ 2026-12-05 だったが、`-12-05` と `-12-06` は使用済みのため、次の日付にした)。

## 未観測の範囲

- 設定画面のサブダイアログとほかのページ、プライベートウィンドウは、タグの後に確認した(上の「タグの後の修正」の 4)。

## 手順への反映

(生データは `analysis/raw/firefox-151/`。`check-step.log` は 150 → 151 で回した `check-step.sh` の画面出力。`on-work/` は修正後の CSS と台帳で回し直した結果)

- 151 は、静的チェックでは見えにくい変更(区切り線が疑似要素に移った、`#searchInput` の `width: 100%` と CCSS の余白の組み合わせではみ出す)を、実機の画面と計算済みスタイルの比較で見つけた。styleprobe はブラウザーウィンドウだけを測るので、about: ページは画面の比較と、Marionette での個別の計測で補った。
