# Firefox 159 → 160

手順書 `docs/agent-procedure.ja.md` で進めた。調査(セッション 1)、修正・確認(セッション 2)、記録と `master` への反映(セッション 3。CSS のコミットを cherry-pick し、ヘッダーを `firefox-160-2026-12-10` にした)まで。タグ、push、リリースは依頼待ち。

A = Firefox 159.0.1 + `firefox-159-2026-12-09`(`7717d8d`)、B = Firefox 160.0.1 + 同じタグ、C = Firefox 160.0.1 + 1 回目の修正(`c3b5086`)、D = Firefox 160.0.1 + 2 回目の修正(`a3503b5`。C の確認で見つけた崩れ 9〜11 を直したもの。ツールだけの `519911f` まで同じ CSS)。撮影は作業フォルダーの `run-160`(`a-*`、`b-*`、`c-*`、`d-en`、`d-ja`、Nova 無効の `aoff-en` / `boff-en` / `coff-en` / `doff-en`、`sidebar.updatedBookmarks.enabled=true` の `apref-en` / `bpref-en` / `cpref-en` / `cpref-ja`、`suite/`、`sweep-b-*`、`sweep-c-*`、`sweep-d-*`、計算済みスタイルの `probe/`)。

## 結論

- **確定(すべて修正済み)**
  1. **Nova のモジュールを 160.0.1 のツリーから作り直す**:タグのままでは、160 で Nova 有効と無効の差が画面ごとに約 2,000px → 約 10,000px に増えた(`report-offon-b-en`)。作り直した C は 159 と同じ水準(`report-offon-c-en` と `report-offon-a-en` で、どの画面も差の量が同程度)。縦のタブの最初のタブの上の余白は Nova 有効・無効とも 4px。
  2. **静的チェックのツリーと入れた版が違った**:`fetch-trees.sh` が `FIREFOX_<N>_0_RELEASE` だけを取っていた。160.0.1 は `tabs.css` に Nova 有効のときだけの `--tab-close-button-overhang` を足しており、160.0 のツリーから作ると縦のタブが Nova 有効で 1px ずれた。ツールを、入れた版(`application.ini` の Version)のタグを取るように直し、静的チェックと生成を 160.0.1 のツリーでやり直した。
  3. **生成で戻らない Nova だけの値**:サイドバーの同期タブの「タブなし」の文(`moz-card .notabs` の `padding-inline` と `color`)、サイドバーのカスタマイズの 2 つのチェックボックス(`#expand-on-hover`、`#hide-sidebar` の `margin-block-start`)。`nova_classic_appearance_extra.css` で戻し、要素をその場に作って計算済みスタイルが Nova 無効と同じことを確かめた。
  4. **サイドバーの見出しとパネルの継ぎ目**:160 で見出し(`#sidebar-panel-header`)がサイドバーの文書の外(ウィンドウ側)に出た。`sidebar_appearance_dark`、`_dark_v2`、`_grey`、`_grey_v2` で、色を付けた見出しの角が四角く、下のパネルの丸い角との間に継ぎ目と明るい角が出た。見出しとパネルを一つの角丸の箱につなぐ規則を 4 モジュールに足した(独自の見出しを持つ AI チャットボットのパネルは元の角)。`sidebar_header_lwtheme`、`sidebar_width_unrestricted`、旧来の見出し(`#sidebar-header`)は崩れなし。
  5. **ランチャーを隠したときのパネル一覧のアイコン**(`sidebar_header_icons`、`_colorized`):158 で Firefox がパネルの並び(`toolsNameMap`)を変えたのに、生成ツールが古い並びのままで、アイコンと色が別の項目に付いていた。`sidebar_switcher_icons.py` を Firefox のツリーから並びを読むように直して作り直し、既定と全パネル有効の両方で正しいことを確かめた。
  6. **小さいウィンドウ(`browser.mini-window.enabled`、正式版で既定が有効)**:台帳に足した。崩れは 3 つ。`appbutton_in_titlebar` のボタンが重なる、アドオンバーのモジュールがブックマークツールバーを出す、`tabs_below_*` がタブ列と 24px の帯を出す。どれも小さいウィンドウでは出さないようにした。タブの右クリックメニューの「Move to Mini Window」とページの右クリックメニューの `#context-use-mini-window` は、ほかの項目と同じ見た目(`menu_sweep` は両言語とも `out of line: 0`)。
  7. **ブックマークツールバーの間隔**(判断:既存の `bookmarks_toolbar_old_height` に入れる):160 は `toolbarbuttons.css` のブックマークツールバーの `2px` / `4px` を `--space-xxsmall` / `--space-xsmall`(rem)に置き換えた。ブラウザーのウィンドウの文字は 12px なので 1.5px / 3px になり、1 行に 13 件並んだ(159 は 12 件)。項目の外側と左右の内側の余白、アイコンと文字の間、ツールバーのボタン(`»` など)の上下、区切り、空の文の余白を 159 の値に戻した。
  8. **Windows のタスクバータブの窓**(判断:既定で有効のモジュールだけ対象):窓の root の id が `#main-window` ではない(`taskbartab-<id>`、`[taskbartab]`)。`#main-window` で始まる規則が当たらず、見た目が半分だけ CustomCSSforFx になっていた。既定で有効の 7 モジュール(`appbutton_in_titlebar`、`_autocolor`、`buttons_on_navbar_classic_appearance`、`classic_squared_tabs`、`tabs_toolbar_adjustments`、`searchbar_on_menubar_fix`、`ac_popup_megabar_compact_results`)の 101 か所を `:is(#main-window, :root[taskbartab])` に書き換えた(`tools/taskbartab_root.py`。詳細度は `#main-window` と同じ)。タブ列がないので、左上のアプリメニューのボタンの幅だけサイトのアイコン以降を右へずらした(判断:左上に出し、右へずらす)。
  9. **8 の最初の書き方が詳細度を上げていた**(C の確認で見つけた):最初は `:root:is(#main-window, [taskbartab])` と書き、`:root` の分だけ詳細度が上がって、ほかのモジュールの規則に勝つようになった。`tabs_below_navigation_toolbar` ではタブ列が 95px 右にずれた(suite の `tabstrip-below`)。`buttons`、`tabs-below` の構成の撮影も A と違った(Nova 無効でも同じ)。`:is(#main-window, :root[taskbartab])` に直し、D で suite がすべて A と同じ、2 つの構成の差も 9 割以上減って、ほかの構成と同じ型(ページの本文、サイドバー)だけになった。
  10. **Nova 有効でダウンロードの進み具合の丸が輪の左上に寄る**(C の suite の `downloads`、4px):160 で Nova だけに火のボタンのアニメーションが足され、生成ファイルが `.toolbarbutton-animatable-box` 全体に Nova 無効の `display: block` を `!important` で書いた。その箱でもある `#downloads-indicator-progress-outer` の、中を中央に置く `display: flex`(Firefox の、より詳細な規則)が負けていた。`nova_classic_appearance_extra.css` でその箱に `flex` を戻した(実機:Nova 有効・無効とも 159 と同じ位置)。
  11. **Nova 有効でタブグループの編集のパネルの見出しと名前のラベルが消え、色の選択が名前の欄の上に移る**(159 からあった。Nova 有効と無効の計算済みスタイルの比較 `styleprobe.py --pref` で見つけた):Nova は編集のときの見出しとラベルを読み上げ用にだけ残し、区切りの線を隠し、スクリプトで色の選択を名前の欄の上に動かす。生成ファイルは大きさの一部だけを戻していた。`extra` で見出し、ラベル、区切りを戻し、`order` と余白で色の選択を名前の欄の下に戻した(実機:編集と作成の両方で、Nova 有効の各部品の位置とパネルの大きさが Nova 無効と同じ)。
  12. **Nova 有効でパネルやタブの状態ごとに見た目が変わるもの**(`nova_classic.py --report` の「Nova 無効に値がない」宣言のうち、生成ファイルと `extra` のどの規則も値を戻さない 131 件、70 のセレクターから調べ始めた(`tools/nova_uncovered.py`)。結論 10・11 もここから見つかった。場面を作って Nova 有効と無効の表示される全要素を比べ(`tools/visual/nova_scenes.js`)、次の差を見つけて `extra` で直した):
     - 通知バー:Nova は枠、角の丸み、白い背景、影、左の色の帯を消し、内側の余白を変える。値は通知バー自身(Shadow DOM の `:host(.infobar)` と、その中で読み込むメッセージバーのトークン)に付くので、生成ファイルの `:root` の変数では戻らない。外から要素に変数と枠を付け直した。分割表示では Nova だけが通知バーをページに付けて並べるので、余白も戻した。
     - サイト情報のパネル(鍵のアイコン):Nova は大きな絵を小さな盾に替え、文をカードに並べる。絵と並べ方を戻した(パネルの高さ 154px → 181px で Nova 無効と同じ)。
     - 分割表示の仕切り:Nova 無効では toolkit の `splitter` の 6px の灰色の帯。生成ファイルが Nova の値を `unset` にしたため、`splitter.css` の値まで消えて幅 0 になっていた。下の帯の位置(1px)も戻した。
     - 折りたたんだタブグループの数の表示:Nova は 1 行の丸い札にし、タブ列が 2px 高くなっていた。
     - ダウンロードのブロックの画面:余白、ボタンの並び(右寄せ)、絵。
     - アプリメニューの「Zoom」の文字の上下の余白(生成ファイルの `.toolbarbutton-text` の `padding: 0` がパネルの規則に勝っていた。結論 10 と同じ型)、案内のアイコン、アドレスバーのコンテナーの札のカーソル。
     - 折りたたんだタブグループに乗せたときのタブの一覧:Nova は各項目に 1px の枠を付け、スクリプトで 16px 左に(縦のタブでは 11px 上に)開く。枠を消し、パネルの余白で位置を戻した。
     修正後、横のタブと縦のタブ(`sidebar.expandOnHover` 有効を含む)の 20 の場面で、表示される全要素の位置と値が Nova 無効と同じ(下の「実機確認」)。
     残るもの:通知バーのアイコンの上の余白(Shadow DOM の中の `.icon-container` の値。1px)。全タブの一覧のコンテナーの印の `fill`、縦のタブの音声アイコンの乗せたときの `border-color`(どちらも使われない値で見た目は同じ)。Nova だけの新しい部品(火のボタンのアニメーション、Smart Window の切り替えの説明、Relay のマスクのボタン、Smart Window の候補の一覧、アップデートの再起動の案内の波紋、ヘルプの Nova の案内)。`::part()` を通すもの(サイドバーの固定タブのボタン、縦のタブのスクロールの影)。
  13. **ツールバーの束ねたボタンの左右の余白**(判断:159 に戻す):160 は `toolbar .toolbaritem-combined-buttons` の `2px` を `--space-xxsmall`(1.5px)に置き換えた。拡大縮小・編集のボタンや拡張機能のボタンをツールバーに置いたときの間隔。ブックマークツールバーの間隔と同じく、既定で有効の既存モジュール `toolbars_old_padding`(古いツールバーの余白)で 2px に戻した。`buttons_on_navbar_more_compact_mode`、`addonbar_move_bookmarks_toolbar_to_bottom` などの、同じ要素に別の値を付けるモジュールは詳細度が高く、そちらが優先される。
  14. **カスタマイズの画面の密度のボタン**(判断:動くなら戻す):Nova 有効では Firefox のスクリプト(`CustomizeMode.sys.mjs` の `#updateDensityMenu`)がボタンに `hidden` を付け、設定の画面の「ウィンドウの密度」へのリンクを出す。`extra` でボタンを出し、リンクを隠した。ボタンのメニューは Nova 有効でも同じ設定 `browser.uidensity` を書き、設定の画面の密度と同じものを切り替える。
