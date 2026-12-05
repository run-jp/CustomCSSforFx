# Firefox 147 → 148(やり直し)

2026-10-25 / 手順書 `docs/agent-procedure.ja.md`(第2版)で実施。実機での確認とタグは 2026-12-04

## 結論

- **148 の重さ:中。master パッチ 4 本。** どれもやり直しのパッチ 0009〜0012 で、今の master(147 のタグの後のバックログ修正 2 本込み)に `git am -3` でそのまま入った。ぶつかったのは 0011 の 6 ファイルだけで、143 で `--menuitem-icon` を `.menu-icon` の `content` に置き換えた所の前後。3-way で自動で合い、`--menuitem-icon` は戻っていない。
  1. 拡張機能ボタンのアイコン変数 `--webextension-toolbar-image-dark`(`tabs_below_navigation_toolbar_alt.css`)
  2. 新しい検索バー `#searchbar-new` 向けのルールを追加(13 ファイル)
  3. 信頼パネルのアイコン `#trust-icon-container` 向けのルールを追加(12 ファイル)
  4. 新しいサイドバーの色(`sidebar_appearance_{dark,dark_v2,grey,grey_v2}.css`)
- 2〜4 は足すだけで、旧 UI 向けのルールは残した。
- **新しいサイドバーは、148 の正式版の Windows 11 実機で Nimbus から有効になった。** `firefox.js` の既定は false のままだが、新しいプロファイルで起動すると、Mozilla のロールアウト `upgraded-sidebar-rollout-without-messaging-145-156`(`sidebar.revamp` = true、`minVersion` 144.0.2)が当たり、`sidebar.revamp` が true になった。147 の撮影(同じ日の数時間前)では当たっていなかった。パッチ 4 は、ロールアウトを受けた正式版の利用者にも効く直しになった（どれだけの利用者に当たっているかは確かめていない）。本家のままだと、`sidebar_appearance_dark` で新しいサイドバーの文字が暗い背景に暗い色で、ほとんど読めない(下記)。
- 新しい検索バーと信頼パネルは、148 の正式版ではまだ無効(Nightly だけ有効)。
- タグ `firefox-148-2026-12-04` は、この 4 本を入れた master に打つ。

## この段で入れたパッチ

| # | 内容 | ファイル |
| --- | --- | --- |
| 1 | `--webextension-toolbar-image-light` の隣に `-dark` を足す | `tabs_below_navigation_toolbar_alt.css` |
| 2 | `#searchbar` のルールに `#searchbar-new`(背景・枠は `> .urlbar-background`、検索ボタンは `.urlbar-go-button`)を足す(`tools/searchbar_new.py`) | 13 ファイル |
| 3 | 識別情報ボックスの状態ごとのルールに `#trust-icon-container.secure` / `.insecure` を足す(`tools/trust_panel.py`) | 12 ファイル |
| 4 | `sidebar-panel-header` などに色を付け、`--sidebar-background-color` / `--sidebar-text-color` を設定 | 4 ファイル |

詳しい対応表(旧の状態 → 新の状態、対応していないモジュール)は、やり直しのときの判断のまま。

- パッチ 2 で対応していないもの:`searchbar_popup_engines_show_labels.css`(旧検索バーのポップアップ用)、`searchbar_glassplus_indicator_hidden.css`(155 の段で見る)。
- パッチ 3 で対応していないもの:`tracking_protection_alternative_icon.css`(信頼パネルではトラッキング保護のアイコンが信頼アイコンに統合された)、EV 証明書(`.verifiedIdentity`)の色(信頼アイコンに対応する状態が無い)。
- パッチ 4 で対応していないもの:`sidebar_header_icons(_colorized).css`、`sidebar_header_lwtheme.css`(旧ヘッダー用。157 の段で見直す)。

## 台帳

やり直しのメモのとおり。`browser.search.widget.new`、`browser.urlbar.trustPanel.featureGate`、`sidebar.revamp` が nightly-on になった。`browser.tabs.splitView.enabled` は今の台帳に入っているので、今の master で回し直した結果(`on-master/`)に出ている(正式版・Nightly とも CCSS に関係する部分なし。`only-*.txt` は空)。

台帳の段階は `firefox.js` の既定だけを見ているので、`sidebar.revamp` は「nightly-on」のまま。実際は上のとおり Nimbus で正式版でも有効になる。手順書 4 節の Nimbus の項に、この例を足した。

## 読んだ変更

| 変更 | 対応 |
| --- | --- |
| 新検索バーを有効にすると旧 `#searchbar` が `display: none` | パッチ 2 |
| 信頼パネルを有効にすると `#identity-icon-box` が `display: none` | パッチ 3 |
| 新サイドバーで JS が `#sidebar-header` を隠す | パッチ 4 |
| `--webextension-toolbar-image-light` が読まれなくなった | パッチ 1(`-light` の行は 147 以前のために残すので、チェックには出続ける) |
| 新しいタブページの検索欄の識別子が消えた(`dark_appearance.css`) | 対応しない。検索欄が Shadow DOM に入り、userContent.css から届かない(→ 151 の段で、変数を使って直した。151 のメモを参照) |
| `--toolbar-bgcolor` のダーク側の値(白 15% → 20%) | Firefox の値の変化。CCSS は変えない |

