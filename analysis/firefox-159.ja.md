# Firefox 158 → 159

手順書 `docs/agent-procedure.ja.md` で進めている。調査のセッション(4 準備、5.1〜5.3、5.5 の A と B、7 外部の報告)と、修正のセッション(5.4、5.5 の修正後の検証、同じ型の洗い出し)まで。記録と公開(5.6〜5.8)は次のセッション。

A = Firefox 158 + `firefox-158-2026-12-09`(`e0116b1`)、B = Firefox 159 + 同じタグ、C = Firefox 159 + 修正後(`a36b625`)。撮影は作業フォルダーの `run-159`(A・B)と `run-159fix`(C)。

## 結論

- **崩れの一覧**(すべて修正済み。下の「パッチ」)
  1. **Nova 有効のアドレスバーの候補の一覧**:159 で変数が改名された(`--urlbarView-*` → `--urlbarview-*`、`--input-text-*` → `--input-*`。`--input-text-color` は改名されていない)。`--background-color-dimmed` / `-further` は消えた。生成した Nova のモジュールが古い名前を参照し、候補の一覧の値が無効になっていた。159 のツリーから作り直した。
  2. **Nova 有効の検索欄が角張り、虫眼鏡がプレースホルダーに重なる**(サイドバーのブックマーク検索、about:preferences、about:addons):1 と同じ原因(`--input-search-border-radius: var(--input-text-border-radius)` などが未定義の名前を参照)。作り直しで直った(実機:C の 3 画面とも Nova 無効の A と同じ丸みと虫眼鏡の位置)。
  3. **`nova_classic_appearance_extra.css` の `--urlbarView-icon-margin-start/end`**:新しい名前に書き換えた。古い名前は残さない(リリースは 159 だけを対象にする)。
  4. **`ac_popup_megabar_compact_results` の `--urlbarView-margin-block/inline`**:同上。
  5. **`ac_popup_megabar_title_and_url_two_lines` の `--urlbarView-second-line-indent`**:同上。
  6. **about:addons の拡張機能とテーマのカード**:159 でカードが `<div class="card addon">` から `<moz-card class="card addon">` になった。`moz-card` は内側の余白を Shadow DOM の中で `--card-padding` から付け、テーマの絵の後ろに `--card-gap-article` の間を空ける。ホストに付けたモジュールの余白は、それに足される。既定で有効の `addons_manager_alternative_appearance` で行が 55px → 85px になり、行の上下に空白ができる(r/FirefoxCSS の「拡張機能の一覧が空白の行になる」と同じ症状)。`addonlists_show_buttons_instead_of_menu_popup_more_compact_view` は高さ 18px の中に 16px の内側の余白が入り、文字が切れて空白の行に見える。CSS なしの 159(Firefox だけの変化)は 71px → 73px。
  7. **Nova が 159 で足した宣言**:タブグループの一覧の行のアイコン(`.tab-group-row-icon`)を、Nova では `content` で 22px のラベルの絵に差し替える。Nova 無効には `content` の値がないので生成で戻らない。`extra` で `content: normal` にした(実機:Nova 有効で 16px、Nova 無効と同じ大きさと位置)。絵柄そのもの(`tab-group-chicklet.svg` が中で Nova の絵に切り替わる)は、158 で記録した「アイコンの絵柄」と同じで戻せない。縦のタブのはみ出しの影の `mask-image` は `::part()` への指定で、利用者のスタイルでは打ち消せない(下の「未確認・判断待ち」)。macOS の `--content-scrollbar-inset-*` は Windows に関係しない(生成ファイルが打ち消す)。
  9. **`my-local-setup` の Nova 有効の候補の一覧**(行の高さ、履歴の印付きのアイコン、アドレスの色、一覧の幅、スクロールバー):原因はオプションではなく撮影ツール。オプションをすべて無効にするケース(`disable_all`。`bare` と `my-local-setup`)が `userChrome.css` の `nova_classic_appearance*.css` の読み込みまで外していた(Nova 有効と無効の比較が Nova そのものの差になる。158 の撮影の 91,666px も同じ)。`vislib.install_ccss` で Nova のモジュールを残すようにした。Nova のモジュールを有効にした `my-local-setup` は、候補の一覧の箱と計算済みスタイルが Nova 無効と同じ(違うのは位置を持たないファビコンの `inset` の計算値だけで、箱は同じ)。
  10. **生成した Nova のモジュールの `::part()` の規則**(9 の同じ型の洗い出し。2 の縦のタブの影と同じ型):利用者のスタイルは `::part()` を無視するので、生成した `::part()` の規則は何にも当たっていなかった。生成ツールが書かずにレポートに出すようにして作り直し(chrome 20 件、content 3 件)、項目ごとに扱いを決めた。
     - 縦のタブのはみ出しの影(Nova:`--toolbox-background-color` からの濃い影と両端の `mask-image`):影の箱(Shadow DOM の中の `spacer[part~="overflow-*-indicator"]`)で、グラデーションが読む変数を Nova 無効の影の色にし、`mask-image: none`。この箱に mask やこの変数を使うスクロールの箱はほかにない(判断待ちの (a)。別コミット)。
     - 検索モード切り替えの一覧の項目(Nova 無効は `::part(button)` でメニューの項目と同じ余白・角丸・外側の余白):生成ファイルが `panel-item` のトークンを Nova 無効の値に戻すので、Nova 有効では詰まった行(高さ 22px、角丸 0)になっていた(既定構成で見える崩れ)。中のボタンが読むトークンを、この一覧の項目にだけ同じ値で指定した。区切り線も、Nova は JS で組み方を変える(見出しの下の線がなく、検索エンジンと履歴などの間に線がある)ので、間の線を隠し、見出しの下に同じ位置で線を引いた。項目の文言(「This time search with:」「Search Settings」が Nova では「Search with:」「Settings」)は Firefox の文字列で CSS では変えられない。
     - サイドバーの「サイドバーをカスタマイズ」のグループの箱(Nova 無効は `moz-fieldset::part(inputs)` に背景と枠):サイドバーの文書の中の `fieldset > #inputs` に指定(この文書で `#inputs` を持つのは `moz-fieldset` だけ)。
     - サイドバーのカードの見出しの左右の余白(Nova は `::part(moz-card-heading-wrapper)` で 8px、Nova 無効は 12px、履歴の入れ子のカードは `--space-xsmall`):`moz-card` の外側で値を変数に入れて渡し、Shadow DOM の中の `#heading-wrapper` で読む。
     - Firefox View の「最近閉じたタブ」の空の表示(Nova 無効は `::part(image-container)` と `::part(main)` で 50px 内側、絵の幅 150px):同じ方法で、`userContent.css` に新しいモジュール `nova_classic_appearance_content_extra.css` を足した(生成で戻せない差を書く `extra` のページ版)。絵そのもの(Nova は JS で別の絵を選ぶ)は戻せない。「同期タブ」の空の表示は、Nova の文言と絵(JS)で本文の幅が違うだけで、余白は同じ。
     - コンテナーの選択(`container-select`、about:preferences)の項目のアイコンの色、サイドバーの開いているタブのピン留めのボタン、Smart Window(`aiwindow`)の部品:部品の Shadow DOM の中だけで読み込む CSS。158 の決定(部品の Shadow DOM の中だけで使う CSS は当面戻さない)の対象。
     - 横のタブのはみ出しの影:Nova でも同じ規則で変わらない(生成ツールが同じ要素の規則として書き出していただけ)。
  11. **生成ツールの `not (-moz-pref(...))`**:括弧付きの否定を読めず、`@media not {` という壊れた条件を書いていた(about:firefoxview の 2 規則。どちらも `::part()` の規則で、10 で書かなくなった)。読めるように直した(ほかの出力は変わらない)。
  12. **生成ファイル以外のモジュールの `::part()` と `:host()`**(10 の同じ型):`top_toolbar_colors_tabs_on_top` と `_not_on_top` の `#tabbrowser-arrowscrollbox::part(scrollbutton-up/down)` は効いておらず、タブ列のスクロールボタンが Firefox の色(白い文字の上に灰色 `rgb(91, 91, 102)`)のままだった。Shadow DOM の中の `toolbarbutton:is([part~="scrollbutton-up"], [part~="scrollbutton-down"])` に書き換えた(実機:`fill` が文字の色 `rgb(249, 249, 250)` に。ほかのスクロールの箱のボタンは Firefox が既に `currentColor`)。`addonlists_show_buttons_instead_of_menu_popup` の `:host([badged]) button::after` は、同じ規則の別のセレクターが同じ要素に当たっていて、何にも当たらない部分を消しただけ。`searchbar_glassplus_indicator_hidden` の「+」の印は 155 で注記済み(隠せない)。
  8. **既定構成 A の画面全体のピンクの色かぶり**:撮影の揺れ。同じ版・同じタグで `default` を撮り直すと(`a2-en`)色かぶりはなく、最初の A とは画面全体が違う(ツールバーが壁紙の色を透かした色になっていた)。CSS の崩れではない。
