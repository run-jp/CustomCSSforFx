# Firefox 160 → 161

手順書 `docs/agent-procedure.ja.md` で進めている。調査(セッション 1)と修正・実機確認(セッション 2)まで。ブランチ `fix161`(push していない)。

A = Firefox 160.0.1 + `firefox-160-2026-12-10`(`fd4e7ea`)、B = Firefox 161.0.1 + 同じタグ。撮影は作業フォルダーの `run-161`(`a-en`、`a-ja`、`b-en`、`b-ja`、Nova 無効の `aoff-en` / `boff-en`、`suite/`、`sweep-b-en`、`sweep-b-ja`、`chromeurls.txt`、CustomCSSforFx なしの縦のタブ `bare-a-en` / `bare-b-en`)。静的チェックは `.work/out/firefox-161`(160.0.1 → 161.0.1 のツリー)。修正後の撮影は `run-161c`(A、B、C = 161.0.1 + `1c3d27f`、D = 161.0.1 + `b67f3ae`。en・ja、Nova 無効、`--pref` の撮影、`suite/`、`sweep-c-*`、`probe-*`、`selcheck.txt`)、修正後の静的チェックは `.work/out/firefox-161-fix`。

## 結論

- **確定(すべて修正した。下の「パッチ」と「実機確認」)**
  1. **ツールバーの端の余白**:161 は `browser-shared.css` に `--toolbar-edge-padding: 4px` を足し、ナビゲーションツールバーの最初と最後の項目の外側を広げた(`toolbarbuttons.css` の `--toolbar-end-edge-padding`)。既定の構成で、ナビゲーションツールバーの項目が 2px 右にずれ(実機:戻るボタン x 36 → 38)、アドレスバーが狭くなり、候補の一覧も 2px ずれる(suite の `urlbar-rows`:行 x 252 → 254、幅 852 → 850)。どの構成の撮影にも出る。既定で有効のモジュールで 160 の位置に戻す。
  2. **ダウンロードのパネルの項目**:161 は `downloads.inc.css` などで `--downloads-item-font-size-factor`(0.9)をやめ、`--font-size-small` と `--space-*` にした。実機(Nova 有効・無効とも同じ):詳細の文字 10.8px → 12px、上の余白 4px → 3px、下の余白 1.2px → 0、項目の高さ 48.2px → 48px。既定で有効のモジュールで 160 の値に戻す。進み具合の帯の上下(5px 1px → 6px 1.5px)も同じ扱い。
  3. **Nova のモジュールの作り直し**:`nova_classic_appearance.css` が 161 でなくなった `--downloads-item-font-size-factor` を使う(`undefvarcheck` 1 件)。Firefox が読まなくなった `--tab-context-line-block-offset` も書く。161.0.1 のツリーから作り直すと差分は chrome 側 +350 / −116 行、content 側 +32 / −28 行(コンテナーのタブの線、サイドバーの開閉のアニメーション、分割表示など)。作り直したあと、5.4 の Nova 有効と無効の比較(`styleprobe --pref`、`nova_scenes.js`)が要る。
  4. **縦のタブでアプリメニューのボタンが左端のボタンに重なる**(`appbutton_in_titlebar`):161 は縦のタブのナビゲーションツールバーの並びを直し、左端がサイドバーのボタン、戻る、進むになった(CustomCSSforFx なしでも 160 と 161 で並びが違う。`bare-*-en`)。タイトルバーに出る「Firefox」のボタンがサイドバーのボタンと戻るボタンの半分を覆う。160 でも左端の 2 つのボタンを覆っていた(前の版からの崩れ)。

