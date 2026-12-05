# Firefox 144 → 145(やり直し)

2026-10-25 / 手順書 `docs/agent-procedure.ja.md`(第2版)で実施。実機での確認、残っていた修正 3 本とタグは 2026-12-04

## 結論

- **145 の重さ:軽。145 のための master パッチなし**(試行・やり直しと同じ)。機械チェックで出たのは関係のない 2 件だけ(下記)。今の master の CSS で回し直しても新しい項目は出ない(`on-master/`)。
- 145 の段で、前の段の実機確認で見つけて後回しにしていた 3 件を直した(下の「この段で入れたパッチ」)。どれも 142・143 の Firefox の変化で崩れていたもので、本家(14e12f0)でも同じく崩れる。
- タグ `firefox-145-2026-12-04` は、この 3 本を入れた master に打つ。

## この段で入れたパッチ

| # | ファイル | 内容 | 原因の段 |
| --- | --- | --- | --- |
| 1 | `default_tabs_photon.css`、`default_tabs_photon_alt.css` | ドラッグ中のタブ(`[dragtarget]`)に `min-height: var(--tab-min-height)` | 142 |
| 2 | `popup_compact_menus.css` | 右クリックメニューの戻る・進むなどのアイコンを `> .menu-icon` でも小さくする | 143 |
| 3 | `default_tabs_no_tab_line.css` | タブグループの名前・隠れたタブ数の下の線(`::after`)も隠す | 142 |

1. 142 から、ドラッグ中のタブは `position: absolute` になり、タブ列の高さに合わせて伸びなくなった。タブの高さを列に任せている photon 系では、中身の高さまで縮んでいた(photon 28px → 24px、photon_alt 36px → 24px)。142 のメモで「4px 上に寄る」とした件。`#tabbrowser-tabs[orient="horizontal"]` に限ったので縦タブには当たらない。`--tab-min-height` は 146 で値が変わるが名前は 158 まで同じで、やり直しの後の段のパッチ(0016 の photon の 2 行、0025)とも触る行が離れている。
2. 143 で、メニューのアイコンが `<image>` から `<img class="menu-icon">` に替わり、`:is(#context-back, …) image` が当たらなくなった。Firefox 側の 7px の余白が残り、列の高さが 22px から 36px になっていた。143 のメモでは「Firefox 側の変化」「`increase_ui_font_size.css` と組み合わせたときだけ」としたが、実際の原因はこのモジュール(`my-local-setup` に入っていて、`menus` ケースには入っていない)。`box-sizing: content-box` と幅 16px で、142 と同じ 20×16px のアイコン、22px の列に戻る。
3. 142 から、折りたたんだグループに選択中のタブがあるとき、グループ名と「+1」の下に線が出る。描いているのは `.tab-group-label-container` / `.tab-group-overflow-count-container` の `::after` で、`.tab-group-line` だけを隠すこのモジュールでは消えなかった。開いたグループの名前の下の線も同じ `::after` なので、あわせて消える(このモジュールの目的どおり)。

## 台帳

前の段と同じ。候補の `browser.contextual-password-manager.enabled`(パスワード管理のサイドバー)、`browser.search.visualSearch.featureGate`(画像検索)、`browser.tabs.groups.hoverPreview.enabled`(タブグループのプレビュー)は、CCSS が触る UI を置き換えるものではないので載せない。

## 読んだ変更(パッチ不要)

- タブ列のスクロールボタンの見た目が、`--arrowscrollbox-scrollicon-*` 変数で指定する方式に。CCSS の `::part(scrollbutton-*)` のルールは、もともとユーザースタイルシートでは効いていない(141 のメモ)ので、影響は変わらない。
- タブの角丸が `--tab-border-radius` に揃えられた(縦タブ、新しいタブボタン、閉じるボタン)。
- `--toolbarbutton-border-radius` が `4px` から `var(--button-border-radius)`(`--border-radius-medium`)に。
- `#unified-extensions-manage-extensions` が非表示になるのは「拡張機能を探す」ボタンの直後にあるときだけ。CCSS の拡張機能パネルのモジュールには影響しない。
- やり直しの出力にあった `.sidebar` のレイアウトの項目(新しいタブページの中の別の要素で、`dark_appearance.css` のルールとは関係ない)は、回し直しの出力には出なかった。`cssdiff.txt` は同じなので、pref を解決した後の木の違いと見ているが、原因は確かめていない。

