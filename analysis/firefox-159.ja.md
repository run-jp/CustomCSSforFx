# Firefox 158 → 159

手順書 `docs/agent-procedure.ja.md` で進めている。調査、修正、記録(5.6)まで。`master` への反映とタグ(5.7、5.8)は依頼を待つ。

A = Firefox 158 + `firefox-158-2026-12-09`(`e0116b1`)、B = Firefox 159 + 同じタグ、C = Firefox 159 + 修正後(`a36b625`)。撮影は作業フォルダーの `run-159`(A・B)と `run-159fix`(C)。

## 結論

- **崩れの一覧**(すべて修正済み。下の「パッチ」)
  1. **Nova 有効のアドレスバーの候補の一覧**:159 で変数が改名された(`--urlbarView-*` → `--urlbarview-*`、`--input-text-*` → `--input-*`。`--input-text-color` は改名されていない)。`--background-color-dimmed` / `-further` は消えた。生成した Nova のモジュールが古い名前を参照し、候補の一覧の値が無効になっていた。159 のツリーから作り直した。
  2. **Nova 有効の検索欄が角張り、虫眼鏡がプレースホルダーに重なる**(サイドバーのブックマーク検索、about:preferences、about:addons):1 と同じ原因(`--input-search-border-radius: var(--input-text-border-radius)` などが未定義の名前を参照)。作り直しで直った(実機:C の 3 画面とも Nova 無効の A と同じ丸みと虫眼鏡の位置)。
  3. **`nova_classic_appearance_extra.css` の `--urlbarView-icon-margin-start/end`**:新しい名前に書き換えた。古い名前は残さない(リリースは 159 だけを対象にする)。
  4. **`ac_popup_megabar_compact_results` の `--urlbarView-margin-block/inline`**:同上。
  5. **`ac_popup_megabar_title_and_url_two_lines` の `--urlbarView-second-line-indent`**:同上。
  6. **about:addons の拡張機能とテーマのカード**:159 でカードが `<div class="card addon">` から `<moz-card class="card addon">` になった。`moz-card` は内側の余白を Shadow DOM の中で `--card-padding` から付け、テーマの絵の後ろに `--card-gap-article` の間を空ける。ホストに付けたモジュールの余白は、それに足される。既定で有効の `addons_manager_alternative_appearance` で行が 55px → 85px になり、行の上下に空白ができる(r/FirefoxCSS の「拡張機能の一覧が空白の行になる」と同じ症状)。`addonlists_show_buttons_instead_of_menu_popup_more_compact_view` は高さ 18px の中に 16px の内側の余白が入り、文字が切れて空白の行に見える。CSS なしの 159(Firefox だけの変化)は 71px → 73px。
  7. **Nova が 159 で足した宣言**:タブグループの一覧の行のアイコン(`.tab-group-row-icon`)を、Nova では `content` で 22px のラベルの絵に差し替える。Nova 無効には `content` の値がないので生成で戻らない。`extra` で `content: normal` にした(実機:Nova 有効で 16px、Nova 無効と同じ大きさと位置)。絵柄そのもの(`tab-group-chicklet.svg` が中で Nova の絵に切り替わる)は、158 で記録した「アイコンの絵柄」と同じで戻せない。縦のタブのはみ出しの影の `mask-image` は `::part()` への指定で、利用者のスタイルの `::part()` では打ち消せない(10 で影の箱の中から戻した)。macOS の `--content-scrollbar-inset-*` は Windows に関係しない(生成ファイルが打ち消す)。
  8. **既定構成 A の画面全体のピンクの色かぶり**:撮影の揺れ。同じ版・同じタグで `default` を撮り直すと(`a2-en`)色かぶりはなく、最初の A とは画面全体が違う(ツールバーが壁紙の色を透かした色になっていた)。CSS の崩れではない。
  9. **`my-local-setup` の Nova 有効の候補の一覧**(行の高さ、履歴の印付きのアイコン、アドレスの色、一覧の幅、スクロールバー):原因はオプションではなく撮影ツール。オプションをすべて無効にするケース(`disable_all`。`bare` と `my-local-setup`)が `userChrome.css` の `nova_classic_appearance*.css` の読み込みまで外していた(Nova 有効と無効の比較が Nova そのものの差になる。158 の撮影の 91,666px も同じ)。`vislib.install_ccss` で Nova のモジュールを残すようにした。Nova のモジュールを有効にした `my-local-setup` は、候補の一覧の箱と計算済みスタイルが Nova 無効と同じ(違うのは位置を持たないファビコンの `inset` の計算値だけで、箱は同じ)。
  10. **生成した Nova のモジュールの `::part()` の規則**(9 の同じ型の洗い出し。2 の縦のタブの影と同じ型):利用者のスタイルは `::part()` を無視するので、生成した `::part()` の規則は何にも当たっていなかった。生成ツールが書かずにレポートに出すようにして作り直し(chrome 20 件、content 3 件)、項目ごとに扱いを決めた。
     - 縦のタブのはみ出しの影(Nova:`--toolbox-background-color` からの濃い影と両端の `mask-image`):影の箱(Shadow DOM の中の `spacer[part~="overflow-*-indicator"]`)で、グラデーションが読む変数を Nova 無効の影の色にし、`mask-image: none`。この箱に mask やこの変数を使うスクロールの箱はほかにない((a) に決定。別コミット)。
     - 検索モード切り替えの一覧の項目(Nova 無効は `::part(button)` でメニューの項目と同じ余白・角丸・外側の余白):生成ファイルが `panel-item` のトークンを Nova 無効の値に戻すので、Nova 有効では詰まった行(高さ 22px、角丸 0)になっていた(既定構成で見える崩れ)。中のボタンが読むトークンを、この一覧の項目にだけ同じ値で指定した。区切り線も、Nova は JS で組み方を変える(見出しの下の線がなく、検索エンジンと履歴などの間に線がある)ので、間の線を隠し、見出しの下に同じ位置で線を引いた。項目の文言(「This time search with:」「Search Settings」が Nova では「Search with:」「Settings」)は Firefox の文字列で CSS では変えられない。
     - サイドバーの「サイドバーをカスタマイズ」のグループの箱(Nova 無効は `moz-fieldset::part(inputs)` に背景と枠):サイドバーの文書の中の `fieldset > #inputs` に指定(この文書で `#inputs` を持つのは `moz-fieldset` だけ)。
     - サイドバーのカードの見出しの左右の余白(Nova は `::part(moz-card-heading-wrapper)` で 8px、Nova 無効は 12px、履歴の入れ子のカードは `--space-xsmall`):`moz-card` の外側で値を変数に入れて渡し、Shadow DOM の中の `#heading-wrapper` で読む。
     - Firefox View の「最近閉じたタブ」の空の表示(Nova 無効は `::part(image-container)` と `::part(main)` で 50px 内側、絵の幅 150px):同じ方法で、`userContent.css` に新しいモジュール `nova_classic_appearance_content_extra.css` を既定で有効にして足した(生成で戻せない差を書く `extra` のページ版。足すことは依頼者が決定)。絵そのもの(Nova は JS で別の絵を選ぶ)は戻せない。「同期タブ」の空の表示は、Nova の文言と絵(JS)で本文の幅が違うだけで、余白は同じ。
     - コンテナーの選択(`container-select`、about:preferences)の項目のアイコンの色、サイドバーの開いているタブのピン留めのボタン、Smart Window(`aiwindow`)の部品:部品の Shadow DOM の中だけで読み込む CSS。158 の決定(部品の Shadow DOM の中だけで使う CSS は当面戻さない)の対象。
     - 横のタブのはみ出しの影:Nova でも同じ規則で変わらない(生成ツールが同じ要素の規則として書き出していただけ)。
  11. **生成ツールの `not (-moz-pref(...))`**:括弧付きの否定を読めず、`@media not {` という壊れた条件を書いていた(about:firefoxview の 2 規則。どちらも `::part()` の規則で、10 で書かなくなった)。読めるように直した(ほかの出力は変わらない)。
  12. **生成ファイル以外のモジュールの `::part()` と `:host()`**(10 の同じ型):`top_toolbar_colors_tabs_on_top` と `_not_on_top` の `#tabbrowser-arrowscrollbox::part(scrollbutton-up/down)` は効いておらず、タブ列のスクロールボタンが Firefox の色(白い文字の上に灰色 `rgb(91, 91, 102)`)のままだった。Shadow DOM の中の `toolbarbutton:is([part~="scrollbutton-up"], [part~="scrollbutton-down"])` に書き換えた(実機:`fill` が文字の色 `rgb(249, 249, 250)` に。ほかのスクロールの箱のボタンは Firefox が既に `currentColor`)。`addonlists_show_buttons_instead_of_menu_popup` の `:host([badged]) button::after` は、同じ規則の別のセレクターが同じ要素に当たっていて、何にも当たらない部分を消しただけ。13 で書き方を変えた。
  13. **スクロールボタンの古いセレクター**(12 の同じ型):何にも当たらないスクロールボタンのセレクターが 6 モジュールにあった。159 の DOM には `.scrollbutton-up` / `-down` のクラスを持つ要素がない(id と `part` だけ)。ツールバーの中のスクロールの箱はタブ列と `#pinned-tabs-container` だけ。
     - `icons_white_icons`:タブ列のスクロールボタンが白くならず、Firefox の灰色 `rgb(91, 91, 102)` のままだった(実機)。Firefox はこのボタンの `fill` を `::part()` で `var(--toolbarbutton-icon-fill)` にする。Shadow DOM の中のボタンでこの変数を `var(--ccss-scrollbutton-fill, currentColor)` にし、タブ列の箱で `--ccss-scrollbutton-fill` を白にした。ほかの箱のボタンはこの変数を読まない(Firefox が `currentColor` で塗る)。フォールバックなしでは、変数のない箱で値が無効になり黒くなる(実機で確認)。
     - `top_toolbar_colors_tabs_on_top` / `_not_on_top`:12 の書き換え(`fill: currentColor` をすべての箱のボタンに)をこの方法に変え、テーマのないときだけ文字の色にした(元のセレクターの条件)。テーマ(Alpenglow)では Firefox の色のまま。`:root … #scrollbutton-up` と `arrowscrollbox > .scrollbutton-up` は消した。
     - `icons_colorized`(タブ列以外のツールバーのスクロールボタン。そこにスクロールの箱はない)、`buttons_on_bookmarks_toolbar_old_size_and_appearance` と `buttons_on_navbar_huge_48px_size`(アイコンの幅を戻す規則。戻す元の規則がメニューの Shadow DOM の中に届かない):消した。
     - 実機(タブ 45 枚):`icons_white_icons` で白(B は灰色)、`top_toolbar_colors_*` で文字の色(テーマなし)、両方で文字の色、テーマでは Firefox の色、メニューのスクロールボタンは B と同じ。寸法の 2 モジュールは B と同じ。
  14. **クラスとして使われない名前**(13 の同じ型。`deadcheck.py --kind` で全モジュールを洗い出し、実機の DOM で要素が 0 を確かめた):
     - `.tabs-newtab-button`(タブの 8 モジュール。`#tabs-newtab-button` と並べた `:is()` の中だけ):消した(詳細度は変わらない)。
     - `#tabbrowser-tabs > .tabbrowser-arrowscrollbox`(`classic_squared_tabs`、`_australized` の最小の高さ):消した。今の `#tabbrowser-arrowscrollbox` に書き換えると、縦のタブで Firefox の最小の高さ(タブ 3 枚分)を打ち消す。横では最小の高さは `auto` で要らない。
     - `.chevron`(`bookmarks_toolbar_multiple_lines` で隠し、`addonbar_move_bookmarks_toolbar_to_bottom` で表示に戻す):消した。複数段では Firefox が `#PlacesChevron` を折りたたむ(実機:`collapsed="true"`、ツールバー 66px、90 件)。
     - `.navigation`(`preferences_alternative_appearance_aero`):消した。about:preferences の左の一覧(`moz-page-nav#categories`)は透明で、後ろの `#preferences-stack` の色(`#edf6ff`)になる(実機で B と同じ)。
     - `:not(.file)`(識別ボックスの色と錠前のアイコンの 8 モジュール):`file` のクラスは 152 で消え、159 は file: のページでも錠前のアイコンが `secure`。常に真なので消した(実機:file: のページの色は B と同じ)。
     - `.unified-extensions-item-open-menu`(`overflow_menu_horizontal_remove_text`。オーバーフローメニューの拡張機能の項目のメニューボタン):規則ごと消した。159 では拡張機能のボタンをオーバーフローメニューに置けず(`addWidgetToArea` が拒む)、はみ出したボタンは拡張機能のパネル(`#overflowed-extensions-list`)に入る。
     - `nova_classic_appearance` の 6 名(`.PanelUI-tabitem-container` など)は、Firefox が `setAttribute("class", …)` や `classList: […]` で付けるクラス。ツールを直して出なくなった。
  15. **`searchbar_glassplus_indicator_hidden` の新しい検索バーの「+」の印**:Firefox は検索モード切り替えのボタンの内側の `span.button-background[part~="button"]` の `::after` に描く(`::part(button)::after`)。検索バーの切り替え(`.urlbar[sap-name="searchbar"] .searchmode-switcher[addengines]`)で `--ccss-glassplus-indicator-visibility: hidden` を渡し、内側の `::after` の `visibility` をこの変数(フォールバックは `inherit`)にした。実機:検索バーの「+」は `hidden`、アドレスバーの切り替えの「+」、`#ai-action-button` の矢印、ほかの 20 個の `moz-button` の `::after` は B と同じ。Smart Window の部品の `::after`(`.sw-prompt-button`)も `visibility` を指定していないので、フォールバックで変わらない。
