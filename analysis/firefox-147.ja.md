# Firefox 146 → 147(やり直し)

2026-10-25 / 手順書 `docs/agent-procedure.ja.md`(第2版)で実施。実機での確認とタグは 2026-12-04

## 結論

- **147 の重さ:軽。master パッチ 2 本。**
  1. やり直しのパッチ 0008(`--in-content-box-border-color` が無くなったので `--border-color` をフォールバックに)。今の master に `git am -3` でそのまま入った。
  2. 実機の確認で見つけた崩れの修正(`tab_close_always_visible.css`)。147 の正式版で、複数選択したタブをドラッグすると重ねて表示するようになり(`browser.tabs.dragDrop.multiselectStacking`)、下に重なって隠れたタブの × ボタンが、先頭のタブの上に透けて見えていた。本家でも同じように出る。
- URL バーがカスタム要素 `<moz-urlbar>` になった(中の構造は同じ。固定の比較でも違いなし)。
- タグ `firefox-147-2026-12-04` は、この 2 本を入れた master に打つ。

## この段で入れたパッチ

| # | ファイル | 内容 |
| --- | --- | --- |
| 1 | `addons_manager_alternative_appearance.css` | `var(--in-content-box-border-color)` → `var(--in-content-box-border-color, var(--border-color))` |
| 2 | `tab_close_always_visible.css` | × ボタンの `visibility: visible !important` → `visibility: inherit !important` |

パッチ 1 の補足:このルールのセレクタ `.list > .addon` は、今の about:addons では何にも当たらない(カードは `section` の下の `addon-card` の中にある。146・147 とも実機で 0 件)。見た目は変わらず、「消えた変数を使わない」ための直し(→ 151 の段でこのルールを削除した)。

パッチ 2 の補足:147 では、ドラッグ中に下に重なるタブ(`[dragtarget][multiselected]:not([small-stack], [big-stack])`)に Firefox が `visibility: hidden` を付ける。モジュールは × ボタンに `visibility: visible` を強制していたので、そのボタンだけが見えていた。Firefox が × ボタンを隠すのは `display: none` なので、`inherit` にしてもふだんの表示は変わらない(モジュールの `display: block !important` はそのまま)。

## 台帳

`browser.tabs.dragDrop.multiselectStacking` を足した(147 で正式版が false → true の release-flip)。やり直しのときは「既存の UI を置き換えるものではない」として載せなかったが、上の崩れのとおり CCSS の見た目に関わる。足して回し直した `check-step.sh` の出力(`on-master/`)では、この pref について正式版の比較に無い項目は出なかった(`only-*.txt` は空)。崩れは機械チェックでは見えない種類なので、手順書 4 節に足した。

ほかはやり直しのメモのとおり。`browser.search.widget.new` は正式版・Nightly とも false のまま。`browser.tabs.notes.enabled`(タブのメモ、Nightly のみ)、`browser.translations.quickAction.enabled` などは載せない。

## 読んだ変更

| 変更 | 対応 |
| --- | --- |
| `--in-content-box-border-color` 削除 | パッチ 1 |
| `.browserContainer` に `overflow: clip` | ページ内検索バー系の 3 モジュールを実機で確認。切れずに表示される(下記) |
| `.container` に `overflow: hidden` | about:logins の別の要素。影響なし |
| 複数タブのドラッグの重ね表示(正式版で有効) | パッチ 2 |

## 実機での確認結果

2026-12-04、Windows 11 の Firefox 147.0.4 ja(インストーラーの SHA256 を `SHA256SUMS` と照合し、`SHA256SUMS.asc` の署名を Mozilla のリリース鍵で確認、Authenticode 署名も有効。`firefox.exe` の版と、撮影時の `Services.appinfo.version` も 147.0.4)で、手順書 3.5.1 の画面の比較(15 ケース、`bmmenu`・`appmenusub`・`bmfolders` 込み)を撮った。

| 比べたもの | 結果 |
| --- | --- |
| 147 で本家(14e12f0)と master(0318f83) | 違いの出る画面は 130 枚。146 の 115 枚に、146 で足した ≡ メニュー・フォルダーの画面 15 枚を足した数で、同じ所が違う |
| 146(master、3f9c304)と 147(master、0318f83) | 違うのは `default` / `dark` / `alpenglow` の about:addons(654 画素)と設定画面(4〜5%)だけ。本家どうし(146 と 147)でもまったく同じ画面が同じだけ違うので、Firefox 側の変化(下記) |
| ≡ メニュー・ブックマークフォルダーの画面(146 の `mi` の組と 147 master) | `default`・`menus`・`winclassic`・`my-local-setup` とも違いなし |
| 147 で master(0318f83)とパッチ 2 の後(63f8845) | 15 ケースとも違いなし |

146 → 147 の Firefox 側の変化(パッチなし):

- about:addons の左の欄と本文の境の線の色が少し変わった。
- 設定画面の「一般」の「ブラウザーデータのインポート」まわりの並びが変わった。

個別に撮ったもの(`scripts\Shot-Findbar.ps1`、`Shot-Addons.ps1`、`Shot-TabDragMulti.ps1`):

| 画面 | 結果 |
| --- | --- |
| ページ内検索バー:`findbar_on_top`、`findbar_compact`、`findbar_close_at_findbars_start`、3 つ全部 | どれも切れずに表示される。3 つ全部の組み合わせは 146 と同じ見た目 |
| about:addons のテーマ一覧(カードが並ぶ画面) | パッチ 1 の前後で同じ。カードの区切り線も出ている |
| 2 つ選んだタブのドラッグ(既定の設定、`default_tabs_photon`) | 本家・パッチ前の master とも、どちらの設定でも隠れたタブの × が透ける。パッチ 2 の後(既定の設定で撮影)は Firefox 素の状態と同じく消える。146 ではパッチの前後とも 2 つのタブが並んで動き、× も両方出る(変化なし) |

## 実機で確認してほしいこと

1. 複数のタブを選んでドラッグしたとき、× ボタンが透けないこと(パッチ 2。既定の `tab_close_always_visible` のとき)
2. `tab_close_on_active_tab_only` / `tab_close_show_on_hover_only` でも同じ操作(撮影では、重なったタブは選択中でもホバー中でもないので出ない見込み。変更していない)

## 手順への反映

(生データは `analysis/raw/firefox-147/`。`check-step.log` はやり直しのときの `check-step.sh` の画面出力。`on-master/` は今の master の CSS(パッチ 1・2 込み)と、`multiselectStacking` を足した台帳で 2026-12-04 に回し直した結果)

- 台帳に `browser.tabs.dragDrop.multiselectStacking` を足した。
- 手順書 4 節に「Firefox が親要素を `visibility: hidden` で隠す所で、CCSS が子に `visibility: visible` を強制していると透ける」を足した。操作中だけの見た目でもあるので、固定の比較では撮れない。