- **疑い**:なし。
- **判断が要る**:なし。
- **Firefox 側の変化(修正なし)**
  - Windows のタブの一覧のボタン(`#alltabs-button`)の絵が `search-tabs.svg` になった。矢印に戻すオプション `alltabs_button_old_icon` はある。
  - サイドバーを開くとランチャーが隠れる(`hide-on-close` の横のタブ)。見出しがウィンドウ側に移り、検索欄が下がった。Nova 無効でも同じ。
  - 縦のタブの最初のタブの上の余白が 3px → 4px(Nova 無効でも同じ)。Firefox が、3px では最初のタブの閉じるボタンの縁が上で切れていたのを直した幅。戻すとその不具合も戻るので、160 の 4px のままにした(決定:戻さない)。
  - タスクバータブの窓のサイトのアイコンの左右の余白が 8px → 6px。CustomCSSforFx のモジュールはこの余白を指定しない(左はパッチ 7 でボタンの幅にした)。
  - 通知バー(`infobar.css`、Shadow DOM の中)の文と ボタンの間が 12px → 6px、ボタンどうしの間が 8px → 6px。利用者の CSS から届かない。既定で無効の `notification_old_size` もこの間隔は指定しない。
  - Smart Window の「Ask」ボタンの内側の余白(Smart Window だけ)。
  - about:license などのページの本文の違い、`#PopupAutoComplete` の余白、`.dialogBox` の色の変数。