- **疑い(すべて確かめ、要るものを直した)**
  5. **px → rem の置き換えで小さくなる箇所の残り**(`remtokens.py` 9 件。上の 2 以外):ライブラリーの窓のダウンロードの一覧(`allDownloadsView.inc.css`:アイコンの外側 8px 13px → 6px 12px、ボタンの余白 12px → 9px と 8px → 6px、詳細の文字と余白)、ダウンロードのブロックの画面(`download-blockedStates.css`:25px → 24px、21.5px → 18px、題の文字)、履歴の消去の窓(`sanitizeDialog_v2.css`:項目の上下 8px → 6px、最後の欄の下 16px → 6px 3px)。実機の寸法はまだ測っていない。
  6. **Nova 有効で値が戻らない宣言**(`nova_uncovered.py`):160 の 102 件 / 56 セレクター → 161 の 116 件 / 66 セレクター。増えたのは、サイドバーの開閉の切り替えのアニメーション(`:active-view-transition-type(content-corner-*)`)、サイドバーのピン留めの案内(`sidebar-pins-promo.css`)、分割表示のコンテナーのタブの右の余白(`tab-split-view-wrapper[hascontainertab]`)、アドレスバーの候補のコンテナーの札の選択時の `fill`。Nova だけの部品か `extra` で扱うものかは未仕分け。
  7. **Nova 無効の撮影の A → B が 16 ケース中 13 ケースで判定できていない**:161 の Nova 無効の窓に、Firefox の遠隔のお知らせ(Nova 無効の終了予告の通知バー。Firefox の中の文字列ではない)が出て、ページが下にずれた。出なかった `default`、`dark`、`alpenglow` は Nova 有効と同じ差だけ。撮影用の設定でお知らせを止めて撮り直す。
  8. **台帳の候補**(`prefledger.txt` の「台帳にない候補」):`browser.highlightToSearch.featureGate`(選択した文字の操作パネル `#selection-shortcut-action-panel`。正式版は無効)、`browser.urlbar.unifiedSearchButton.always`(Nightly だけ有効。`.searchmode-switcher`、`#identity-box` などの表示が変わる)、`browser.ipProtection.features.siteInclusions`(正式版で有効に。IP 保護のパネル)、`browser.highlightToSearch.detectPageMenus`、`browser.smartwindow.location.enabled`。UI に関わるものを台帳に足して check-step をやり直す。
  9. **`browser.tabs.groups.alternateMenu` が正式版で有効になった**(release-flip):アプリメニューに「Tab groups」(`#appMenu-tab-groups-button`)が出る。アイコンは `appbutton_popup_icons` にあり、撮影でも付いている。`menu_sweep` は両言語とも `out of line: 0`、項目の増減なし。サブビューの中身(タブグループの一覧)は未確認。

  10. **ツールバーのアイコンの色**(最終撮影で見つけた):161 は `--toolbarbutton-icon-fill` を固定の灰色 `light-dark(var(--color-gray-70), var(--color-gray-0))` から `light-dark(color-mix(in srgb, currentColor 69%, transparent), currentColor)` に変えた(`tokens-shared.css`、`tokens-platform.css`。Nova の分岐の外なので Nova 無効でも同じ)。既定の構成ではほぼ同じ色だが、文字の色を濃くする色のプリセット(`transparent`)では、ブックマークの既定のファビコンなどが 160 より濃くなる(暗い画素 (91,91,102) → (52,52,62))。縦のタブのサイドバーのランチャーの星のボタンも同じ。既定で有効の新しいモジュール `toolbar_icons_old_color` で 160 の値に戻した。同じ版で変わったほかのトークン(`tokendiff.py`)は、`--button-text-color-ghost*` の `inherit` → `currentColor`(ブラウザーの窓では `color` にしか使われず、結果は同じ。`fill` と `background-color` に使うのは新しいタブのページだけ)、ハイコントラストだけのもの、Nova の分岐の中のもの(Nova のモジュールが戻す)で、直すものはない。pdf.js の表示と印刷のプレビューのページ送りも新しい値を使うが、CustomCSSforFx はそこの文字の色を変えず、既定の色との差は青の 6/255 だけなので扱わない。

- **判断が要る**:なし。

- **Firefox 側の変化(修正なし)**
  - アプリメニューの「Tab groups」(上の 9)。
  - 履歴のサブビューの一覧の下に 32px の空き(CustomCSSforFx なしでも同じ)。`menus` の構成では、160 で履歴のパネルにスクロールバーが出て一覧が切れていたのが、161 では全部見える。
  - about:license の本文、about:preferences のボタンのアクセスキーの下線。
  - 縦のタブのナビゲーションツールバーの並び(上の 4 の前半)。
  - オプションをすべて外す `bare` の構成と、オプションを選び直す `my-local-setup` では、既定で有効のモジュール(`toolbars_old_padding`、`toolbar_icons_old_color`)も外れるので、端の余白とアイコンの色は 161 のまま(160 で同じ扱い)。

## パッチ