- **ツール(2)**:`deadcheck.py` は名前がツリーのどこかにあれば「ある」と数えるので、id と `part` にだけある `scrollbutton-up` をクラスとして見逃した。`--kind` を足し、クラスとして使われていない名前の `.クラス` を出すようにした(`prune_dead.py` は `class <名前>` で id を残してクラスだけ消す)。Shadow DOM の外から中を指すセレクターは静的には分からないので、`selector_check.js` が実機のウィンドウの Shadow DOM で調べて `shadow-cross` に出すようにした(修正前のコミットで `top_toolbar_colors_*` の 4 件、修正後 0 件)。手順書 5.4、5.5 と付録に規則を足した。
- **ツール**:`tools/undefvarcheck.py` が、生成した Nova のモジュールの古い名前の宣言を定義に数え、未定義の参照を見逃していた。生成ファイルの宣言を数えないようにした(古いファイルで 13 件 → 26 件。`ac_popup_megabar_title_and_url_two_lines` と `extra` の参照も出る)。手順書 5.5 に規則を足した。
- **Nova の設定**:159 の `firefox.js` は `pref("browser.nova.enabled", true)` でロックなし。159 のソースに Nova 無効の分岐(`@media not -moz-pref("browser.nova.enabled")`)が 81 か所残る。Nova 無効の撮影(`--pref browser.nova.enabled=false`)も撮れた。162 のロックは既知。