### Nova 無効の見た目と設定

- 160 のソースに `browser/themes/shared/urlbar/view-proton.css` があり、`browser/themes` と `toolkit/themes` の 226 ファイルに `-moz-pref("browser.nova.enabled")` の分岐が残る(`not` の分岐 56 か所)。
- `firefox.js` は `pref("browser.nova.enabled", true)` でロックなし。Nova 無効の撮影(`--pref browser.nova.enabled=false`)も撮れた。
- 台帳に足した設定:`browser.mini-window.enabled`、`browser.smartwindow.aitab.menus`(Nightly だけ)、`browser.smartwindow.resumeCards.enabled`、`browser.tabs.groups.alternateMenu`(Nightly だけ)、`browser.urlbar.suggest.temporal`。修正後の check-step で「台帳にない候補」は 0 件。

### 外部の報告(7 章)

| 確認先 | 結果 |
| --- | --- |
| `Aris-t2/CustomCSSforFx` の Issues と Discussions | 159 の照合のあとに新しい投稿・更新なし(最新は Issue `Aris-t2/CustomCSSforFx#797`、Discussion `Aris-t2/CustomCSSforFx#722` の 2026-12-03 の更新。どちらも確認済み) |
| この fork の Discussions | 投稿なし |
| `r/FirefoxCSS`(Edge で読んだ) | 160 の期間の投稿は「making firefox 160 look like firefox 29」の 1 件。Linux Mint で Australis 風にしたいという相談で、CustomCSSforFx の崩れの報告ではない。コメント 1 件は ESR を勧め、162 で Nova 無効の UI が消えると書く(既知)。再現条件や回避策の情報はない |