## 実機での確認結果

2026-12-04、Windows 11 の Firefox 145.0.2 ja(インストーラーの SHA256 を `SHA256SUMS` と照合し、`SHA256SUMS.asc` の署名を Mozilla のリリース鍵で確認、Authenticode 署名も有効。`firefox.exe` の版と、撮影した 45 組すべての `Services.appinfo.version` も 145.0.2)で、手順書 3.5.1 の画面の比較(15 ケース、`bmmenu` 込み)を撮った。

| 比べたもの | 結果 |
| --- | --- |
| 145 で本家(14e12f0)と master(パッチ前の 060b4a2) | 違いの出る画面は 144 と同じ 110 枚に、`bmmenu` の 4 枚を足した 114 枚。master で直した所が 145 でもそのまま効いている |
| 144 と 145(master) | ほぼ全画面で少しずつ違う。本家どうし(144 と 145)でも同じ画面が同じ程度違うので、Firefox 側の変化(下記) |
| 145 で master(060b4a2)とパッチ 1〜3 | 違うのは `my-local-setup` の右クリックメニューだけ(上部の列が 36px → 22px)。ほかの 14 ケースは同じ |
| ドラッグ中のタブ(`default_tabs_photon` / `_alt`、`classic_squared_tabs` を外す) | パッチ前は 28 → 24px、36 → 24px。パッチ後はどちらも縮まない |
| 折りたたんだタブグループ(`default_tabs_no_tab_line`) | パッチ前は名前と「+1」の下に線。パッチ後は開いても折りたたんでも線なし |

144 → 145 の Firefox 側の変化(パッチなし):

- ≡ メニューの「ページを翻訳」(使えないときの灰色の項目)が出なくなり、メニューが 1 行短くなった。
- 設定画面の「一般」の上のほう(起動のチェックボックスと既定のブラウザーの欄)が新しい部品になった。既定のブラウザーの欄は枠つきのカードと青いボタンに、チェックボックスの間隔も変わった。CCSS の設定画面の見た目のモジュールは、この新しい部品には届かない(やり直しのメモの 151〜153 の「判断が要るもの」と同じ種類)。
- ツールバーのボタンの角、URL バー候補の行の文字の位置などが 1px 程度。

## 実機で確認してほしいこと

1. `default_tabs_photon` / `_alt` でタブをドラッグしたときの高さ(パッチ 1。撮ったのは 100% 表示の通常の密度だけ。コンパクト表示は見ていない)
2. `popup_compact_menus` を入れたときの右クリックメニューの戻る・進む・再読み込み・ブックマークの列(パッチ 2)
3. `default_tabs_no_tab_line` を入れたときのタブグループの見た目(パッチ 3。開いたグループの名前の下の線も消える)

## 手順への反映

(生データは `analysis/raw/firefox-145/`。`check-step.log` は `check-step.sh` の画面出力。`on-master/` は今の master の CSS(パッチ 1〜3 の前)で 2026-12-04 に回し直した結果)

- 手順書 4 に 2 項目を足した:要素の種類(タグ名)の入れ替え(パッチ 2)、擬似要素で描く飾り(パッチ 3)。どちらも機械チェックでは拾えず、実機で見つけた。
- `check-step.sh` を回している間に別のブランチに切り替えると、`tools/` が消えて途中のステップが失敗する(1 回目はこれで出力が崩れ、回し直した)。試しの CSS は別ブランチにコミットして、撮影のスクリプトに版を渡す。
- `Shoot.ps1` は PowerShell から呼ぶ。Git Bash から呼ぶと GNU tar が先に見つかり、`C:\…` のパスを展開できずに空の組になる。
