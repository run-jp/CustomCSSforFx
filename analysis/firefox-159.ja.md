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
  8. **既定構成 A の画面全体のピンクの色かぶり**:撮影の揺れ。同じ版・同じタグで `default` を撮り直すと(`a2-en`)色かぶりはなく、最初の A とは画面全体が違う(ツールバーが壁紙の色を透かした色になっていた)。CSS の崩れではない。
- **ツール**:`tools/undefvarcheck.py` が、生成した Nova のモジュールの古い名前の宣言を定義に数え、未定義の参照を見逃していた。生成ファイルの宣言を数えないようにした(古いファイルで 13 件 → 26 件。`ac_popup_megabar_title_and_url_two_lines` と `extra` の参照も出る)。手順書 5.5 に規則を足した。
- **Nova の設定**:159 の `firefox.js` は `pref("browser.nova.enabled", true)` でロックなし。159 のソースに Nova 無効の分岐(`@media not -moz-pref("browser.nova.enabled")`)が 81 か所残る。Nova 無効の撮影(`--pref browser.nova.enabled=false`)も撮れた。162 のロックは既知。

## パッチ

| # | 内容 | ファイル | コミット |
| --- | --- | --- | --- |
| 1 | Nova のモジュールを 159 のツリーから作り直す(崩れ 1・2) | `nova_classic_appearance`、`_content` | `b029226` |
| 2 | 候補の行のモジュールを改名された `--urlbarview-*` に(崩れ 3〜5。対応表 `tools/maps/fx159-vars.txt`、`f16d6cc`) | `nova_classic_appearance_extra`、`ac_popup_megabar_compact_results`、`ac_popup_megabar_title_and_url_two_lines` | `bd12462` |
| 3 | タブグループの行のアイコンを Nova 無効と同じ大きさに(崩れ 7) | `nova_classic_appearance_extra` | `6b50ffe` |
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

同じ型の洗い出し:`samepattern.py firefox-158-2026-12-09..a36b625` の「消えた名前」は、生成ファイルにだけ残る 159 にもある名前(`#searchbar`、`--chrome-box-shadow` など)と、どこにも残らない古い名前だけ。`.card` を使うモジュールは about:addons の 8 個と `aboutnewtab/dark_appearance`。新しいタブページの `.card` は 159 でも `div` のままで影響なし。about:addons のカードに余白・高さを付けるのは修正した 4 ファイル(と読み込む側)だけ。Nova だけの `content` の宣言で 159 に増えたのは `.tab-group-row-icon` だけ。改名表は、新しい名前が 159 のツリーにあることを全行で確かめた(`--input-text-color` を誤って入れていたのを `oldvars.py` で見つけて外した)。

## 未確認・判断待ち

- **`my-local-setup` の Nova 有効の候補の一覧**:Nova 無効と比べて、行の高さ、アイコン(履歴の印付き)、アドレスの色、一覧の幅とスクロールバーが違う。158 の撮影(`run-158re` の Nova 無効 → 有効、日本語)でも同じ差(91,666px)があり、159 の変化ではない。どのオプションが原因かは未調査。この版のリリースまでに直す。
- **縦のタブのはみ出しの影**(Nova 有効):Firefox は `::part(overflow-start-indicator)` などに `mask-image` と影の色を付ける。利用者のスタイルは `::part()` を無視するので生成の規則が効かない(影の色は 158 から同じ)。Shadow DOM の中の `spacer[part~="overflow-start-indicator"]` はすべてのスクロールの箱に当たる。戻すか、158 で決めた「Shadow DOM の中だけで使う CSS」と同じ扱いにするかは判断待ち。

## 作業時間

修正のセッション:2026-12-09 13:37〜15:20(UTC)、約 1 時間 45 分(うち撮影と測定 約 1 時間)。

## 機械チェックの仕分け