| # | 内容 | ファイル | コミット |
| --- | --- | --- | --- |
| 1 | ナビゲーションツールバーとタブ列の端の余白を 160 に(結論 1。縦のタブでも) | `toolbars_old_padding` | `7389107`、`e7b58b6`(何にも当たらないクラスを消した) |
| 2 | ダウンロードのパネル、ブロックの画面、ライブラリーと about:downloads の一覧、履歴の消去の窓の寸法と、ダウンロードのボタンの印の色を 160 に(結論 2・5) | 新しい `downloads_old_sizes`(userChrome)、`downloads_old_sizes_content`(userContent) | `8ccf71a` |
| 3 | Nova のモジュールを 161.0.1 のツリーから作り直す(結論 3) | `nova_classic_appearance`、`_content` | `628df7b` |
| 4 | サイドバーの開閉のときの Nova の角と枠、サイドバーのピン留めの案内のアイコン(結論 6) | `nova_classic_appearance_extra` | `5318473` |
| 5 | 縦のタブでアプリメニューのボタンがナビゲーションツールバーの項目に重ならない(結論 4) | `appbutton_in_titlebar`、`_icon_only`(`_label_and_icon` は `_icon_only` を読み込む) | `89c7500` |
| 6 | タブグループの一覧の「New Group」にアイコン(結論 9。グループの色の丸と文字の位置がそろう) | `appbutton_popup_icons`、`_colorized` | `1c3d27f` |
| 7 | ツールバーのアイコンの色を 160 の灰色に(結論 10) | 新しい `toolbar_icons_old_color` | `b67f3ae` |

ツールと手順書:撮影用の設定で遠隔のお知らせを止める(`9d6514b`)、撮影の前に検索エンジンのアイコンを待つ・`check-step.sh` が使わなかったキャッシュを消す(`4829a98`)、台帳に 4 件(`cf1d63e`)、`tokendiff.py`(`8756eb7`)、長い実行の進め方(`543c2a0`、下の「手順とツールの抜け」)。

## 実機確認

| 確認 | 結果 |
| --- | --- |
| 端の余白(`scene.py`、タイトルバーの有無) | 戻るボタン x 36、アドレスバー x 248.6 で A と同じ |
| ダウンロード(パネル、ブロックの画面、ライブラリー、about:downloads、履歴の消去の窓。Nova 有効・無効) | 測ったすべての位置と大きさが A と同じ。履歴の消去の窓のチェックボックスの幅だけ 194 → 196.98px(Firefox が文字列を変えた分) |
| 縦のタブのアプリメニューのボタン | ボタンは x 0、ナビゲーションツールバーの最初の項目は x 95(アイコンだけのとき 45)。重ならない |
| Nova の作り直し | `undefvarcheck` 0、`oldvars` 0、`syntaxcheck` 0。`nova_scenes.js`(水平と縦のタブ)の Nova 無効 → 有効の差は 160 で残すと決めた 2 件だけ(タブグループのプレビューのパネルの余白、通知バーのアイコンの 1px)。分割表示のコンテナーの線も同じ。サイドバーの開閉の動きとピン留めの案内は撮れず、実機の見た目は確かめていない(計算済みスタイルの規則の当たりだけ) |
| タブグループの一覧(アプリメニュー、全タブの一覧) | Nova 有効・無効で同じ。「New Group」の文字がグループ名とそろう |
| 撮影 A → B と A → C(全構成、en・ja、Nova 無効の en) | A → B にあって A → C で消えた画面:ツールバーの端(全構成)、about:addons、securepage。A → C にだけある画面はなし。残る差は Firefox 側の変化(アプリメニューの「Tab groups」、about:license の本文、about:preferences のアクセスキーの下線)、縦のタブの並び(結論 4)、`bare` と `my-local-setup`(上の「Firefox 側の変化」)と、結論 10 |
| 撮影 C → D(全構成、en・ja)、A → D(en・ja、Nova 無効の en) | C → D の差は `transparent` のアイコンの色(A と同じに戻った)と縦のタブのサイドバーの星のボタン、about:license の描画の揺れだけ。A → D の画面の一覧は A → C から `transparent` の 2 画面が消えたもの |
| Nova 無効 → 有効(A、C、D の撮影) | 差の量は同程度(約 69〜70 万画素。ファビコンと Nova だけのアイコンの絵柄、about:addons の案内、本文の描画の揺れ) |
| 同じ版での撮り直し(C と C2、en) | 差は about:addons の文字の揺れだけ |
| suite(A → B → C、A → D) | A → C、A → D とも 11 の測定がすべて同じ |
| menu_sweep(C、en・ja) | `out of line: 0` |
| 計算済みスタイル(`styleprobe.py`、既定の構成) | A → C:表示される要素の値の差 0 件(C にだけある名前は今回の規則のもの)。C の Nova 無効 → 有効:表示される要素の差 0 件、表示されない要素の差は 160 で残すと決めた 3 件 |
| `selector_check.js`(C) | `selector-check: 0`、`shadow-cross: 0` |
| `check-step.sh`(`b67f3ae` を含む最終、`.work/out/firefox-161-fix`) | 終了コード 0。台帳にない候補は 3 件で、どれも UI を切り替えない(`browser.smartwindow.location.enabled` は位置情報の取得だけ、ほか 2 件はレイアウトとフォームの内部) |
| `deadcheck.py` | 新しい名前は `icon-foxy`(実行時に付くクラス。生きている)だけ。`toolbaritem-menu-buttons` は消した |

