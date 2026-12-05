# Firefox 148 → 149(やり直し)

2026-10-25 / 手順書 `docs/agent-procedure.ja.md`(第2版)で実施。実機での確認とタグは 2026-12-04

## 結論

- **149 の重さ:中〜重。master パッチ 2 本。**
  1. やり直しのパッチ 0013(値なし属性への追従と about:addons のサイドバー幅、38 ファイル)。今の master に `git am -3` でそのまま入った。5 ファイルが 3-way で自動で合った(143・147 の修正の前後)。
  2. 0013 の取りこぼし 1 ファイル(`appbutton_popup_icons.css` の 2 行)。143 の段で `menuicon_content.ps1` が作った `:is(…[checked=true]…) > .menu-icon` のルールは、0013 を書いたときにはまだ無かったので、`[checked=true]` のまま残っていた。`[checked]` にした。
- **新検索バーと信頼パネルが、149 の正式版で既定で有効になった段**(release-flip)。どちらも 148 の段で新 UI 向けのルールを足してあり、実機の 149.0.2 で既定のまま(pref を触らずに)効いていることを確かめた(下記)。この段で足すものはない。
- タグ `firefox-149-2026-12-04` は、この 2 本を入れた master に打つ。

## この段で入れたパッチ

| # | 内容 | ファイル |
| --- | --- | --- |
| 1 | `[disabled=true]`・`[checked=true]`・`[open=true]`・`[selected="true"]` → 値なし、`[checked="false"]` → `:not([checked])`。about:addons の `--in-content-sidebar-width` の隣に `--sidebar-width` を設定 | 38 ファイル |
| 2 | 1 の取りこぼし(143 で作ったメニューアイコンのルール) | `appbutton_popup_icons.css` |

## 台帳

やり直しのメモのとおり。`browser.search.widget.new`、`browser.urlbar.trustPanel.featureGate`、`browser.tabs.splitView.enabled`、`sidebar.revamp.round-content-area`、`security.certerrors.felt-privacy-v1` が release-flip。`sidebar.revamp` は nightly-on のまま(148 から Nimbus で正式版でも有効)。台帳の変更はない。

候補(IP 保護、AI の記憶、共有ボタン、`pageActionIconDarkModeFilter` など)は、既存の UI を置き換えるものではないので載せない。

## 読んだ変更

| 変更 | 見つけ方 | 対応 |
| --- | --- | --- |
| `checked`・`disabled`・`open`・`selected` を `toggleAttribute` で付ける所が増えた | `attrcheck.py` | パッチ 1・2 |
| `--in-content-sidebar-width` が消え、about:addons は `--sidebar-width` を読む | `uidiff.py`、`varusecheck.py` | パッチ 1(旧名の行は残すので、チェックには出続ける) |
| 旧 `#searchbar`、`#identity-icon-box` が隠れる | `hiddencheck.py` | 148 のパッチで新しい要素向けのルールを足してある。旧 UI 向けのルールは残す |
| `#trust-label` は安全でないページ以外では Firefox 自身が隠す | `hiddencheck.py` | 対応不要 |
| `.urlbarView` に `overflow-y: auto`、`.urlbar-input-container` に `overflow: visible` | `propdiff.py` | 実機の画面の比較で、URL バー候補の崩れはなかった |
| `#urlbar[focused="true"]`(`urlbar_border_roundness.css`) | `attrcheck.py` の `focused` | 141 より前からの不具合。やり直しと同じく 150 の段で直す |

今の master の CSS(パッチ 2 本込み)で回し直した結果(`on-master/`)では、`attrcheck.py` に残るのは `focused` だけ。pref ごとの `only-on.txt`・`only-off-to-on.txt` はすべて空。

## 実機での確認結果

2026-12-04、Windows 11 の Firefox 149.0.2 ja(インストーラーの SHA256 を `SHA256SUMS` と照合し、`SHA256SUMS.asc` の署名を Mozilla のリリース鍵で確認、Authenticode 署名も有効。`firefox.exe` の版と、撮影時の `Services.appinfo.version` も 149.0.2)で確認した。

### 固定の画面の比較(手順書 3.5.1、15 ケース)

| 比べたもの | 結果 |
| --- | --- |
| 149 で 148 のタグ(firefox-148-2026-12-04)と master(パッチ 2 本込み) | **すべての画面が同じ**(about:addons の文字の揺れも出なかった) |
| 148(148 のタグ)と 149(148 のタグ) | 下の Firefox 側の変化だけ。CCSS の崩れは見つからなかった |