- **ツール**:`tools/undefvarcheck.py` が、生成した Nova のモジュールの古い名前の宣言を定義に数え、未定義の参照を見逃していた。生成ファイルの宣言を数えないようにした(古いファイルで 13 件 → 26 件。`ac_popup_megabar_title_and_url_two_lines` と `extra` の参照も出る)。手順書 5.5 に規則を足した。
- **Nova の設定**:159 の `firefox.js` は `pref("browser.nova.enabled", true)` でロックなし。159 のソースに Nova 無効の分岐(`@media not -moz-pref("browser.nova.enabled")`)が 81 か所残る。Nova 無効の撮影(`--pref browser.nova.enabled=false`)も撮れた。162 のロックは既知。

## パッチ

| # | 内容 | ファイル | コミット |
| --- | --- | --- | --- |
| 1 | Nova のモジュールを 159 のツリーから作り直す(崩れ 1・2) | `nova_classic_appearance`、`_content` | `b029226` |
| 2 | 候補の行のモジュールを改名された `--urlbarview-*` に(崩れ 3〜5。対応表 `tools/maps/fx159-vars.txt`、`f16d6cc`) | `nova_classic_appearance_extra`、`ac_popup_megabar_compact_results`、`ac_popup_megabar_title_and_url_two_lines` | `bd12462` |
| 3 | タブグループの行のアイコンを Nova 無効と同じ大きさに(崩れ 7) | `nova_classic_appearance_extra` | `6b50ffe` |
| 5 | 縦のタブのはみ出しの影を Nova 無効と同じに(崩れ 10。判断待ちの (a)、外せる別コミット) | `nova_classic_appearance_extra` | `d768510` |
| 6 | 生成した Nova のモジュールから `::part()` の規則を除いて作り直す(崩れ 10・11。ツール `5d9ab37`) | `nova_classic_appearance`、`_content` | `960da1d` |
| 7 | 検索モード切り替えの一覧の項目、サイドバーのカスタマイズの箱、カードの見出しの余白(崩れ 10) | `nova_classic_appearance_extra` | `7d6247f` |
| 8 | 検索モード切り替えの一覧の区切り線(崩れ 10) | `nova_classic_appearance_extra` | `52e4ba2` |
| 9 | Firefox View の「最近閉じたタブ」の空の表示の余白(崩れ 10)。新しいモジュールと `userContent.css` の読み込み | `nova_classic_appearance_content_extra`、`userContent.css` | `10ed76b` |
| 10 | タブ列のスクロールボタンの色の `::part()` を Shadow DOM の中のセレクターに、about:addons の `:host()` を削除(崩れ 12) | `top_toolbar_colors_tabs_on_top`、`_not_on_top`、`addonlists_show_buttons_instead_of_menu_popup` | `99a1f03` |
| 4 | about:addons のカードの余白を `moz-card` の内側から外側に戻す:`--card-padding: 0`、`--card-gap-article: 0`、`box-sizing: content-box`、158 の `.card` と同じ `padding: calc(var(--space-large) - 1px)`(展開時は下を 0)。`:where()` で詳細度を 0 にし、各モジュールの余白の指定を前と同じに効かせる(崩れ 6) | `addons_manager_alternative_appearance`、`addonlists_compact`(`_more_compact` が読み込む)、`addonlists_show_buttons_instead_of_menu_popup_compact_view`、`_more_compact_view` | `a36b625` |