## パッチ

| # | 内容 | ファイル | コミット |
| --- | --- | --- | --- |
| 1 | Nova のモジュールを 159 のツリーから作り直す(崩れ 1・2) | `nova_classic_appearance`、`_content` | `b029226` |
| 2 | 候補の行のモジュールを改名された `--urlbarview-*` に(崩れ 3〜5。対応表 `tools/maps/fx159-vars.txt`、`f16d6cc`) | `nova_classic_appearance_extra`、`ac_popup_megabar_compact_results`、`ac_popup_megabar_title_and_url_two_lines` | `bd12462` |
| 3 | タブグループの行のアイコンを Nova 無効と同じ大きさに(崩れ 7) | `nova_classic_appearance_extra` | `6b50ffe` |
| 5 | 縦のタブのはみ出しの影を Nova 無効と同じに(崩れ 10。(a) に決定、別コミット) | `nova_classic_appearance_extra` | `d768510` |
| 6 | 生成した Nova のモジュールから `::part()` の規則を除いて作り直す(崩れ 10・11。ツール `5d9ab37`) | `nova_classic_appearance`、`_content` | `960da1d` |
| 7 | 検索モード切り替えの一覧の項目、サイドバーのカスタマイズの箱、カードの見出しの余白(崩れ 10) | `nova_classic_appearance_extra` | `7d6247f` |
| 8 | 検索モード切り替えの一覧の区切り線(崩れ 10) | `nova_classic_appearance_extra` | `52e4ba2` |
| 9 | Firefox View の「最近閉じたタブ」の空の表示の余白(崩れ 10)。新しいモジュールと `userContent.css` の読み込み | `nova_classic_appearance_content_extra`、`userContent.css` | `10ed76b` |
| 10 | タブ列のスクロールボタンの色の `::part()` を Shadow DOM の中のセレクターに、about:addons の `:host()` を削除(崩れ 12) | `top_toolbar_colors_tabs_on_top`、`_not_on_top`、`addonlists_show_buttons_instead_of_menu_popup` | `99a1f03` |
| 11 | タブ列のスクロールボタンの色を変数で渡す、何にも当たらないスクロールボタンのセレクターを消す(崩れ 13) | `icons_white_icons`、`icons_colorized`、`top_toolbar_colors_tabs_on_top`、`_not_on_top`、`buttons_on_bookmarks_toolbar_old_size_and_appearance`、`buttons_on_navbar_huge_48px_size` | `139a32d` |
| 12 | クラスとして使われない名前の規則を消す(崩れ 14) | タブの 8 モジュール、識別ボックスの 8 モジュール、`bookmarks_toolbar_multiple_lines`、`addonbar_move_bookmarks_toolbar_to_bottom`、`preferences_alternative_appearance_aero`、`overflow_menu_horizontal_remove_text` | `0669048`、`b8f7342` |
| 13 | 新しい検索バーの「+」の印を変数で隠す(崩れ 15) | `searchbar_glassplus_indicator_hidden` | `085419a` |
| 4 | about:addons のカードの余白を `moz-card` の内側から外側に戻す:`--card-padding: 0`、`--card-gap-article: 0`、`box-sizing: content-box`、158 の `.card` と同じ `padding: calc(var(--space-large) - 1px)`(展開時は下を 0)。`:where()` で詳細度を 0 にし、各モジュールの余白の指定を前と同じに効かせる(崩れ 6) | `addons_manager_alternative_appearance`、`addonlists_compact`(`_more_compact` が読み込む)、`addonlists_show_buttons_instead_of_menu_popup_compact_view`、`_more_compact_view` | `a36b625` |