## パッチ

| # | 内容 | ファイル | コミット |
| --- | --- | --- | --- |
| 1 | Nova のモジュールを 160.0.1 のツリーから作り直す(結論 1) | `nova_classic_appearance`、`_content` | `fe74afa` |
| 2 | サイドバーの同期タブの「タブなし」の文、カスタマイズの 2 つのチェックボックス(結論 3) | `nova_classic_appearance_extra` | `0050f31` |
| 3 | サイドバーの見出しとパネルを一つの角丸の箱につなぐ(結論 4) | `sidebar_appearance_dark`、`_dark_v2`、`_grey`、`_grey_v2` | `7f93a42` |
| 4 | パネル一覧のアイコンを `toolsNameMap` の並びで作り直す(結論 5。ツール `01fbde7`) | `sidebar_header_icons`、`_colorized` | `1b97a24` |
| 5 | 小さいウィンドウでアプリメニューのボタン、アドオンバー、下のタブ列を出さない(結論 6) | `appbutton_in_titlebar`、`_icon_only`、アドオンバーの 3 モジュール、`tabs_below_*` | `160b797`、`4217b75`、`1743e7d`、`76ff047` |
| 6 | ブックマークツールバーの項目、ボタン、区切り、空の文の余白を 159 の値に(結論 7) | `bookmarks_toolbar_old_height` | `9ce943d`、`6cba2e2` |
| 7 | 既定で有効の 7 モジュールをタスクバータブの窓にも当てる。アプリメニューのボタンの幅だけサイトのアイコンを右へ(結論 8・9。ツール `ee4015c`、`ff4b0d3` で書き方を直した) | 結論 8 の 7 モジュール | `2cb3fe4`、`c3b5086`、`ff4b0d3` |
| 8 | ダウンロードの進み具合の丸を輪の中央に(結論 10) | `nova_classic_appearance_extra` | `5893542` |
| 9 | タブグループの編集のパネルを Nova 無効と同じに(結論 11) | `nova_classic_appearance_extra` | `3698367`、`a3503b5` |
| 10 | 通知バー、サイト情報のパネル、分割表示、タブグループの数とプレビュー、ダウンロードのブロックの画面、アプリメニューの細部(結論 12) | `nova_classic_appearance_extra` | `de1fbb0`、`1d1f917`、`94b7064`、`beb49b1` |
| 11 | ツールバーの拡大縮小・編集などの束ねたボタンの左右の余白を 159 の 2px に(結論 13) | `toolbars_old_padding` | `9327749`、`a9647ea` |
| 12 | カスタマイズの画面の密度のボタン(結論 14) | `nova_classic_appearance_extra` | `ec8fd47` |

ツールと手順書:`fetch-trees.sh` が入れた版のタグを取る(`b2f7e10`)、`taskbartab_root.py`(`ee4015c`)、`styleprobe.py --pref`(`6418d16`)と `compare --hidden`、5.4 の比較の手順(`519911f`)、`nova_uncovered.py`(`be40b9b`)、`nova_scenes.js` と `nova_scenes_compare.py`(`31f829d`)、`remtokens.py` と 5.3 の手順(`9d3bbc9`、下の「手順とツールの抜け」)。

## 実機確認