## 実機確認

| 確認 | 結果 |
| --- | --- |
| 撮影 B → C(全 15 構成、en・ja) | 差は候補の一覧(0.7%、`urlbar` 構成 4.7%。Nova 無効の見た目に戻った)、検索欄(サイドバー、about:preferences、about:addons)だけ。ほかの画面は同じ |
| 撮影 A → C と A → B の差の画面 | 同じ画面の組。C で大きくなった差はない。差の大部分は Firefox 側の about:license のページの作り直し(調査のセッションで確認済み)。C にだけ出たのは `tabs-compact` の `securepage` の 63px(ファビコンの揺れ) |
| Nova 無効(`browser.nova.enabled=false`)B → C、A → C | 差は候補の一覧だけ(左右に約 2px。既定で有効の `ac_popup_megabar_compact_results` の `--urlbarview-margin-inline: 0` が再び効いた分で、158 + 前回のタグと同じ。`urlrows.py` で差 0)と、検索エンジンのアイコンの読み込みの揺れ |
| Nova 無効 → 有効(C) | 候補の一覧の差は B の 16,362px → 2,827px(ほかの画面と同じ 2,000px 前後の揺れ)。`urlbar` 構成 48,555 → 2,370px。about:addons の差は Nova だけの案内カード(決定どおり残す)。`my-local-setup` の候補の一覧の差は残る(下の「未確認・判断待ち」) |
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

