# Firefox 145 → 146(やり直し)

2026-10-25 / 手順書 `docs/agent-procedure.ja.md`(第2版)で実施。実機での確認とタグは 2026-12-04

## 結論

- **146 の重さ:軽。master パッチ 1 本**(やり直しのパッチ 0007。`[lwtheme-image="true"]` → `[lwtheme-image]`、4 ファイル 6 か所)。
- やり直しのときは 141 の段のタブのセレクタの書き換えと衝突したが、今の master には `git am -3` でそのまま入った。
- 今の master の CSS(このパッチ込み)で回し直すと、`lwtheme-image` の項目は消え、新しい項目は出ない(`on-master/`)。
- タグ `firefox-146-2026-12-04` は、このパッチを入れた master に打つ。

## この段で入れたパッチ

| # | ファイル | 内容 |
| --- | --- | --- |
| 1 | `classic_squared_tabs.css`、`classic_squared_tabs_australized.css`、`default_tabs_photon.css`、`default_tabs_photon_alt.css` | `:root[lwtheme]:not([lwtheme-image="true"])` → `:not([lwtheme-image])` |

146 から `LightweightThemeConsumer` は `toggleAttribute("lwtheme-image", …)` を使うので、ヘッダー画像のあるテーマでも値は空になる。`[lwtheme-image="true"]` は一度も当たらなくなり、`:not(…)` のルールが画像のあるテーマにも当たっていた。値なしの `[lwtheme-image]` は 145 以前の `"true"` にも当たるので、古い Firefox でも同じに動く。

## 台帳

やり直しのメモのとおり。`browser.theme.native-theme` は **old-gone**(firefox.js と CSS から消えた。CCSS はこの分岐のルールを持っていないので片付けるものはない)。`browser.search.widget.new` は既定値 false が入った(off のまま)。候補の `browser.ml.linkPreview.enabled`(リンクのプレビュー)と `browser.tabs.dragDrop.multiselectStacking`(複数タブのドラッグ表示)は、CCSS が触る UI を置き換えるものではないので載せない。

## 読んだ変更(パッチ不要)

- 縦タブで分割ビューの中のタブを隠すルール、URL バー候補の「…」ボタンを隠すルール:やり直しのときの誤検出(入れ子の CSS の読み違い。ツールは直してあり、回し直しの出力には出ない)。
- `.tabbrowser-tab` に `overflow: visible`:分割ビューの中だけ。影響なし。

## 実機での確認結果

2026-12-04、Windows 11 の Firefox 146.0.1 ja(インストーラーの SHA256 を `SHA256SUMS` と照合し、`SHA256SUMS.asc` の署名を Mozilla のリリース鍵で確認、Authenticode 署名も有効。`firefox.exe` の版と、撮影した 45 組すべての `Services.appinfo.version` も 146.0.1)で、手順書 3.5.1 の画面の比較(15 ケース、`bmmenu` 込み)を撮った。

| 比べたもの | 結果 |
| --- | --- |
| 146 で本家(14e12f0)と master(3f9c304) | 違いの出る画面は 145 と同じ 115 枚。master で直した所が 146 でもそのまま効いている |
| 145(master、f4844e2)と 146(master) | 違うのは `dark` の全画面、`default` / `alpenglow` の設定画面、`tabs-multirow` の全画面(104 画素)。本家どうし(145 と 146)でもまったく同じ画面が同じ程度違うので、Firefox 側の変化(下記) |
| 146 でパッチ前(f4844e2)と master | 15 ケースとも違いなし(下記) |
| ヘッダー画像のあるテーマ(`theme_frame` を持つ試験用テーマを一時的に入れ、`default_tabs_photon` で撮影) | 145 では `lwtheme-image="true"`、146 では `""` になるのを確かめた。タブの見た目は 145 パッチ前・146 パッチ前・146 master で同じ |

パッチの前後で見た目が変わらないのは、当たり方の違うルールに見た目の効き目が無いため:`classic_squared_tabs` 系の `background-image: var(--toolbar-bgimage)` の変数は Firefox にもう無い。photon 系の `.tab-context-line` の色も、この撮影では選択中のタブの線の色を変えていなかった。パッチは「書いた意図どおりに当たるようにする」直しで、見た目の崩れを直すものではない。

145 → 146 の Firefox 側の変化(パッチなし):

- 組み込みの Dark テーマの色が少し変わった(ツールバーや URL バー候補の背景)。
- 設定画面の「一般」の上のほうが少し変わった(3,279 画素)。
- 複数行タブの右のスクロールバーのつまみの形が 1〜2px 変わった。

### ≡ メニューとブックマークフォルダーのアイコン(143 の修正の確認)

143 で、メニューのアイコンが `<img class="menu-icon">` になり、master では `--menuitem-icon` と `content` のルールで直した(パッチ 0005 とその直し)。これまで固定の比較ではブックマークメニューしか撮っていなかったので、画面を足して 142(この変化の前)と 146 を、どちらも master(3f9c304)で撮って比べた(`default`・`menus`・`winclassic`・`my-local-setup`)。

| 画面 | 結果 |
| --- | --- |
| ≡ メニュー、その「ブックマーク」「履歴」「その他のツール」 | アイコンは 142 と同じ。違いは Firefox 側の変化だけ(145 で「ページを翻訳」が消えた、パネルの高さ) |
| ブックマークツールバーのフォルダーとそのドロップダウン | フォルダー・項目のアイコンとも 142 と同じ |
| 「ブックマーク」メニュー、その「ブックマークツールバー」 | 142 と同じ。本家を 146 で使うと、CCSS の黄色いフォルダーや「ブックマークツールバー」「他のブックマーク」のアイコンが Firefox 自身の線のアイコンに替わる |

`my-local-setup` は ≡ ボタンを隠す設定なので ≡ メニューは開かない(撮った画像には写っていない)。≡ メニューの確認は `default` と `winclassic` で行った。

## 実機で確認してほしいこと

1. ヘッダー画像のあるテーマ(AMO のテーマなど)と `classic_squared_tabs` / `default_tabs_photon` を一緒に使ったときの、選択中のタブ(パッチ 1。撮影では違いが出なかった)

## 手順への反映

(生データは `analysis/raw/firefox-146/`。`check-step.log` はやり直しのときの `check-step.sh` の画面出力。`on-master/` は今の master の CSS(パッチ込み)で 2026-12-04 に回し直した結果)

- 固定の比較に、≡ メニューの中の画面(`appmenusub`)とブックマークフォルダーの画面(`bmfolders`)を足した(手順書 3.5.1 の表)。143 のメニューのアイコンの変化は、ブックマークメニュー以外にも出る所があったのに撮っていなかった。