148 → 149 の Firefox 側の変化:

- URL バーの中身(識別情報ボックスと文字)が数画素ずれた(`bare` でも同じ)。
- タブの右クリックメニューに「分割ビューを追加」と「新機能」のバッジが増えた(`browser.tabs.splitView.enabled` が正式版で有効に)。
- 設定画面の「一般」で、既定のブラウザーの欄が先頭に移った。
- サイドバー・ブックマークのメニューの画面で、ページ(about:license)の文字の描き方とサイドバーの幅がわずかに変わった。

パッチ 1 が 15 ケースのどの画面も変えなかったのは、撮っている画面の要素が 149 でもまだ値付きの属性だから。例えば戻るボタンは 149.0.2 でも `disabled="true"` だった(`buttons_on_navbar_windows_classic_theme_appearance` を有効にして Marionette で確かめた)。値なしになったのはメニューのチェック、ツールバーの右クリックメニュー、拡張機能・ページスタイル・全画面などの項目で、固定の画面には写らない。どちらの書き方でも当たるように直したので、値付きのままの要素で見た目が変わらないことは、この比較で確かめられた。

### 新しい UI の個別の撮影(`scripts\Shot-NewUI.ps1 -NewUI`)

148 と同じ設定(`urlbar_background_color`、`urlbar_border_roundness`、`searchbar_go_button_hidden`、`identitybox_colors`、`identitybox_padlock_icon_classic`、`sidebar_appearance_dark`)で、148 のタグと master を撮った。149 では 3 つの pref のうち 2 つ(新検索バー・信頼パネル)が既定値そのもの。

- 新しい検索バー:角丸 20px、枠の色、検索ボタン非表示(148 の master の撮影と同じ見た目)。
- 信頼アイコン:HTTPS で旧式の鍵と青い背景、HTTP で壊れた鍵と赤い背景。
- 新しいサイドバー(履歴):背景が暗く、文字が明るい。
- 148 のタグと master で同じ。HTTP のときの「安全でない」の文字が途中で切れるのは、本家のままの 148 でも同じ(Firefox 自身の幅の制限)。

### 機械チェック

- `node tools/syntaxcheck.js . firefox-148-2026-12-04 <HEAD>`:変えた 42 ファイル(下記の work の同期分を含む)で、ルール数が減ったものなし。
- `check-step.sh` を今の master の CSS で回し直した(`on-master/`)。上の「読んだ変更」のとおり。

## work と master のずれ(この段で直した)

この段を始めたとき、`work` の CSS が `master` と 5 ファイル違っていた。`master` にだけある 2 本(`3f9c304` Fx146 `[lwtheme-image]`、`0318f83` Fx147 `--border-color` の代替)が、`work` に入っていなかった。手順書 3.7 の最後の `git merge master` と `git diff master work -- current legacy` が、どこかの段で抜けたため。`work` に cherry-pick して、差が 149 のパッチだけになったことを確かめた。手順書 2 節の準備に、段の初めにも `git diff master work -- current legacy` を見ることを足した。

## 実機で確認してほしいこと

1. メニューのチェック表示(表示 → ツールバー、ページのスタイルなど)と、ツールバーの右クリックメニューの項目。値なしの `checked` になった所で、`toolbar_mode_icons_and_text`、`popup_menus_*` などが効いているか
2. 無効の状態のボタン(戻る/進む、ブックマークツールバーのボタン)の見た目。149 では値付きのままなので変わらない見込みだが、以後の版で値なしになったときに効くことを、そのときの段で確かめる
3. 148 の「実機で確認してほしいこと」の 1・2(149 からは pref を触らない既定の状態で新検索バー・信頼パネル)

## 手順への反映

(生データは `analysis/raw/firefox-149/`。`check-step.log` はやり直しのときの `check-step.sh` の画面出力。`on-master/` は今の master の CSS(パッチ 2 本込み)で 2026-12-04 に回し直した結果)

- 手順書 2 節の準備に、段の初めに `work` と `master` の CSS が同じかを見ることを足した。
- やり直しのパッチを今の master に当てるときは、143 の `menuicon_content.ps1` のように、やり直しの後で作ったルールに古い書き方が残っていないかを `grep` で見る(今回は `[checked=true]` が 2 行残っていた)。