今の master で回し直した結果(`on-master/`)で、3 つの pref を有効にしたときだけ出る項目は、旧 UI 向けのルール(`#searchbar`、`#identity-icon-box`、`#trust-label`)が隠れることだけ。どれも新しい要素向けのルールを足した上で、旧 UI のために残している。

## 実機での確認結果

2026-12-04、Windows 11 の Firefox 148.0.2 ja(インストーラーの SHA256 を `SHA256SUMS` と照合し、`SHA256SUMS.asc` の署名を Mozilla のリリース鍵で確認、Authenticode 署名も有効。`firefox.exe` の版と、撮影時の `Services.appinfo.version` も 148.0.2)で確認した。

### 固定の画面の比較(手順書 3.5.1、15 ケース)

| 比べたもの | 結果 |
| --- | --- |
| 148 で本家(14e12f0)と master(edcf2d7) | 違いの出る画面は 132 枚。147 の本家と master の比較と、同じ画面が同じだけ違う |
| 147(master、4a35cc1)と 148(master、edcf2d7) | 150 枚すべてが違う。本家どうし(147 と 148)でも、すべての画面がほぼ同じ割合だけ違う(差は 0.1 ポイント以内)ので、Firefox 側の変化(下記) |

147 → 148 の Firefox 側の変化(パッチなし):

- Nimbus で新しいサイドバーが有効になり、ナビゲーションツールバーの左端にサイドバーのボタンが増えた。ほかのボタンと URL バーが右にずれたので、ほとんどの画面がずれとして違いに出る。サイドバーの画面は、左にランチャーが付き、パネルが角丸のカードになった。
- 設定画面の左の欄に「Firefox AI 制御」が増えた。

### 新しい UI の個別の撮影(`scripts\Shot-NewUI.ps1`)

3 つの pref をすべて true(または false)にし、`urlbar_background_color`、`urlbar_border_roundness`、`searchbar_go_button_hidden`、`identitybox_colors`、`identitybox_padlock_icon_classic`、`sidebar_appearance_dark` を有効にして、検索バーをツールバーに置き、HTTPS のページ、HTTP のページ(`network.dns.localDomains` で用意したローカルの名前)、履歴のサイドバーを撮った。Nimbus のロールアウトは止めた。

| 画面 | 本家 | master |
| --- | --- | --- |
| 新しい検索バー | 角丸・枠・検索ボタンとも Firefox のまま | 角丸 20px、枠の色、検索ボタン非表示。旧検索バーと同じ見た目になる |
| 信頼アイコン(HTTPS) | Firefox の盾のアイコン | 旧式の鍵のアイコンと青い背景(旧識別情報ボックスと同じ) |
| 信頼アイコン(HTTP) | 斜線の入った盾 | 旧式の壊れた鍵のアイコンと赤い背景 |
| 新しいサイドバー(履歴) | パネルの背景は暗いが、見出しと一覧の文字も暗く、ほとんど読めない | 背景が暗く、文字が明るい色になる |
| 3 つとも false(旧 UI) | — | 147 のタグ(firefox-147-2026-12-04)と見た目が同じ |

新しいサイドバーの左のランチャー(`#sidebar-main`)は、どちらでも明るいまま(下の「決めたこと」)。

### 機械チェック

- `node tools/syntaxcheck.js . firefox-147-2026-12-04 master`:変えた 31 ファイルで、ルール数が減ったものなし。
- `check-step.sh` を今の master の CSS で回し直した(`on-master/`)。上の「読んだ変更」のとおり。

## 決めたこと

1. **新しいサイドバーのランチャーの色は変えない**(2026-12-04 に決定)。`sidebar_appearance_dark` などはパネルを暗くするが、左のアイコンの列(`#sidebar-main`)は背景が透明で、ツールバーと同じ明るさのまま。縦のタブを使うとここがタブの列になり、色を付けるとタブ用のモジュールとぶつかるおそれがあるので、ツールバーの一部として扱う。

## 実機で確認してほしいこと

1. 新しいサイドバー(Windows 11 実機では Nimbus で有効になった)で、`sidebar_appearance_*` を使ったときの各パネル(ブックマーク・履歴・同期タブ)の色
2. about:config で `browser.search.widget.new` / `browser.urlbar.trustPanel.featureGate` を true にしたときの検索バーと鍵アイコン(149 で正式版で有効になる見込み)

## 手順への反映

(生データは `analysis/raw/firefox-148/`。`check-step.log` はやり直しのときの `check-step.sh` の画面出力。`on-master/` は今の master の CSS(パッチ 4 本込み)で 2026-12-04 に回し直した結果)

- 手順書 4 節の Nimbus の項に、148 の新しいサイドバーの例と、画面の比較の撮影用プロファイルも Nimbus のロールアウトを受けること(版をまたぐ比較では、ロールアウトの有無も Firefox 側の変化として出る)を足した。

## 後から見つかった回帰(2026-12-05)

styleprobe の遡り実行で、buttons ケースの戻るボタンが Sidebars ボタンの後で大きくなる回帰が見つかり、直した。詳しくは `firefox-150.ja.md` の「タグの後の遡り実行」。