## 実機確認

| 確認 | 結果 |
| --- | --- |
| 撮影 B → C(全 15 構成、en・ja) | 差は候補の一覧(0.7%、`urlbar` 構成 4.7%。Nova 無効の見た目に戻った)、検索欄(サイドバー、about:preferences、about:addons)だけ。ほかの画面は同じ |
| 撮影 A → C と A → B の差の画面 | 同じ画面の組。C で大きくなった差はない。差の大部分は Firefox 側の about:license のページの作り直し(調査のセッションで確認済み)。C にだけ出たのは `tabs-compact` の `securepage` の 63px(ファビコンの揺れ) |
| Nova 無効(`browser.nova.enabled=false`)B → C、A → C | 差は候補の一覧だけ(左右に約 2px。既定で有効の `ac_popup_megabar_compact_results` の `--urlbarview-margin-inline: 0` が再び効いた分で、158 + 前回のタグと同じ。`urlrows.py` で差 0)と、検索エンジンのアイコンの読み込みの揺れ |
| Nova 無効 → 有効(C) | 候補の一覧の差は B の 16,362px → 2,827px(ほかの画面と同じ 2,000px 前後の揺れ)。`urlbar` 構成 48,555 → 2,370px。about:addons の差は Nova だけの案内カード(決定どおり残す)。`my-local-setup` の候補の一覧の差は撮影ツールの原因(結論 9。2 回目の確認で解消) |
| 設定を有効にした撮影(`sidebar.updatedBookmarks.enabled`)B → C(en)、C(ja) | 撮影は成功。差は B → C と同じ型(検索欄)と about:addons の文字の揺れ |
| `scene.py suite`(B → C) | 11 測定すべて同じ |
| `menu_sweep.py`(C、en・ja) | `out of line: 0` |
| `urlrows.py`(`ac_popup_megabar_title_and_url_two_lines`、`ac_popup_megabar_compact_results`) | Nova 無効と有効(C)、158 + 前回のタグ(Nova 無効)と C(Nova 無効)のどちらも差 0 |
| `selector_check.js`(C) | 0 件 |
| `styleprobe.py`(`default`、B → C) | 710 識別子、要素 352 組で差 0 |
| about:addons のカード(拡張機能 3 個とテーマ 4 個、7 構成、158 と C の寸法) | 6 構成(既定、`addonlists_compact`、`_more_compact`、`addonlists_show_buttons_instead_of_menu_popup`、`_compact_view`、`_more_compact_view`)でカードの高さ・幅、名前・アイコン・テーマの絵の位置が 158 と同じ。モジュールなし(`addons_manager_alternative_appearance` を無効)は Firefox 側の変化(71 → 73px、テーマのカード 146 → 140px)で、修正の前後で同じ |
| タブグループの一覧(アプリメニューの「タブグループ」) | Nova 有効の B は 22px の絵、C は 16px で Nova 無効と同じ位置と色 |
| 静的チェック | `check-step.sh` 完走(`.work/out/firefox-159-fix`)。`oldvars.py` 0、`undefvarcheck.py` 0、`deadcheck.py` で 159 で増えた名前 0、`private_window_guard.py --check` 0、`syntaxcheck.js` 9 ファイルで規則の減少なし |

### 2 回目の修正(`4c82ae8`〜`10ed76b`)の確認

撮影は作業フォルダーの `run-159fix2`(C2 = 159 + `10ed76b`)。

| 確認 | 結果 |
| --- | --- |
| 候補の一覧(`my-local-setup`、Nova のモジュールを有効にして Nova 無効と有効) | 箱と計算済みスタイルが同じ(位置を持たないファビコンの `inset` の計算値だけ違う) |
| 縦のタブのはみ出しの影(タブ 40 枚、途中までスクロール) | C2 の Nova 有効は Nova 無効と背景の計算値が同じ、`mask-image: none`。画像の差はタブのファビコンの絵柄だけ(158 で記録)。未修正(`5c8efa6`)は上下に濃い影 |
| 検索モード切り替えの一覧 | C2 の Nova 有効は項目の余白・角丸・外側の余白、区切り線の位置、各項目の位置が Nova 無効と同じ(画像の差は Firefox の文言 2 つ)。未修正は項目が 22px に詰まり角丸 0 |
| サイドバーのカスタマイズの箱、履歴のカードの見出し | C2 の Nova 有効は背景・枠と見出しの余白(12px)が Nova 無効と同じ。未修正は背景・枠なし、余白 8px |
| Firefox View の空の表示(最近閉じたタブ、同期タブ) | 最近閉じたタブの絵の余白・幅、本文の余白が Nova 無効と同じ(未修正は 0、幅 250px)。絵と文言は Nova のもの。同期タブは余白が同じで、本文の幅の違いは Nova の文言と絵 |
| 撮影 C → C2(全 15 構成、en・ja、Nova 無効 en) | 差は `bare` と `my-local-setup`(撮影ツールの修正で Nova のモジュールが有効になった分)、about:addons の文字の揺れ、`tabs-compact` の `securepage` のファビコン(63px)だけ。Nova 無効の差は about:license のページの描画の揺れ(下部とスクロールバー、見た目は同じ)と about:addons の文字の揺れだけ |
| Nova 無効 → 有効(C2) | `bare` と `my-local-setup` も、ほかのケースと同じ 1,000〜3,000px 程度(ファビコンの絵柄、ページの描画の揺れ)。about:addons は Nova だけの案内カード(決定どおり)。ブックマークのサブメニューのアイコンの列(3,624px)は C と同じ(絵柄) |
| B → C2 | 前回の B → C と同じ画面の組に、`bare` と `my-local-setup` の撮影ツールの修正の分が加わっただけ |
| 設定を有効にした撮影(B → C2 en、C → C2 ja) | 撮影は成功。型は上と同じ |
| `scene.py suite`(C → C2) | 11 測定すべて同じ |
| `menu_sweep.py`(C2、en・ja) | `out of line: 0` |
| `selector_check.js`(C2) | 0 件 |
| `styleprobe.py`(`default`、B → C2) | 710 識別子、352 組で差 0(B にない識別子 5 個は、新しい規則の識別子) |

