# Firefox 140 → 141(やり直し)

2026-10-25 / 手順書 `docs/agent-procedure.ja.md`(第2版)で実施。master への反映とタグは 2026-12-03

## 結論

- **重さ:中。** v4.7.5 は 141 向けの修正を含むが、ピン留めタブの移動に追いついていない箇所が残っていた。
- **master パッチ 3 本**(タグ `firefox-141-2026-12-03`)
  1. `#pinned-tabs-container` への追従(4 ファイル 25 か所、ほか 2 ファイル)。本家 Issue Aris-t2/CustomCSSforFx#771。
  2. `tabs_multiple_lines.css` のスクロールボタン非表示をタブ列に限定。本家 Issue Aris-t2/CustomCSSforFx#786(v4.7.5 自体の不具合)。
  3. Windows のタイトルバーボタン(最小化・最大化・閉じる)の色。
- 141 は Firefox 側で CSS の一斉整形(prettier)が入った段。生の差分は大半が書式の変化なので、新しく作った `cssdiff.py`(書式の違いを除いた比較)で読んだ。

## 台帳

| pref | 正式版 | Nightly | 段階 |
| --- | --- | --- | --- |
| `sidebar.revamp` | false | false | off |
| `sidebar.revamp.round-content-area` | false | true | nightly-on(CCSS に関係する部分なし) |
| `browser.profiles.enabled` | false | true | nightly-on(CCSS に関係する部分なし) |
| `browser.privatebrowsing.felt-privacy-v1` | false | false | off |
| `security.certerrors.felt-privacy-v1` | false | false | off |
| `browser.theme.native-theme` | false | false | off |

候補として出た `browser.ml.chat.*`(AI チャットのメニュー)と `browser.urlbar.showDebuggingIcons`(開発用)は、CCSS の UI に関係しないので載せない。

## 見つかった変更と対応