### Nova 無効の見た目と設定

- 161.0.1 のソースに `browser/themes/shared/urlbar/view-proton.css` があり、`browser/themes` と `toolkit/themes` の 226 ファイルに `-moz-pref("browser.nova.enabled")` の分岐が残る(`not` の分岐 56 か所)。160.0.1 と同じ数。
- `firefox.js` は `pref("browser.nova.enabled", true)` でロックなし。Nova 無効の撮影(`--pref browser.nova.enabled=false`)も撮れた。
- 161 の既定:`sidebar.revamp` true、`sidebar.verticalTabs` false、`browser.taskbarTabs.enabled` true(Windows)、`browser.mini-window.enabled` true、`browser.tabs.groups.alternateMenu` true(160 は false)、`browser.settings-redesign.enabled` true でロック。

### タスクバータブの窓

161 でタスクバータブの窓を開き(`BrowserWindowTracker.promiseOpenWindow` の `taskbartab`、最大化)、160 と比べた。アプリメニューのボタン 89×22px、戻るボタン x 117、アドレスバー x 340 で 160 と同じ(上の 1 の端の余白はこの窓では出ない)。`taskbartab_root.py --check` は 0 件。

### 外部の報告(7 章)

| 確認先 | 結果 |
| --- | --- |
| `Aris-t2/CustomCSSforFx` の Issues と Discussions | 160 の照合のあとに新しい投稿・更新なし(最新は Issue `Aris-t2/CustomCSSforFx#797` の 2026-11-15、Discussion `Aris-t2/CustomCSSforFx#722` の 2026-12-03) |
| この fork の Discussions | 投稿なし |
| `r/FirefoxCSS`(Edge で読んだ) | 最新は 23 日前の「making firefox 160 look like firefox 29」(160 で確認済み)。161 の期間の投稿なし |

## 手順とツールの抜け

- 撮影用の設定が Firefox の遠隔のお知らせを止めていなかった。Nova 無効の 161 で通知バーが出て、撮影が判定できなくなった(結論 7)。`user.js` でお知らせの提供元を止めた。
- アドレスバーの検索の切り替えのボタンの絵(検索エンジンのアイコンか虫めがねか)が、読み込みの早さで撮影ごとに変わった。撮影の前にアイコンの読み込みを待つ(`vislib.py`)。
- `check-step.sh` のキャッシュ(`.work/cache/resolved-*`、1 つ約 60 MB)が実行のたびに増えた。完了した実行が使わなかった項目を消す(初回 17 件)。
- デザイントークンの値の変化(結論 10)を拾う静的チェックがなく、最終撮影で初めて見つかった。`tokendiff.py` を足し、5.1 の手順に入れた。
- 2 時間半の撮影を軽いモデルのサブエージェントにバックグラウンドで実行させたところ、撮影は終わったのに報告が返らず、約 1 時間何もしないまま止まった。10 分を超える実行は自分でバックグラウンドで始め、サブエージェントには終わった出力の要約だけを前景で頼む(手順書 4 章、`check-runner.md`)。

## 未確認・判断待ち

なし。

## 作業時間

調査のセッション:2026-12-10 07:37〜09:45(UTC)、約 2 時間 8 分(うち check-step 約 8 分、撮影・suite・menu_sweep 約 63 分、r/FirefoxCSS の読み取りとディスクの整理の待ち 約 45 分)。

修正のセッション:2026-12-10 09:44〜15:45(UTC)、約 6 時間(うち最終撮影と測定 約 2 時間、報告が返らないまま止まっていた分 約 1 時間、修正後の撮り直しと check-step 約 40 分、Edge の終了とキャッシュの削除の待ち 約 1 時間 20 分)。