| 確認 | 結果 |
| --- | --- |
| 撮影 D → E(全構成、en・ja)、A → E(en・ja)、Nova 無効の A → E(en)、Nova 無効 → 有効(E) | D → E の差は about:addons の文字の揺れ、アプリメニューとページの本文の描画の揺れ、ja の検索エンジンのアイコン(D の撮影で読み込みが遅れていた分。A → E では差なし)。A → E と Nova 無効 → 有効は D と同じ型 |
| `scene.py suite`(A → E、D → E) | 11 項目すべて同じ |
| `menu_sweep`(E、en・ja) | 両言語とも `out of line: 0` |
| `nova_scenes.js`(最終のコミット、Nova 無効 → 有効、水平と縦のタブ。22 の場面) | 差は 11 件で、すべて意図したもの・残すもの:タブグループのプレビューのパネルの余白(Firefox のスクリプトがずらす分を余白で打ち消したもの。パネルの位置は同じ。隠れたパネルとしてほかの場面にも出る)、カスタマイズの画面の密度のボタン(結論 14 で直した)、通知バーのアイコンの 1px(Shadow DOM の中、結論 12 の残るもの) |
| カスタマイズの画面の密度のボタン(`ec8fd47`、Nova 有効・無効、`browser.compactmode.show` の有無) | ボタンとメニューの位置と大きさ、項目の表示が同じ。タッチ、コンパクト(表示する設定のとき)、通常を選ぶと、どちらも `browser.uidensity` が 2 / 1 / 0、窓の `uidensity` が touch / compact / なしになり、ナビゲーションツールバーの高さが 44 / 34 / 40px に変わる。`nova_scenes.js` のカスタマイズの場面も Nova 無効と同じになった(残る差は隠れたプレビューのパネルの余白だけ) |
| ツールバーの束ねたボタン(拡大縮小・編集をナビゲーションツールバーに置いて、159、修正後の Nova 有効・無効) | 修正後は 159 と同じ:左の余白 2px、右 6px(Firefox の別の規則の値)、位置も同じ |
| 撮影 C → D(全構成、en・ja) | 差は `buttons`、`tabs-below` の構成(結論 9 が直った分)、`»` の 1px(パッチ 6 の後半)、about:license の本文の描画の揺れ |
| 撮影 A → D(全構成、en・ja)、Nova 無効の A → D(en) | 差はタブの一覧のボタンの絵、ページの本文、サイドバー(ランチャー、見出し、検索欄)、縦のタブの 1px、about:addons の文字の揺れ(159 と同じ)。Nova 無効でも同じ差なので、すべて Firefox 側の変化 |
| Nova 無効 → 有効(D) | 差は 159 の同じ比較と同程度(ファビコンと Nova だけのアイコンの絵柄、about:addons の Nova だけの案内カード、about:license の本文の描画の揺れ) |
| `scene.py suite`(A → D) | 11 項目すべて同じ |
| `menu_sweep`(D、en・ja) | 両言語とも `out of line: 0` |
| 計算済みスタイル(`styleprobe.py`、D、既定の構成、Nova 無効 → 有効) | 719 の名前、243 が窓にある。表示される要素の差は 0 件。表示されない要素の差は、タブグループの編集のパネルの見出し(結論 11 で直した)と、検索モードの一覧の説明(`extra` の意図した `position: relative`)だけ |
| 撮影 B → C(全構成、en・ja) | 差はブックマークツールバーの間隔(159 に戻った)とその 1px の下の表示のずれ、サイドバーの継ぎ目、縦のタブの 1px。`bare` の差は作り直した Nova のモジュールで、Nova 有効のブックマークツールバーが Nova 無効と同じになった分 |
| 設定を有効にした撮影(`sidebar.updatedBookmarks.enabled`)B → C(en)、C(ja) | 撮影は成功。差は B → C と同じ型 |
| `scene.py suite`(A → C) | `downloads`、`downloads-huge` の 4px(結論 10)、`tabstrip-below` の 95px(結論 9)、`menu-scrollbar` の 1px。D で直った |
| タブグループの編集のパネル(D、編集と作成、Nova 有効・無効) | 各部品の位置と大きさ、パネルの大きさが同じ(編集 272×391px、作成 272×240px) |
| ダウンロードの進み具合(D、Nova 有効・無効、159) | 丸の位置 1188,41 で同じ |
| ブックマークツールバー(159、160 の B と修正後、Nova 有効・無効) | 修正後は 159 と同じ:項目の幅 91.23px、外側の余白 2px、内側 4px、アイコンの右 4px、区切りの幅 9px、`»` 28×24px、ツールバーの高さ 30px、1 行 12 件、空の文の余白 2px |
| タスクバータブの窓(en・ja、最大化、Nova 無効、`appbutton_in_titlebar_autocolor` の Nightly の色) | アプリメニューのボタンは左上 89×22px、サイトのアイコンは x 95、戻るボタンは x 157 で重なりなし。メニューはボタンに付いて開く。ピン留めせずに開いた(`BrowserWindowTracker.promiseOpenWindow` の `taskbartab`) |
| `#ai-window-toggle`(ツールバーに置いて Nova 有効・無効) | 同じ |
| `tab_audio_icon` の音声ボタンの背景(`--button-background-color-ghost-hover`) | 159・160、Nova 有効・無効とも、既定のテーマ `rgba(207, 207, 216, 0.66)`、ダーク `rgba(207, 207, 216, 0.2)` |
| `syntaxcheck`(`firefox-159-2026-12-09` → 最終のコミット、23 ファイル)、`selector_check`、`undefvarcheck`、`private_window_guard`、`taskbartab_root.py --check` | すべて 0 件 |
| `samepattern.py`(各パッチ) | 挙がったモジュールを読み、競合なし(`bookmarks_toolbar_bookmark_labels_hidden` は後で読み込まれ同じ詳細度、`additional_bookmarks_toolbar_below_navbar`、`addonbar_move_*`、`buttons_on_bookmarks_toolbar_old_size_and_appearance` は詳細度が高いか別のプロパティ) |