| タブ列のスクロールボタン(`top_toolbar_colors_tabs_on_top`、タブ 40 枚) | `99a1f03` で `fill` が文字の色、`10ed76b` は Firefox の灰色 |
| 静的チェック(`10ed76b`、`99a1f03`) | `check-step.sh` 完走(`.work/out/firefox-159-fix2`)。`oldvars.py` 0、`undefvarcheck.py` 0、`deadcheck.py` で 159 で増えた名前 0(158 の一覧の部分集合)、`private_window_guard.py --check` 0、`syntaxcheck.js` 13 ファイルで規則の減少なし(新しいファイル `nova_classic_appearance_content_extra.css` は Firefox View の計測で効くことを確認)、`selector_check.js` 0(`99a1f03`、変更したオプションを有効にして) |

同じ型の洗い出し(2 回目):`samepattern.py firefox-158-2026-12-09..10ed76b` の「消えた名前」は、`::part()` の規則を除いた分(`#tabbrowser-arrowscrollbox`、`--identity-icon-color` など、ほかのモジュールに正しく残る名前)だけ。`::part(` と `:host` を全モジュールで探し、崩れ 12 を直した。

同じ型の洗い出し:`samepattern.py firefox-158-2026-12-09..a36b625` の「消えた名前」は、生成ファイルにだけ残る 159 にもある名前(`#searchbar`、`--chrome-box-shadow` など)と、どこにも残らない古い名前だけ。`.card` を使うモジュールは about:addons の 8 個と `aboutnewtab/dark_appearance`。新しいタブページの `.card` は 159 でも `div` のままで影響なし。about:addons のカードに余白・高さを付けるのは修正した 4 ファイル(と読み込む側)だけ。Nova だけの `content` の宣言で 159 に増えたのは `.tab-group-row-icon` だけ。改名表は、新しい名前が 159 のツリーにあることを全行で確かめた(`--input-text-color` を誤って入れていたのを `oldvars.py` で見つけて外した)。

### 3 回目の修正(`139a32d`〜`085419a`)の確認

撮影は作業フォルダーの `run-159fix3`(C3 = 159 + `085419a`)。

| 確認 | 結果 |
| --- | --- |
| タブ列のスクロールボタン(タブ 45 枚) | `icons_white_icons` は B で灰色(rgb(91,91,102))、C3 で白。`top_toolbar_colors_tabs_on_top`/`_not_on_top` は C3 で文字の色。Alpenglow(`lwtheme`)では `top_toolbar` が Firefox の色、`icons_white_icons` と重ねると白。メニューの上下のボタンと大きさを変えるモジュールは B と同じ |
| クラスとして使われない名前(`.chevron`、`.file`、`.navigation` など) | 実機の DOM に該当クラスの要素は 0。外した規則のモジュールは B と C3 で見た目が同じ(複数行のブックマークツールバーのシェブロンは畳まれたまま、`file:` のページの鍵の色、aero の設定ページの背景) |
| 新しい検索バーの「+」の印 | C3 で検索バーの切り替えボタンの「+」が `visibility: hidden`。アドレスバーの切り替えボタンの「+」、Smart Window のボタンの `::after`、ほかの `moz-button` 20 個は B と同じ |
| 撮影 C2 → C3(全 15 構成、en・ja、Nova 無効 en、設定を有効にした ja) | 差は about:addons の文字のアンチエイリアス(同じリビジョンでも出る揺れ)と、Nova 無効の `tabs-multirow` の `securepage` の読み込み中のタブのファビコン(63px)だけ。設定を有効にした ja は差なし |
| B → C3、Nova 無効 → 有効(C3) | 型は C2 と同じ |
| `scene.py suite`(C2 → C3) | 11 測定すべて同じ |
| `menu_sweep.py`(C3、en・ja) | `out of line: 0` |
| `selector_check.js`(C3) | `selector-check: 0`、`shadow-cross: 0` |
| `styleprobe.py`(`default`、B → C3) | 702 識別子、352 組で差 0。B だけの識別子 8 個は外した名前、C3 だけの 6 個は新しい規則と書き換えた規則の識別子 |
| 静的チェック(`085419a`) | `check-step.sh` 完走(`.work/out/firefox-159-fix3`)。`oldvars.py` 0、`undefvarcheck.py` 0、`deadcheck.py --markup` で 159 で増えた名前 0(158 の一覧の部分集合)、`deadcheck.py --kind` 0、`private_window_guard.py --check` 0、`syntaxcheck.js` で規則が減ったのは規則を消した 5 ファイルだけ |

同じ型の洗い出し(3 回目):`samepattern.py firefox-158-2026-12-09..085419a` で残る `#scrollbutton-up`/`-down`(`classic_squared_tabs`、`default_tabs_photon`、`popup_menupopup_with_scrollbars` など)は、影の木の中で完結する id の規則か、影の木の中の `link` からの兄弟の結合子で、影の木の境界をまたがない(`shadow-cross` 0)。`.scrollbutton-*` のクラスと境界をまたぐ規則は全モジュールで 0 件。

### 外部の報告(7 章)

| 確認先 | 結果 |
| --- | --- |
| `Aris-t2/CustomCSSforFx` の Issues と Discussions | 158 の照合のあとに新しい投稿・更新なし(最新は Issue `Aris-t2/CustomCSSforFx#797`、Discussion `Aris-t2/CustomCSSforFx#790`。どちらも 158 の照合で確認済み) |
| この fork の Discussions | 投稿なし |
| `r/FirefoxCSS`(`CustomCSSforFx` で検索、新しい順、2026-12-09 に Edge で読んだ) | 159 の期間の投稿は「CSS adjustments needed after Firefox 159 update」(`https://www.reddit.com/r/FirefoxCSS/comments/1xldo4k/`)の 1 件。「making firefox 160 look like firefox 29」は 160 の期間、ほかは 157 以前の期間で照合済み |
| 同上の投稿の本文 | Windows 10、about:addons の見た目のモジュールを有効にして、159 で拡張機能の一覧が空白の行になる(行を押すと詳細は開く。`userContent.css` を外すと Firefox の見た目)。崩れ 6 と同じで、修正済み(`addons_manager_alternative_appearance` と `addonlists_compact` 系の 6 構成を実機で 158 と同じ寸法に) |
| 同上のコメント(12 件。折りたたまれた返信と「このスレッドを続行」の先も読んだ) | ESR 153 を勧める話と ESR の入れ方・プロファイルの互換性(投稿者は 153.6.0esr で CSS が正しく見えたと報告。ESR は 161 まで扱わない)、MrOtherGuy の `compact_addons_manager.css` の紹介と、それを `addonlists_compact` の代わりに読み込んだ投稿者の結果、別の CSS の gist。CCSS の別の崩れや再現条件の情報はない |
| 関連の投稿(r/firefox「Firefox 162 locks the Nova pref on December 8」) | 162 で Nova の設定がロックされる話。既知(結論の「Nova の設定」) |

