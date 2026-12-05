# Firefox 143 → 144(やり直し)

2026-10-25 / 手順書 `docs/agent-procedure.ja.md`(第2版)で実施。実機での確認とタグは 2026-12-04

## 結論

- **重さ:軽。master パッチなし**(試行のときと同じ)。タグ `firefox-144-2026-12-04` は `firefox-143-2026-12-04` と同じコミット。
- 機械チェックで出たのは、レイアウトの変化 1 件と変数の値の変化 2 件だけで、どれも直す必要はない(下記)。`cssdiff.txt` で主要ファイルを読んだ。
- 143 の実機確認で master に入れたパッチ 3(メニューのアイコンを `.menu-icon` の `content` で描く)は、やり直しの機械チェックの後に入ったもの。144 では `menu.css` に変更が無く、今の master の CSS で回し直した機械チェックでも新しい項目は出ない(`on-master/`)。

## 台帳

全 pref が前の段と同じ段階(`sidebar.revamp.round-content-area`、`browser.profiles.enabled` が nightly-on、ほかは off)。新検索バーの CSS で、既定の非表示が `@media not -moz-pref("browser.search.widget.new")` の形に変わった(有効にすると表示される)。

候補の `browser.ml.chat.page`(AI チャットのページ)は、CCSS の UI に関係しないので載せない。

## 読んだ変更(パッチ不要)

- 分割ビュー(`tab-split-view-wrapper`、`.tab-split-view-container`)のスタイルが入った。pref(`browser.tabs.splitView.enabled`)は firefox.js にまだ無い。Nightly で有効になったら候補に出る。
- `#urlbar-container` のスタイルが `.urlbar-container`(class)に移った。id も残っているので CCSS は影響なし。新検索バーも同じ class を持つ。
- `:root[uidensity=…]` の `--toolbarbutton-inner-padding` などが `:root:where(…)` になり、詳細度が下がった。CCSS が上書きしやすくなる方向なので問題なし。コンパクト表示の `--toolbarbutton-outer-padding: 3px` は消え、通常の値になる(`release-vardiff.txt`。この変数を使う CCSS は `addonbar_move_bookmarks_toolbar_to_bottom_fx128-fx132.css` だけ)。
- `.toolbarbutton-combined-buttons-dropmarker` のルールが toolkit から browser の CSS に移った(中身は同じ)。
- URL バー候補の `display: inline-flex` が、アクションモード(`.urlbarView-results[actionmode]`)の `[dynamicType=actions]` の行だけから、その中のすべての行に広がった。`.urlbarView-row` を使う CCSS の 3 ファイルは、アクションモードでない通常の候補には関係しない(`on-master/release-checks.txt`)。
- `--in-content-box-info-background` の削除(`.message-bar` の背景が `--background-color-box-info` に)。CCSS は使っていない。
- 角丸の `4px` / `8px` / `50%` が `--border-radius-*` の変数になった(多数)。見た目は同じ。
- ピン留めタブの領域の最大幅が `60vw` から `max(80px, 100vw - ウィンドウボタン幅 - 300px)` に。

## 実機での確認結果

2026-12-04、Windows 11 の Firefox 144.0.2 ja(インストーラーの SHA256 を `SHA256SUMS` と照合し、`SHA256SUMS.asc` の署名を Mozilla のリリース鍵で確認、Authenticode 署名も有効。`firefox.exe` の版と、起動中の `Services.appinfo.version` も 144.0.2)で、手順書 3.5.1 の画面の比較(15 ケース)を撮った。あわせて、143 で崩れが固定の画面に写らなかったことを受けて、ブックマークメニューの画面(`bmmenu`)を固定の比較に足し、4 ケースで撮った。

| 比べたもの | 結果 |
| --- | --- |
| 144 で本家(14e12f0)と master | 違いの出る画面は、143 で同じものを比べたときとまったく同じ(126 枚中 110 枚)。master で直した所が、144 でもそのまま効いている |
| 143(前のタグ)と 144(master) | 違うのは、全ケースのページとタブの右クリックメニューと、`dark` の設定画面だけ。本家どうし(143 と 144)でも同じ画面が同じ画素数だけ違うので、Firefox 側の変化 |
| `bmmenu`:143(前のタグ)と 144(master) | 4 ケースとも違いなし |
| `bmmenu`:144 で本家と master | 本家では CCSS のアイコンが出ず Firefox 自身のアイコンになる(`my-local-setup` でも同じ。違いの画素は少ないがアイコンが替わっている)。master では CCSS のアイコンが出る |

143 → 144 の Firefox 側の変化(パッチなし):

- ページとタブの右クリックメニューに「AI チャットボットに尋ねる」が増えた(`browser.ml.chat.page` が正式版で true に)。CCSS の右クリックメニューの見た目は、この項目にもそのまま当たっている。
- `dark` の設定画面の上の「ご使用のブラウザーはあなたの所属組織に管理されています」の帯の背景(`--in-content-box-info-background` の削除)。本家でも同じ。

前から分かっていて後で扱うと決めたもの(今回は撮り直していない):`tabs-photon` のタブのドラッグ中の 4px のずれ、`my-local-setup` の右クリックメニュー上部の戻る・進むの列の高さ(本家でも同じ。`my-local-setup` の `pagecontext` は 143 と 144 で、増えた項目の分だけ違う)。

## 実機で確認してほしいこと

1. 右クリックメニューの「AI チャットボットに尋ねる」が、お使いの設定でほかの項目と同じ見た目か(新しい項目。撮ったのは 15 ケースの既定の位置だけ)

## 手順への反映

(生データは `analysis/raw/firefox-144/`。`check-step.log` は `check-step.sh` の画面出力)

- `on-master/` は、今の master の CSS(143 のパッチ 3 のあと)で 2026-12-04 に `check-step.sh` を回し直した結果。やり直しのときの出力との違いは、`release-checks.txt` のレイアウトの項目(`.urlbarView-row` の `display`)が 1 件増えたことだけ。この項目はやり直しの後にツールに足したもの。