## 未確認・判断待ち

- **縦のタブのはみ出しの影**(Nova 有効):判断待ち((a) 継承する変数で縦のタブだけ戻す/(b) 戻さない)。推奨の (a) を `d768510` で実装し、実機で確かめた(Nova 無効と影の計算値が同じ、`mask-image: none`、Nova 有効の未修正は上下に濃い白い影)。(b) になったら `d768510` を外す。
- **疑い(未対応):スクロールボタンの古いセレクター**:12 の洗い出しで、何にも当たらないスクロールボタンのセレクターが 7 モジュールにまとまって見つかった。`.scrollbutton-up` / `.scrollbutton-down` のクラス(159 の要素は `id` だけ。`icons_colorized`、`icons_white_icons`、`buttons_on_bookmarks_toolbar_old_size_and_appearance`、`buttons_on_navbar_huge_48px_size`)、`:root … #scrollbutton-up` のように Shadow DOM の外から中を指すもの(`top_toolbar_colors_tabs_on_top` / `_not_on_top`)、`arrowscrollbox > .scrollbutton-up`。`deadcheck.py` は `scrollbutton-up` を JS の名前として「ある」と数えるので出ない。直すべき見た目(色や大きさ)があるかを実機で確かめて、この版で直す。
- **Firefox View の「最近閉じたタブ」の空の表示**(崩れ 10):余白を戻すために `userContent.css` に新しいモジュールを足した(`10ed76b`)。絵は Nova の絵のまま。新しいファイルを足したので、扱いを確かめてもらう(戻さない場合は `10ed76b` を外す)。

## 作業時間

修正のセッション:2026-12-09 13:37〜15:20(UTC)、約 1 時間 45 分(うち撮影と測定 約 1 時間)。
修正のセッションの続き(`my-local-setup` の差、`::part()` の規則):2026-12-09 15:21〜16:55(UTC)。

## 機械チェックの仕分け
