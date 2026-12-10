# Firefox 160 → 161

手順書 `docs/agent-procedure.ja.md` で進めている。調査(セッション 1)まで。修正は未着手。

A = Firefox 160.0.1 + `firefox-160-2026-12-10`(`fd4e7ea`)、B = Firefox 161.0.1 + 同じタグ。撮影は作業フォルダーの `run-161`(`a-en`、`a-ja`、`b-en`、`b-ja`、Nova 無効の `aoff-en` / `boff-en`、`suite/`、`sweep-b-en`、`sweep-b-ja`、`chromeurls.txt`、CustomCSSforFx なしの縦のタブ `bare-a-en` / `bare-b-en`)。静的チェックは `.work/out/firefox-161`(160.0.1 → 161.0.1 のツリー)。

## 結論

- **確定(未修正)**
  1. **ツールバーの端の余白**:161 は `browser-shared.css` に `--toolbar-edge-padding: 4px` を足し、ナビゲーションツールバーの最初と最後の項目の外側を広げた(`toolbarbuttons.css` の `--toolbar-end-edge-padding`)。既定の構成で、ナビゲーションツールバーの項目が 2px 右にずれ(実機:戻るボタン x 36 → 38)、アドレスバーが狭くなり、候補の一覧も 2px ずれる(suite の `urlbar-rows`:行 x 252 → 254、幅 852 → 850)。どの構成の撮影にも出る。既定で有効のモジュールで 160 の位置に戻す。
  2. **ダウンロードのパネルの項目**:161 は `downloads.inc.css` などで `--downloads-item-font-size-factor`(0.9)をやめ、`--font-size-small` と `--space-*` にした。実機(Nova 有効・無効とも同じ):詳細の文字 10.8px → 12px、上の余白 4px → 3px、下の余白 1.2px → 0、項目の高さ 48.2px → 48px。既定で有効のモジュールで 160 の値に戻す。進み具合の帯の上下(5px 1px → 6px 1.5px)も同じ扱い。
  3. **Nova のモジュールの作り直し**:`nova_classic_appearance.css` が 161 でなくなった `--downloads-item-font-size-factor` を使う(`undefvarcheck` 1 件)。Firefox が読まなくなった `--tab-context-line-block-offset` も書く。161.0.1 のツリーから作り直すと差分は chrome 側 +350 / −116 行、content 側 +32 / −28 行(コンテナーのタブの線、サイドバーの開閉のアニメーション、分割表示など)。作り直したあと、5.4 の Nova 有効と無効の比較(`styleprobe --pref`、`nova_scenes.js`)が要る。
  4. **縦のタブでアプリメニューのボタンが左端のボタンに重なる**(`appbutton_in_titlebar`):161 は縦のタブのナビゲーションツールバーの並びを直し、左端がサイドバーのボタン、戻る、進むになった(CustomCSSforFx なしでも 160 と 161 で並びが違う。`bare-*-en`)。タイトルバーに出る「Firefox」のボタンがサイドバーのボタンと戻るボタンの半分を覆う。160 でも左端の 2 つのボタンを覆っていた(前の版からの崩れ)。

- **疑い・未確認**
  5. **px → rem の置き換えで小さくなる箇所の残り**(`remtokens.py` 9 件。上の 2 以外):ライブラリーの窓のダウンロードの一覧(`allDownloadsView.inc.css`:アイコンの外側 8px 13px → 6px 12px、ボタンの余白 12px → 9px と 8px → 6px、詳細の文字と余白)、ダウンロードのブロックの画面(`download-blockedStates.css`:25px → 24px、21.5px → 18px、題の文字)、履歴の消去の窓(`sanitizeDialog_v2.css`:項目の上下 8px → 6px、最後の欄の下 16px → 6px 3px)。実機の寸法はまだ測っていない。
  6. **Nova 有効で値が戻らない宣言**(`nova_uncovered.py`):160 の 102 件 / 56 セレクター → 161 の 116 件 / 66 セレクター。増えたのは、サイドバーの開閉の切り替えのアニメーション(`:active-view-transition-type(content-corner-*)`)、サイドバーのピン留めの案内(`sidebar-pins-promo.css`)、分割表示のコンテナーのタブの右の余白(`tab-split-view-wrapper[hascontainertab]`)、アドレスバーの候補のコンテナーの札の選択時の `fill`。Nova だけの部品か `extra` で扱うものかは未仕分け。
  7. **Nova 無効の撮影の A → B が 16 ケース中 13 ケースで判定できていない**:161 の Nova 無効の窓に、Firefox の遠隔のお知らせ(Nova 無効の終了予告の通知バー。Firefox の中の文字列ではない)が出て、ページが下にずれた。出なかった `default`、`dark`、`alpenglow` は Nova 有効と同じ差だけ。撮影用の設定でお知らせを止めて撮り直す。
  8. **台帳の候補**(`prefledger.txt` の「台帳にない候補」):`browser.highlightToSearch.featureGate`(選択した文字の操作パネル `#selection-shortcut-action-panel`。正式版は無効)、`browser.urlbar.unifiedSearchButton.always`(Nightly だけ有効。`.searchmode-switcher`、`#identity-box` などの表示が変わる)、`browser.ipProtection.features.siteInclusions`(正式版で有効に。IP 保護のパネル)、`browser.highlightToSearch.detectPageMenus`、`browser.smartwindow.location.enabled`。UI に関わるものを台帳に足して check-step をやり直す。
  9. **`browser.tabs.groups.alternateMenu` が正式版で有効になった**(release-flip):アプリメニューに「Tab groups」(`#appMenu-tab-groups-button`)が出る。アイコンは `appbutton_popup_icons` にあり、撮影でも付いている。`menu_sweep` は両言語とも `out of line: 0`、項目の増減なし。サブビューの中身(タブグループの一覧)は未確認。

- **判断が要る**:なし。

- **Firefox 側の変化(修正なし)**
  - アプリメニューの「Tab groups」(上の 9)。
  - 履歴のサブビューの一覧の下に 32px の空き(CustomCSSforFx なしでも同じ)。`menus` の構成では、160 で履歴のパネルにスクロールバーが出て一覧が切れていたのが、161 では全部見える。
  - about:license の本文、about:preferences のボタンのアクセスキーの下線。
  - 縦のタブのナビゲーションツールバーの並び(上の 4 の前半)。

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

- 撮影用の設定が Firefox の遠隔のお知らせを止めていない。Nova 無効の 161 で通知バーが出て、撮影が判定できなくなった(上の 7)。
- アドレスバーの検索の切り替えのボタンの絵(検索エンジンのアイコンか虫めがねか)が、読み込みの早さで撮影ごとに変わる(A の英語版は虫めがね、B の英語版と A の日本語版は Google のアイコン、など)。撮影の前にアイコンの読み込みを待つ。
- `check-step.sh` のキャッシュ(`.work/cache/resolved-*`、1 つ約 60 MB)が実行のたびに増え、消さないままだった。古い組み合わせを自動で消す。

## 未確認・判断待ち

上の 5〜9。

## 作業時間

調査のセッション:2026-12-10 07:37〜09:45(UTC)、約 2 時間 8 分(うち check-step 約 8 分、撮影・suite・menu_sweep 約 63 分、r/FirefoxCSS の読み取りとディスクの整理の待ち 約 45 分)。