## 未確認・判断待ち

なし。

## 作業時間

修正のセッション:2026-12-09 13:37〜15:20(UTC)、約 1 時間 45 分(うち撮影と測定 約 1 時間)。
修正のセッションの続き(`my-local-setup` の差、`::part()` の規則):2026-12-09 15:21〜16:55(UTC)。
修正のセッションの続き(スクロールボタン、クラスとして使われない名前、「+」の印):2026-12-09 16:56〜19:15(UTC)、約 2 時間 20 分、うち撮影と静的チェック 約 1 時間 5 分。

## 機械チェックの仕分け

初回は `.work/out/firefox-159`(158 のタグの CSS)、修正後は `on-work/`(`085419a` の CSS。1・2 回目の修正後の実行 `firefox-159-fix`、`-fix2` の項目はこの部分集合)。どちらも生データを `analysis/raw/firefox-159/` に写した。

| 項目 | 出どころ | 扱い | メモ |
| --- | --- | --- | --- |
| `--background-color-dimmed` | checks:gone | パッチ | 159 で消えた。生成した Nova のモジュールが参照していた。パッチ 1 で作り直し、修正後の実行には出ない |
| `--input-text-border-radius` | checks:gone | パッチ | `--input-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--input-text-icon-size` | checks:gone | パッチ | `--input-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-favicon-margin-end` | checks:gone | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-favicon-margin-start` | checks:gone | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-icon-margin-end` | checks:gone | パッチ | `--urlbarview-*` に改名。生成ファイル(パッチ 1)と `nova_classic_appearance_extra`(パッチ 2)。修正後の実行には出ない |
| `--urlbarView-icon-margin-start` | checks:gone | パッチ | `--urlbarview-*` に改名。生成ファイル(パッチ 1)と `nova_classic_appearance_extra`(パッチ 2)。修正後の実行には出ない |
| `--urlbarView-labeled-row-label-top` | checks:gone | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-labeled-row-margin-top` | checks:gone | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-labeled-tip-margin-top-extra` | checks:gone | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-margin-inline` | checks:gone | パッチ | `--urlbarview-*` に改名。`ac_popup_megabar_compact_results` をパッチ 2 で書き換え、修正後の実行には出ない |
| `--urlbarView-padding` | checks:gone | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-result-button-background-opacity` | checks:gone | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-result-button-selected-background-color` | checks:gone | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-result-button-selected-color` | checks:gone | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-row-gutter` | checks:gone | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-row-padding-inline` | checks:gone | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-small-font-size` | checks:gone | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--background-color-dimmed` | checks:vardef | パッチ | 159 で消えた。生成した Nova のモジュールが参照していた。パッチ 1 で作り直し、修正後の実行には出ない |
| `--input-text-border-radius` | checks:vardef | パッチ | `--input-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--input-text-icon-size` | checks:vardef | パッチ | `--input-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-favicon-margin-end` | checks:vardef | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-favicon-margin-start` | checks:vardef | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-icon-margin-end` | checks:vardef | パッチ | `--urlbarview-*` に改名。生成ファイル(パッチ 1)と `nova_classic_appearance_extra`(パッチ 2)。修正後の実行には出ない |
| `--urlbarView-icon-margin-start` | checks:vardef | パッチ | `--urlbarview-*` に改名。生成ファイル(パッチ 1)と `nova_classic_appearance_extra`(パッチ 2)。修正後の実行には出ない |
| `--urlbarView-labeled-row-label-top` | checks:vardef | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-labeled-row-margin-top` | checks:vardef | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-labeled-tip-margin-top-extra` | checks:vardef | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-margin-inline` | checks:vardef | パッチ | `--urlbarview-*` に改名。`ac_popup_megabar_compact_results` をパッチ 2 で書き換え、修正後の実行には出ない |
| `--urlbarView-padding` | checks:vardef | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-result-button-background-opacity` | checks:vardef | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-result-button-selected-background-color` | checks:vardef | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-result-button-selected-color` | checks:vardef | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-row-gutter` | checks:vardef | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-row-padding-inline` | checks:vardef | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-small-font-size` | checks:vardef | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--background-color-dimmed-further` | checks:varuse | パッチ | 159 で消えた。生成した Nova のモジュールが参照していた。パッチ 1 で作り直し、修正後の実行には出ない |
| `--input-text-background-color` | checks:varuse | パッチ | `--input-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--input-text-background-color-disabled` | checks:varuse | パッチ | `--input-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-margin-block` | checks:varuse | パッチ | `--urlbarview-*` に改名。`ac_popup_megabar_compact_results` をパッチ 2 で書き換え、修正後の実行には出ない |
| `--urlbarView-margin-inline` | checks:varuse | パッチ | `--urlbarview-*` に改名。`ac_popup_megabar_compact_results` をパッチ 2 で書き換え、修正後の実行には出ない |
| `--urlbarView-result-button-hover-background-color` | checks:varuse | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-result-button-hover-color` | checks:varuse | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--button-background-color-ghost-active` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-background-color-ghost-hover` | vardiff:borrowed | 影響なし | 158 と同じ。`tab_audio_icon` のホバーの色は Firefox から借りる(意図)。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--button-background-color-menu` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--focus-outline` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--input-text-border-radius` | vardiff:borrowed | パッチ | `--input-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--input-text-icon-size` | vardiff:borrowed | パッチ | `--input-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--tab-border-radius` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--tab-dragover-outline-color` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--uei-button-bgcolor` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--urlbarView-labeled-row-label-top` | vardiff:borrowed | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-labeled-row-margin-top` | vardiff:borrowed | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-labeled-tip-margin-top-extra` | vardiff:borrowed | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-padding` | vardiff:borrowed | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-result-button-background-opacity` | vardiff:borrowed | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-result-button-selected-background-color` | vardiff:borrowed | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-result-button-selected-color` | vardiff:borrowed | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-row-padding-inline` | vardiff:borrowed | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-small-font-size` | vardiff:borrowed | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--button-border-color-active` | vardiff:borrowed | 影響なし | 新しい文脈(Nova の新しい部品・ページ、ハイコントラスト)の値だけ。生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-border-color-hover` | vardiff:borrowed | 影響なし | 新しい文脈(Nova の新しい部品・ページ、ハイコントラスト)の値だけ。生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--input-border-color` | vardiff:borrowed | 影響なし | 新しい文脈(Nova の新しい部品・ページ、ハイコントラスト)の値だけ。生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--tab-group-label-height` | vardiff:borrowed | 影響なし | 新しい文脈(Nova の新しい部品・ページ、ハイコントラスト)の値だけ。生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--toolbarbutton-icon-size` | vardiff:borrowed | 影響なし | 新しい文脈(Nova の新しい部品・ページ、ハイコントラスト)の値だけ。生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--urlbar-box-text-color` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--background-color-box` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--background-color-canvas` | vardiff:overridden | 影響なし | `addons_manager_alternative_appearance`、`addons_manager_alternative_appearance_aero` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--background-color-dimmed` | vardiff:overridden | パッチ | 159 で消えた。生成した Nova のモジュールが参照していた。パッチ 1 で作り直し、修正後の実行には出ない |
| `--background-color-dimmed-further` | vardiff:overridden | パッチ | 159 で消えた。生成した Nova のモジュールが参照していた。パッチ 1 で作り直し、修正後の実行には出ない |
| `--button-background-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-background-color-ghost` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-background-color-ghost-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-background-color-hover` | vardiff:overridden | 影響なし | `addons_manager_alternative_appearance` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--button-background-color-menu-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-background-color-menu-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-background-color-muted-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-background-color-muted-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-background-color-muted-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-background-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-text-color-ghost` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--chrome-box-shadow` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--chrome-content-separator-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--content-search-handoff-ui-background-color` | vardiff:overridden | 影響なし | `dark_appearance` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--focus-outline-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--input-color-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--input-color-background-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--input-color-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--input-search-border-radius` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--input-search-icon-size` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--input-text-background-color` | vardiff:overridden | パッチ | `--input-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--input-text-background-color-disabled` | vardiff:overridden | パッチ | `--input-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--link-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--link-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--link-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--message-bar-background-color` | vardiff:overridden | 影響なし | `addons_manager_alternative_appearance` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--message-bar-background-color-critical` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--message-bar-background-color-success` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--message-bar-background-color-warning` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--newtab-background-card` | vardiff:overridden | 影響なし | `dark_appearance` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--newtab-background-color-secondary` | vardiff:overridden | 影響なし | `dark_appearance`、`dark_appearance_alternative_background` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--page-nav-button-background-color` | vardiff:overridden | 影響なし | `preferences_alternative_appearance`、`preferences_alternative_appearance_v2` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--page-nav-button-background-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--page-nav-button-background-color-hover` | vardiff:overridden | 影響なし | `addons_manager_alternative_appearance`、`preferences_alternative_appearance`、`preferences_alternative_appearance_v2` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--page-nav-button-background-color-selected` | vardiff:overridden | 影響なし | `addons_manager_alternative_appearance`、`preferences_alternative_appearance`、`preferences_alternative_appearance_v2` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--page-nav-button-border-radius` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--panel-background-color` | vardiff:overridden | 影響なし | `popup_menus_menu_background` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--panel-banner-item-active-bgcolor` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--panel-banner-item-hover-bgcolor` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--panel-item-button-border-radius` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--panel-item-button-padding-inline-start` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--tab-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--tab-background-color-selected` | vardiff:overridden | 影響なし | `classic_squared_tabs`、`classic_squared_tabs_australized`、`default_tabs_photon`、`default_tabs_photon_alt` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--toolbar-field-background-color-focus` | vardiff:overridden | 影響なし | `urlbar_background_old_colors`、`urlbar_background_old_colors_lwtheme` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--toolbar-field-border-color` | vardiff:overridden | 影響なし | `urlbar_background_old_colors`、`urlbar_background_old_colors_lwtheme` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--toolbar-field-border-color-focus` | vardiff:overridden | 影響なし | `urlbar_background_old_colors`、`urlbar_background_old_colors_lwtheme` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--toolbarbutton-background-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--toolbarbutton-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--toolbarbutton-border-radius` | vardiff:overridden | 影響なし | `custom_backforward_connected`、`custom_backforward_connected_to_location_bar` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--toolbarbutton-icon-fill-attention-text` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--toolbarbutton-icon-fill-attention-text-dark` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--toolbarbutton-icon-fill-attention-text-light` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--uei-button-active-bgcolor` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--uei-button-hover-bgcolor` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--urlbar-background-border-focused` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--urlbar-background-border-radius` | vardiff:overridden | 影響なし | `urlbar_border_roundness` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--urlbar-background-border-top-radius-open` | vardiff:overridden | 影響なし | `megabar_disable_openviewonfocus` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--urlbar-background-box-shadow-open` | vardiff:overridden | 影響なし | `megabar_disable_openviewonfocus` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--urlbar-border-radius` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--urlbar-box-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--urlbar-box-background-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--urlbar-box-background-color-focus` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--urlbar-box-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--urlbar-inner-border-radius` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--urlbar-input-container-outline-open-focused` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--urlbarView-favicon-margin-end` | vardiff:overridden | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-favicon-margin-start` | vardiff:overridden | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-icon-margin-end` | vardiff:overridden | パッチ | `--urlbarview-*` に改名。生成ファイル(パッチ 1)と `nova_classic_appearance_extra`(パッチ 2)。修正後の実行には出ない |
| `--urlbarView-icon-margin-start` | vardiff:overridden | パッチ | `--urlbarview-*` に改名。生成ファイル(パッチ 1)と `nova_classic_appearance_extra`(パッチ 2)。修正後の実行には出ない |
| `--urlbarView-margin-block` | vardiff:overridden | パッチ | `--urlbarview-*` に改名。`ac_popup_megabar_compact_results` をパッチ 2 で書き換え、修正後の実行には出ない |
| `--urlbarView-margin-inline` | vardiff:overridden | パッチ | `--urlbarview-*` に改名。`ac_popup_megabar_compact_results` をパッチ 2 で書き換え、修正後の実行には出ない |
| `--urlbarView-result-button-hover-background-color` | vardiff:overridden | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-result-button-hover-color` | vardiff:overridden | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarView-row-gutter` | vardiff:overridden | パッチ | `--urlbarview-*` に改名。パッチ 1 で作り直し、修正後の実行には出ない |
| `--urlbarview-action-button-background-color` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-action-button-background-color-hover` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-background-color-hover` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-background-color-selected` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-border-radius` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-text-color-action` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-text-color-selected` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--button-background-color-muted` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-border` | vardiff:overridden | 影響なし | 新しい文脈(Nova の新しい部品・ページ、ハイコントラスト)の値だけ。`addonlists_show_buttons_instead_of_menu_popup` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--button-border-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-border-radius` | vardiff:overridden | 影響なし | 新しい文脈(Nova の新しい部品・ページ、ハイコントラスト)の値だけ。`addonlists_show_buttons_instead_of_menu_popup`、`tab_audio_icon` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--button-text-color-muted` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-text-color-muted-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-text-color-muted-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--button-text-color-muted-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--page-nav-button-text-color-selected` | vardiff:overridden | 影響なし | 新しい文脈(Nova の新しい部品・ページ、ハイコントラスト)の値だけ。`addons_manager_alternative_appearance`、`preferences_alternative_appearance`、`preferences_alternative_appearance_v2` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--panel-border-radius` | vardiff:overridden | 影響なし | 新しい文脈(Nova の新しい部品・ページ、ハイコントラスト)の値だけ。`popup_compact_menus_squared` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--panel-menuitem-border-radius` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--promo-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--tab-group-label-container-size` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--tab-group-label-size` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--tab-margin-inline-inner` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--tab-min-height` | vardiff:overridden | 影響なし | 新しい文脈(Nova の新しい部品・ページ、ハイコントラスト)の値だけ。`classic_squared_tabs`、`classic_squared_tabs_australized`、`default_tabs_photon`、`default_tabs_reduce_height`、`general_variables` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--toggle-dot-background-color-on-pressed` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--toolbarbutton-padding-inner` | vardiff:overridden | 影響なし | 新しい文脈(Nova の新しい部品・ページ、ハイコントラスト)の値だけ。`buttons_on_navbar_more_compact_mode`、`classic_button_padding` も自分の値を入れ、Firefox 側の変化(Nova の値)は上書きされる。撮影 B → C3(15 構成、en・ja)で該当の画面に差なし。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効(C3)で同じ |
| `--urlbar-box-text-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--urlbar-box-text-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `browser.theme.native-theme` | ledger:unresolved | 誤検出 | 158 と同じ。既定値がない |
| `#sidebar-header` | pref:sidebar.updatedBookmarks.enabled:jshidden | 影響なし | 158 と同じ分岐(正式版では無効、台帳)。設定を有効にした撮影(B → C、C2、C3)は検索欄の型の差(結論 2)だけ |
| `--toolbarbutton-icon-fill-attention-text-dark` | checks:vardef | 影響なし | 159 は Firefox の定義を Nova 無効の分岐だけに移した。生成したモジュールは Nova 有効のとき同じ `:root[lwtheme]` に自分で定義して使う |
| `--toolbarbutton-icon-fill-attention-text-light` | checks:vardef | 影響なし | 159 は Firefox の定義を Nova 無効の分岐だけに移した。生成したモジュールは Nova 有効のとき同じ `:root[lwtheme]` に自分で定義して使う |
| `--input-border-radius` | vardiff:borrowed | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--input-icon-size` | vardiff:borrowed | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbar-box-text-color-focus` | vardiff:borrowed | 影響なし | 新しい文脈(Nova の新しい部品・ページ、ハイコントラスト)の値だけ。生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--urlbarview-labeled-row-label-top` | vardiff:borrowed | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-labeled-row-margin-top` | vardiff:borrowed | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-labeled-tip-margin-top-extra` | vardiff:borrowed | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-padding` | vardiff:borrowed | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-result-button-background-opacity` | vardiff:borrowed | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-result-button-selected-background-color` | vardiff:borrowed | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-result-button-selected-color` | vardiff:borrowed | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-row-padding-inline` | vardiff:borrowed | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-small-font-size` | vardiff:borrowed | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-text-color-hover` | vardiff:borrowed | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--content-scrollbar-inset-block` | vardiff:overridden | 影響なし | macOS だけの値。生成ファイルが打ち消すだけで Windows に関係しない |
| `--content-scrollbar-inset-inline-end` | vardiff:overridden | 影響なし | macOS だけの値。生成ファイルが打ち消すだけで Windows に関係しない |
| `--content-scrollbar-inset-inline-start` | vardiff:overridden | 影響なし | macOS だけの値。生成ファイルが打ち消すだけで Windows に関係しない |
| `--input-background-color` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--input-background-color-disabled` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--panel-footer-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--urlbar-box-text-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールが Nova 有効のときだけ使い、Nova 無効の値を入れる。Firefox 側は 159 の Nova の値の変化。Nova 無効 → 有効(C3)の撮影、`scene.py suite`、`styleprobe.py` で Nova 無効と同じ |
| `--urlbarview-favicon-margin-end` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-favicon-margin-start` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-icon-margin-end` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-icon-margin-start` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-margin-block` | vardiff:overridden | パッチ | 改名後の名前。パッチ 2 で `ac_popup_megabar_compact_results` が入れる。`urlrows.py` で 158 + 前回のタグ(Nova 無効)と差 0 |
| `--urlbarview-margin-inline` | vardiff:overridden | パッチ | 改名後の名前。パッチ 2 で `ac_popup_megabar_compact_results` が入れる。`urlrows.py` で 158 + 前回のタグ(Nova 無効)と差 0 |
| `--urlbarview-result-button-hover-background-color` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-result-button-hover-color` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
| `--urlbarview-row-gutter` | vardiff:overridden | 実機で確認 | 改名後の名前(パッチ 1・2)。候補の一覧は `urlrows.py` で Nova 無効と差 0、検索欄の丸みと虫眼鏡は C で Nova 無効と同じ(結論 1・2) |