## 判断が要るもの

なし。

決まったもの:束ねたボタンの余白は 159 に戻す(結論 13)。カスタマイズの画面の密度のボタンは、動くなら戻す(結論 14)。縦のタブの最初のタブの上の余白は戻さない(「Firefox 側の変化」)。

## リリースノートの制限事項(案)

- Windows のタスクバータブの窓には、既定で有効のモジュールは当たるが、既定で無効のオプション(`#main-window` で始まる規則)は当たらず、普通の窓と見た目が異なる場合がある。案は `.work/release/notes-160-2026-12-10.md`。

## 手順とツールの抜け

- パッチ 6 の前半は、160 がブックマークの項目の px をトークンに置き換えた行だけを直し、同じコミットの同じ型の置き換え(ツールバーのボタンの上下、区切り、空の文)を落とした。A → C の撮影の `»` の 1px で見つかった。`samepattern.py` は名前で探すので、値の型は拾わない。px を rem のトークンに置き換えた宣言を一覧にする `tools/remtokens.py` を作り、5.3 で使うようにした。160 の一覧は 16 件で、上の結論 7 と「Firefox 側の変化」にすべて仕分けた。
- 結論 9 は、詳細度を保つと書いたツールが `:root` の分を足していた。suite の `tabstrip-below` で見つかった。ツールの書き方を直し、説明に理由を書いた。
- 結論 10・11 は撮影の画面にない部品で、Nova 有効と無効の比べ方が撮影と suite だけだった。`styleprobe.py` に `--pref`(Nova 無効の記録)と `compare --hidden`(閉じたパネルの要素の差)を足し、Nova のモジュールを作り直したら比べるよう 5.4 に書いた。
- 「Nova 無効に値がない」一覧は、前の版から増えた分だけを見ていた。全体を生成ファイルと `extra` の規則と突き合わせる `tools/nova_uncovered.py` を作り、5.4 で使うようにした(`be40b9b`。結論 12)。
- Nova 有効と無効の比べ方は、撮影の画面と起動直後の窓の要素だけで、パネルを開いたときやタブグループ・分割表示・通知バーを出したときを見ていなかった。結論 12 の差はすべてここにあった。場面を作って全要素を比べる `tools/visual/nova_scenes.js` と `nova_scenes_compare.py` を作り、5.4 で使うようにした(`31f829d`)。

## 未確認・判断待ち

なし。

## 作業時間

調査のセッション:2026-12-09 20:10〜22:30(UTC)、約 2 時間 20 分(うち check-step 約 8 分、撮影・suite・menu_sweep 約 85 分、作り直したモジュールの撮影 約 9 分)。
修正・確認のセッション:2026-12-09 22:26〜2026-12-10 03:40(UTC)、約 5 時間 15 分。密度のボタン:2026-12-10 07:26〜07:32(UTC)、約 6 分(うち check-step 3 回 約 41 分、撮影・suite・menu_sweep 約 90 分、実機の計測 約 40 分)。

## 機械チェックの仕分け

初回は `.work/out/firefox-160.0.1-pre`(タグ `7717d8d` の CSS)、修正後は `.work/out/firefox-160.0.1`(`519911f` の CSS。`c3b5086` の結果との違いは `prefscope.txt` で、結論 11 の規則が使う名前だけ)。どちらも 160.0.1 のツリー。生データを `analysis/raw/firefox-160/`(初回)と `on-work/`(修正後)に写した。