| 変更 | 見つけ方 | CCSS への影響 | 対応 |
| --- | --- | --- | --- |
| 横置きのピン留めタブが `#tabbrowser-arrowscrollbox` の中から、隣の `#pinned-tabs-container` に移った | マークアップの差分を読んで(3.3)。機械チェックでは出ない | `> #tabbrowser-arrowscrollbox > .tabbrowser-tab` の形のルール(区切り線、選択タブ、テーマ)がピン留めタブに当たらない(Aris-t2/CustomCSSforFx#771) | パッチ 1:`:is(#tabbrowser-arrowscrollbox, #pinned-tabs-container)` に書き換え(`tools/pinned_tabs_container.py`) |
| ピン留めタブの後ろの 12px の隙間が、最初の通常タブの `margin` から `#pinned-tabs-container` の `margin-inline-end` に移った | `uidiff.py`(`[haspinnedtabs]`、`[positionpinnedtabs]` が消えた)+ 差分 | v4.7.5 は 4 ファイルで対応済み。`default_tabs_reduce_spaces.css` だけ未対応で、隙間が戻る | パッチ 1 に追加 |
| `[positionpinnedtabs]`(ピン留めタブの絶対配置)が廃止 | `uidiff.py` | `tabs_below_navigation_toolbar_alt.css` の高さ指定がピン留めタブに当たらない | パッチ 1:高さの対象に `#pinned-tabs-container` を追加 |
| Windows のタイトルバーボタンが、画像(`.toolbarbutton-icon`)から Segoe Fluent Icons の文字(`::before`)に | `cssdiff.py` で差分を読んで | `menubar_color.css` の色が効かない。もともと存在しない `#titlebar-min` などの id を使っていて、141 より前から効いていなかった | パッチ 3:ボタン自体(`.titlebar-min` など)に色を付ける |
| (v4.7.5 の不具合)`tabs_multiple_lines.css` が `#scrollbutton-up/-down` を全体で隠していた | 本家 Issue Aris-t2/CustomCSSforFx#786 | ほかの arrowscrollbox のスクロールボタンも消える | パッチ 2:タブ列の 2 つの arrowscrollbox の `::part()` に限定 |

`[haspinnedtabs]:not([positionpinnedtabs])` を使う古いルールは何にも当たらなくなったが、残しても害はない。旧方式のコードが消えた段で片付ける、という原則どおり、今回は消さない(→ 151 の段で確認:140 には `haspinnedtabs` が付くので、対応範囲が 140 からのあいだは残す)。

## 実機で確認してほしいこと

1. ピン留めタブがあるときの区切り線と選択タブの見た目(`classic_squared_tabs*`、`default_tabs_photon*`)
2. `default_tabs_reduce_spaces.css`:ピン留めタブと通常タブの間に隙間が出ないこと
3. `tabs_multiple_lines.css`:タブ列以外(ブックマークツールバーのあふれメニューなど)のスクロールボタンが出ること。タブ列のスクロールボタンは隠れたままであること
4. `menubar_color.css`(Windows、タイトルバーにタブを表示):最小化・最大化・閉じるボタンの色

## 実機での確認結果

2026-12-03、Windows 11 の Firefox 141.0.3 で、master(91b6c3e)と本家 14e12f0 を比べた。

1. ピン留めタブ:`classic_squared_tabs.css` とダークテーマの組み合わせでは、選択中のピン留めタブがツールバーと同じ色になる。14e12f0 では枠の色のまま。`default_tabs_photon.css` では、タブの移動中にピン留めタブの間に区切り線が出る。14e12f0 では出ない。
2. `default_tabs_reduce_spaces.css`:ピン留めタブと通常タブの間の隙間は 0px。14e12f0 では 12px。
3. `tabs_multiple_lines.css`:ブックマークツールバーのあふれメニューにスクロールボタンが出る。14e12f0 では出ない。タブ列のスクロールボタンは出ない。
4. `menubar_color.css`:最小化・最大化・元に戻す・閉じるの 4 つのボタンに色が付く。閉じるボタンにマウスを乗せると、Firefox 標準の赤い背景になる。14e12f0 では色が付かない。

### `::part()` が効かない

Firefox 141 では、userChrome.css(ユーザースタイルシート)に書いた `::part()` が効かない。`!important` を付けても効かない。同じルールを author シートとして読み込むと効く。`:host()` も効かない。

このため、パッチ 2 で `tabs_multiple_lines.css` に入れた `:is(#tabbrowser-arrowscrollbox, #pinned-tabs-container)::part(scrollbutton-up)` などのルールは効いていない。それでもタブ列のスクロールボタンが見えないのは、タブ列があふれていないときに Firefox 自身が `visibility: collapse` で隠しているからで、実害はない(複数段表示ではタブ列はあふれない。150 タブで確認)。141 でタブ列だけを確実に対象にする方法がないので、ルールはそのまま残す。

## 誤検出

- `.searchButton`(`identitybox_replace_search_icon_with_globe.css`):`:not(.searchButton)` の中なので、クラスが無くなっても問題ない。
- `#pocket-button`、`#save-to-pocket-button`:Pocket の廃止。対象が無くなるだけで無害。
- `#blocklistsTree`:about:preferences のブロックリストのダイアログが廃止。無害。
- `.search-container` のレイアウト変化:Firefox View の検索欄の CSS が消えたもので、CCSS の about:preferences 用のルールとは別物。

## 手順への反映

(生データは `analysis/raw/firefox-141/`。`check-step.log` は `check-step.sh` の画面出力)

- **書式だけの差分が多すぎて読めない**:141 では CSS 全体が整形し直された。→ `cssdiff.py`(入れ子を展開し、書式を揃えてから比べる)を作り、`check-step.sh` に入れた。
- **要素の移動は機械チェックで出ない**:ピン留めタブの親が変わったことは、識別子がどれも残るので出ない。マークアップ(`navigator-toolbox.inc.xhtml` など)の差分を読む工程で見つけた。手順書 3.3 のとおり、この工程は省けない。
- **構文の確認を手順に入れた**:`syntaxcheck.js` で、変えたファイルのルール数が減っていないことを確かめる(8 ファイル、減少なし)。

## 追記:残っていた 2 件の解消(2026-12-04)

Firefox 140.0.4 ja(`fx140`)を入れ、147.0.4 と並べて確かめた。

### `tabs_multiple_lines.css` の効かないルール → 削除

- 147 で 150 タブを開いて調べた。`#tabbrowser-arrowscrollbox` と `#pinned-tabs-container` のどちらも `[overflowing]` が付かず、スクロールボタン 2 つとあふれ表示 2 つは Firefox 自身の `visibility: collapse` で幅 0 になっている。パッチ 2 の `::part()` ルールが当たっていても `display` は `flex` のまま(効いていない)。
- userChrome.css からタブ列のボタンだけを選ぶ方法は 147 でも無い(`::part()`・`:host()` は効かず、id で隠すとほかのメニューのボタンも消える。Aris-t2/CustomCSSforFx#786)。
- ルールを消し、理由をコメントで残した(4a35cc1)。固定画面比較で見た目は変わらない。

### photon でピン留めタブの付近に出る区切り線 → 140 と違う所が 1 つあり、直した

- ピン留めタブ同士の間の線は、140 でも止まっているときも動かしているときも出る。ここは 140 と同じだった。
- 違ったのは、**ピン留めタブと最初の通常タブの間**の線。140 では出るが、141 以降は出ない(止まっているとき、最後のピン留めタブを動かしているとき)。原因は、最初の通常タブが `#tabbrowser-arrowscrollbox` の最初の子になり、左端のタブ用の `nth-child(1 of :not([hidden]))` で線が透明にされること。
- 最後のピン留めタブが選ばれていないとき(と、それを動かしている間)に線を戻すルールを足した(a83cc57)。最後のピン留めタブが選ばれているときは 140 と同じく出ない(計算値で確認)。
- 140(本家 14e12f0)と 147(修正後)の画面:ピン留めタブ付近の差はアイコンの描画の差だけになった(作業フォルダーの `shots/b140-*`、`b147-fix-*`)。
- `default_tabs_photon_alt.css` は線の作り方が違う(`::after` と、廃止済みの属性)ので今回は見ていない。

### 確認

- `syntaxcheck.js`(Node 26 LTS を入れて初めて回した):upstream `14e12f0` → master `63f8845` で 115 ファイル、ルール数の減少なし。今回の 2 本(63f8845 → 4a35cc1)も減少なし。Chromium は `@-moz-document` の中を数えないので、消したルールは数に出ない。
- 固定画面比較(147、63f8845 → 4a35cc1、15 ケース):すべて「同じ」(作業フォルダーの `report/fx147-backlog`)。区切り線が出る状態(最初の通常タブが選ばれていない)は固定ケースに無いので、上の個別の撮影で確かめた。
- やり直しパッチ:2 つのファイルに当たるのは 0016(photon の変数改名)だけ。63f8845 と 4a35cc1 のどちらにもそのまま当たる。0013・0025 は 2 つのファイルに触れない。
