<!-- 手順書の章。毎回読む核は ../agent-procedure.ja.md -->

## 6. 見落としやすい変更

| 変更 | 調べ方 |
| --- | --- |
| 表示倍率が 100% でないときの画像(`min-resolution` で切り替える 2 倍の画像) | 撮影は 100% なので出ない。画像の大きさを自分で決めない要素(`width: auto` のボタンなど)は、画像そのものの大きさで描かれる。画像を差し替えるモジュールは `layout.css.devPixelsPerPx` を `1.25` と `2.0` にして、アイコンの大きさを測る。閉じるボタンのモジュールは `python3 -I tools/close_icon_size.py --check` |
| `firefox.js` 以外の既定値、Nimbus による段階的な有効化 | 設定を読む実装と実機の状態を併せて確認する。条件を固定して調べる場合は `nimbus.rollouts.enabled` を無効にし、実機の既定状態とは別に記録する |
| JavaScript が生成する要素、親子関係やタグ名の変更 | 設定に応じて要素を作る分岐と生のマークアップ差分を読む。タグを使うセレクターは `git grep` で探す |
| 表示名で要素を選ぶルール（`[label="Bookmarks Toolbar"]` など） | 英語版で、対象の要素と表示名を実機で確かめる。言語に依存しない属性があれば、表示名より優先する |
| ページ固有の識別子の消失 | 同じ識別子が別の `about:` ページにある場合も、変更されたページのマークアップとレイアウトを個別に確認する |
| ドラッグ中などに付く属性や子要素のはみ出し | 実際に操作する。Firefox が親を `visibility: hidden` にする場合は、子の `visibility: visible` が親の指定を打ち消さないか確認する |
| アイコンや `::before` / `::after` への描画の移動 | 画面で確かめる。画像の相対 URL をカスタムプロパティに入れる場合は使用側のスタイルシートが基準になるため、画像を使うルールに直接書く |
| システム色(`-moz-Dialog` など)の値 | 静的チェックには出ない。画面の比較で色が変わったら、`scene.py run` で N と N+1 の計算済みの値を測る |
| 組み込みのダークテーマと `[lwtheme]` | 組み込みのダークテーマ（`firefox-compact-dark@mozilla.org`）と OS のダークモードでは、`:root` に `[lwtheme]` が付かない。`:root:not([lwtheme])` で明るい色を当てるモジュールは、ダークテーマでも当たる。`@media not (prefers-color-scheme: dark)` で囲んであるかを確かめ、`scene.py theme --theme firefox-compact-dark@mozilla.org` のあとに撮る。暗い背景用の色を `:root[lwtheme]` を条件に書いた規則は、どちらのダークでも当たらない。`python3 -I tools/dark_media_default_theme.py --check <モジュール>` で探し、同じツールで書き換える。OS のダークモードは `--pref ui.systemUsesDarkTheme=1` で撮る |
| 軽量テーマ用の規則(`[lwtheme]`、`[lwtheme-brighttext]`、`--lwt-header-image`) | 色だけの暗いテーマと明るいテーマ、背景画像のあるテーマ(`theme_frame`)を作り、撮影用プロファイルに一時的なアドオンとして入れて撮る。`[lwtheme-brighttext]` はツールバーの文字が明るいときに付き、`-moz-content-prefers-color-scheme` はテーマによってはそれと一致しない。タブ、アドレスバー、ツールバーのボタン、メニュー、右クリックメニュー、ページ内検索バーを、修正の前後で計算済みの値と画面で比べる |
| 強制カラー | ページの中は `ui.useAccessibilityTheme=1` と `browser.display.document_color_use=2` で撮る。ブラウザーの枠は Windows のコントラスト テーマでしか再現できず、OS の設定を変えるので事前に許可を得る。適用前に `HKCU\Software\Microsoft\Windows\CurrentVersion\Themes` の `CurrentTheme` と、そのテーマ ファイルの写しを取る。コントラスト テーマを適用すると Windows は元のテーマ ファイルを書き換えるため、戻すときは写しを別名で適用し、元のファイルを写しで置き換えてから元のファイルを適用する。色、明暗、壁紙、`HighContrast` の `Flags` が元どおりかを確かめる。規則の当たり方だけを見るときは、Windows を変えずに、撮影用プロフィールで `ui.useAccessibilityTheme=1` と `ui.systemUsesDarkTheme=1`(または `0`)を指定し、ブラウザーの窓で `(forced-colors)` が真になったことを出力で確かめてから測る。この方法ではシステム色が通常の色のままになる。タブ、メニュー、アドレスバー、about:addons を修正の前後で撮り、文字が背景と区別できるかを見る |
| 色・余白・高さ・グリッドなど、Firefox の値を借りるか写している CSS | `release-vardiff.txt` と Firefox の CSS の差分を読み、意図した外観が保たれるかを画面で確かめる |
| ダウンロードのボタンと進行表示 | 既定ではダウンロードがない間ボタンが隠れる。`browser.download.autohideButton=false` を指定して撮り、進行中の表示は `scene.py suite` の `downloads` と `downloads-huge` で測る(どちらもこの設定を入れてから測る) |
| 新しいタブページの表示 | 撮影用プロファイルでは、ページの部品が描かれずに背景だけになることがある。`scene.py run` に `--pref browser.newtabpage.enabled=true --pref browser.newtabpage.activity-stream.testing.shouldInitializeFeeds=true --pref remote.prefs.recommended=false` を付けて撮る |
| ページを限った規則(`@-moz-document`)の id | `deadcheck.py` は id がどこかのページにあれば「ある」と数える。そのページのマークアップ(シャドウ DOM のテンプレートを含む。`userContent.css` の規則はシャドウ DOM の中にも当たる)にあるかを、ページのソースで確かめる |