| 項目 | 出どころ | 扱い | メモ |
| --- | --- | --- | --- |
| `.urlbarView-quickSuggestContextualOptIn-one-off-container` | checks:gone | パッチ | 160 で消えた(文脈のオプトインの行の廃止)。タグの生成ファイルが参照していた。パッチ 1 で作り直し、修正後の実行には出ない |
| `[sidebar-ongoing-animations` | checks:gone | パッチ | 160 で消えた。タグの生成ファイルが参照していた。パッチ 1 で作り直し、修正後の実行には出ない |
| `#sidebar-container` | checks:layout | 影響なし | `overflow: clip`(並べ替えのアニメーション用)が消えた。`sidebar_show_on_hover` はこの箱を `display: none` にするだけ。生成ファイルの分は Nova 有効のときだけで、Nova 無効 → 有効の撮影で同じ |
| `.urlbarView-row-inner` | checks:layout | 影響なし | 消えた `display: block` は文脈のオプトインの行(廃止)を折り返すときの規則。`ac_popup_item_title_visible_on_hover_only` は行の中の題名を隠すだけで、行の配置に依らない。生成ファイルと `nova_classic_appearance_extra` の分は Nova 有効のときだけで、suite の `urlbar-rows` と Nova 無効 → 有効の撮影で同じ |
| `--button-background-color-ghost-active` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-background-color-ghost-hover` | vardiff:borrowed | 影響なし | `tab_audio_icon` が音声ボタンの背景に使う。実機で計算値を比べた:159・160 とも、Nova 有効・無効とも、既定のテーマで `rgba(207, 207, 216, 0.66)`、ダークで `rgba(207, 207, 216, 0.2)`。ほかは生成した Nova のモジュールだけが使う |
| `--button-background-color-menu` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-border-color-active` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-border-color-destructive-active` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-border-color-disabled` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-border-color-hover` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-border-color-primary-active` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color-active` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color-destructive-active` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color-disabled` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color-primary-disabled` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color-primary-hover` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color-primary-selected` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--smartbar-outline` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--uei-button-bgcolor` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbarview-result-button-selected-background-color` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-padding-inline` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--select-min-height` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--space-large` | vardiff:borrowed | 影響なし | 既存のトークンの値は 159 と同じ(`tokens-shared.css`)。新しい px の定義は about:welcome などのオンボーディングの画面だけで、CCSS のモジュールは読み込まれない。生成ファイルの分は Nova 有効のときだけ |
| `--space-medium` | vardiff:borrowed | 影響なし | 既存のトークンの値は 159 と同じ(`tokens-shared.css`)。新しい px の定義は about:welcome などのオンボーディングの画面だけで、CCSS のモジュールは読み込まれない。生成ファイルの分は Nova 有効のときだけ |
| `--space-small` | vardiff:borrowed | 影響なし | 既存のトークンの値は 159 と同じ(`tokens-shared.css`)。新しい px の定義は about:welcome などのオンボーディングの画面だけで、CCSS のモジュールは読み込まれない。生成ファイルの分は Nova 有効のときだけ |
| `--space-xxsmall` | vardiff:borrowed | 影響なし | 既存のトークンの値は 159 と同じ(`tokens-shared.css`)。新しい px の定義は about:welcome などのオンボーディングの画面だけで、CCSS のモジュールは読み込まれない。生成ファイルの分は Nova 有効のときだけ。値は同じだが、160 で Firefox がブックマークツールバーの `2px` / `4px` をこのトークンと `--space-xsmall` に置き換え、ブラウザーのウィンドウ(文字 12px)では 1.5px / 3px になった。ブックマークの項目、ツールバーのボタンの上下、区切り、空の文の余白はパッチ 6 で、ツールバーの束ねたボタンの左右の余白はパッチ 11 で 159 の値に戻した |
| `--urlbarview-padding` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbarview-row-padding-inline` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--background-color-box` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--background-color-canvas` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--badge-text-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--badge-text-color-filled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-background-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-background-color-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-background-color-ghost` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-background-color-ghost-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-background-color-menu-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-background-color-menu-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-background-color-muted-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-border-color-primary-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-border-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-icon-fill` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color-destructive` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color-destructive-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color-menu-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color-primary` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color-primary-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--content-search-handoff-ui-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--input-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--input-color-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--input-color-background-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--input-color-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--input-text-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-background-color-critical` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-background-color-success` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-background-color-warning` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-icon-container-border-radius-end-end` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-icon-container-border-radius-end-start` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-icon-container-border-radius-start-end` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-icon-container-border-radius-start-start` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-icon-container-padding-offset` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--newtab-background-card` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--newtab-background-color-secondary` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--page-nav-button-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--page-nav-button-background-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--page-nav-button-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--page-nav-button-text-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--panel-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--panel-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--panel-border-radius` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--panel-padding` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--panel-separator-padding` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--panel-text-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--promo-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--tab-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--tab-background-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--tab-border-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--tab-border-color-selected-trailing` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--text-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--toggle-dot-background-color-on-pressed` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--toolbar-field-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--toolbar-field-background-color-focus` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--toolbarbutton-background-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--toolbarbutton-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--toolbarbutton-outline-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--toolbarbutton-outline-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--toolbarbutton-outline-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--toolbarbutton-outline-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--toolbox-background-gradient` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--uei-button-active-bgcolor` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--uei-button-hover-bgcolor` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbar-box-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbar-box-background-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbar-box-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbar-inner-border-radius` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbarview-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbarview-result-button-hover-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbarview-result-button-hover-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--badge-padding-inline` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-background-color-primary-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-border-color-destructive` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-border-color-primary` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-font-size` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-font-size-small` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-gap-split` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-min-height-small` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-outer-padding-block-end` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-outer-padding-block-start` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-padding` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-padding-inline-small` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-size-icon-small` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color-menu-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--button-text-color-menu-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--card-gap` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--card-gap-article` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--card-padding` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--input-color-space-padding-inline` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--main-margin-start` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-close-margin-block-start` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-container-padding-block` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-container-padding-inline` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-content-padding-block` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-icon-container-margin-block-start` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-icon-container-padding` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--message-bar-icon-container-padding-block-start` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--page-nav-button-padding` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--page-nav-button-padding-small` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--panel-item-button-padding-inline-start` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--panel-item-button-padding-inline-start-offset` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--panel-list-box-shadow` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--panel-separator-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--select-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--select-font-size` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--select-font-size-small` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--select-min-height-small` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--select-padding-block` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--select-space-inline` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--select-space-inline-small` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--sidebar-launcher-button-padding-inline` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--sidebar-width` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--splitter-width` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--tab-container-margin-inline-pinned-expanded` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--tab-margin-inline-inner` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--toolbarbutton-icon-fill` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbar-background-border-focused` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbar-background-outline-focused` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbar-basic-component-size` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbar-component-gap` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbar-icon-padding` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbar-input-container-padding` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbarview-favicon-margin-end` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbarview-icon-margin-end` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbarview-margin-block` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbarview-margin-inline` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbarview-row-gutter` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--urlbarview-row-padding-block` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(160.0.1 のツリーから作り直した、パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `#category-experimental` | jshidden | 影響なし | 同じ JS の行に 160 で新しい設定の参照が加わっただけ。カテゴリーを隠すモジュールは表示の切り替えに関係なく `display: none`(152 と同じ判断) |
| `#category-more-from-mozilla` | jshidden | 影響なし | `#category-experimental` と同じ |
| `#sidebar-header` | jshidden | 影響なし | 159 と同じ(旧サイドバーの見出し。`sidebar.revamp` が既定で有効なので JS が隠す)。`sidebar_appearance_*` の 160 の見出しには、`#sidebar-panel-header` の規則を足した(パッチ 4) |
| `browser.theme.native-theme` | ledger:unresolved | 誤検出 | 158・159 と同じ。既定値がない |
| `#sidebar-header` | pref:sidebar.updatedBookmarks.enabled:jshidden | 影響なし | 159 と同じ分岐(正式版では無効、台帳)。設定を有効にした撮影(B → C)で確かめた |
| `--animatable-image-frame-dimension` | vardiff:borrowed | 影響なし | 修正後の実行(160.0.1 のツリー)にだけ出る。生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--panel-list-padding-block` | vardiff:overridden | 影響なし | 修正後の実行(160.0.1 のツリー)にだけ出る。生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--panel-padding-block` | vardiff:borrowed | 影響なし | 修正後の実行(160.0.1 のツリー)にだけ出る。生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--smartbar-outline-color` | vardiff:overridden | 影響なし | 修正後の実行(160.0.1 のツリー)にだけ出る。生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--smartbar-outline-width` | vardiff:overridden | 影響なし | 修正後の実行(160.0.1 のツリー)にだけ出る。生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--tab-close-button-overhang` | vardiff:overridden | 影響なし | 修正後の実行(160.0.1 のツリー)にだけ出る。生成した Nova のモジュールだけが使い、Nova 有効のときだけ Nova 無効の値を入れる(パッチ 1)。縦のタブの最初のタブの上の余白は Nova 有効・無効とも 4px(159 は 3px)で、Nova 無効でも同じ Firefox 側の変化(閉じるボタンの縁が切れない幅。戻さないと決めた) |
| `--tab-padding-block-end` | vardiff:overridden | 影響なし | 修正後の実行(160.0.1 のツリー)にだけ出る。生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--tab-padding-block-start` | vardiff:overridden | 影響なし | 修正後の実行(160.0.1 のツリー)にだけ出る。生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--toolbarbutton-icon-dimension` | vardiff:borrowed | 影響なし | 修正後の実行(160.0.1 のツリー)にだけ出る。生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--toolbarbutton-icon-fill-disabled` | vardiff:borrowed | 影響なし | 修正後の実行(160.0.1 のツリー)にだけ出る。生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
| `--toolbarbutton-outline-color-disabled` | vardiff:overridden | 影響なし | 修正後の実行(160.0.1 のツリー)にだけ出る。生成した Nova のモジュールだけが使う。Nova 有効のときだけ Nova 無効の値を入れる(パッチ 1)。Nova 無効 → 有効の撮影(C)と `scene.py suite` で確かめた |
