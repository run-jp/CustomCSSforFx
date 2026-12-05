# Firefox 149 → 150

2026-10-25 にやり直しで読んだ段を、2026-12-04 に手順書 `docs/agent-procedure.ja.md`(第2版)で今の master に当て、実機の Firefox 150.0.3 で確かめた。

## 結論

- **150 の重さ:軽。master パッチ 2 本。**
  1. やり直しのパッチ 0014(`#urlbar[focused="true"]` → `#urlbar[focused]`、`urlbar_border_roundness.css`)。今の master にそのまま入った。141 より前からの不具合。
  2. **実機の画面の比較で見つけたもの**:`urlbar_background_old_colors.css`(同梱の `userChrome.css` で既定で有効)と `_lwtheme` 版の URL バーの枠の色。Firefox 150 で `--input-border-color` の値が変わり、借りていた枠の色が変わった。149 までの値をモジュールに直接書いた。やり直しでは見つけていなかった(実機なしの段だったため)。
- 台帳の変更はない。`browser.profiles.enabled` が正式版で有効になった(release-flip)。CCSS に関係する部分はない(`pref/browser.profiles.enabled/only-on.txt` などはすべて空)。
- タグ `firefox-150-<日付>` は、この 2 本を入れた master に打つ。

## この段で入れたパッチ

| # | 内容 | ファイル |
| --- | --- | --- |
| 1 | `#urlbar[focused="true"][open]` → `#urlbar[focused][open]` | `urlbar_border_roundness.css` |
| 2 | `--toolbar-field-border-color: var(--input-border-color)` → 149 までの `--input-border-color` の値(`color-mix(in srgb, currentColor 46%, transparent)`、`prefers-contrast` で `currentColor`、`forced-colors` で `ThreeDShadow`) | `urlbar_background_old_colors.css`、`urlbar_background_old_colors_lwtheme.css` |

## 台帳

| pref | 正式版 | Nightly | 段階 |
| --- | --- | --- | --- |
| `browser.profiles.enabled` | **true** | true | release-flip(プロフィール管理。CCSS に関係する部分なし) |
| `browser.design-tokens.nova` | false | false | off(150 で現れた。台帳には載せてある) |
| `browser.urlbar.nova.featureGate` | false | false | off(同上) |
| `sidebar.revamp` | false | true | nightly-on(148 で対応済み。追加の崩れなし) |
| 新検索バー、信頼パネル、分割ビューなど | true | true | release-on |

候補(`browser.translations.quickAction.enabled`、`browser.tabs.dragDrop.createGroup.enabled`、スマートウィンドウの記憶など)は、既存の UI を置き換えるものではないので載せない。やり直しと同じ判断。

## 読んだ変更

`check-step.sh` の結果は、やり直しのときの生データ(`redo/raw/fx150/release-checks.txt`)と同じだった。

| 変更 | 見つけ方 | 対応 |
| --- | --- | --- |
| `#urlbar[focused="true"]` が以前から一致していない(`UrlbarInput` は `toggleAttribute("focused")`) | `attrcheck.py` の `focused` | パッチ 1 |
| `--input-border-color` が `color-mix(currentColor 46%)` から `var(--border-color-interactive)`(明るい灰色 `#b1b2bd` など)に | `vardiff.py`(`release-vardiff.txt`)。気づいたのは実機の画面の比較 | パッチ 2 |
| `remote` を `toggleAttribute` で付ける所が増えた | `attrcheck.py` | `SanityTest.sys.mjs` のブラウザーだけ。`#widget-overflow:not([remote="true"])` とは関係ない。誤検出 |
| `#PanelUI-button` が AI ウィンドウの初回表示でだけ隠れる | `hiddencheck.py` | 対応不要 |
| `.panel-subview-body` の `display`・`overflow` が `:where(:not([hidden]))` 付きのルールに移った | `propdiff.py` | 宣言は同じ。CCSS の方が詳細度が高いので変わらない。画面の比較で ≡ メニューのサブビューに崩れなし |
| ツールバーの背景(`.browser-toolbox-background`)が `body` に移り、`body` に `contain: paint` | `cssdiff.txt` | CCSS は `.browser-toolbox-background` を使っていない。下の「Firefox 側の変化」を参照 |
| URL バーの入力欄に `id="urlbar-input"`、`--border-color-card` → `--card-border-color` などの改名 | `cssdiff.txt` | CCSS は使っていない |

パッチ 2 本込みの CSS で回し直した結果(`on-master/`)では、`attrcheck.py` に残るのは `remote`(誤検出)だけ。pref ごとの `only-on.txt`・`only-off-to-on.txt` はすべて空。

## 実機での確認結果

2026-12-04、Windows 11 の Firefox 150.0.3 ja(インストーラーの SHA256 を `SHA256SUMS` と照合し、`SHA256SUMS.asc` の署名を Mozilla のリリース鍵で確認、Authenticode 署名も有効。`firefox.exe` の版も 150.0.3)で確認した。

### 固定の画面の比較(手順書 3.5.1、15 ケース)

| 比べたもの | 結果 |
| --- | --- |
| 150 で 149 のタグ(firefox-149-2026-12-04)とパッチ 1 | **すべての画面が同じ** |
| 150 でパッチ 1 とパッチ 1・2 | `my-local-setup` の URL バーの枠だけが変わった(ほかのケースは同じ) |
| 149(149 のタグ)と 150(パッチ 1・2) | 下の Firefox 側の変化だけ。`my-local-setup` の URL バーの枠は 149 と同じに戻った |

パッチ 1 が画面を変えないのは、同梱の既定で有効な `megabar_expanding_breakout_disabled.css` が、候補を開いたときの URL バーの下の角を先に 0 にしているため。Marionette で `getComputedStyle` を見て確かめた:`focused` の値は空、`megabar_expanding_breakout_disabled` を外すと、149 のタグでは下の角が 13.3px のまま、パッチ 1 では 0px。

パッチ 2 は `my-local-setup`(実際に使われている設定)の URL バーの枠で見つけた。149 では枠が `#8a8a8a`、150 では `#7a7a85` になっていた(暗いツールバーの上。明るいツールバーではもっと薄くなる)。`default` ケースでは枠が描かれない状態なので変わらなかった。

149 → 150 の Firefox 側の変化(Firefox だけで撮った `scratch-bare` でも同じものを確かめた):

- ≡ メニューの「ログイン」ボタンが少し大きくなった(`.fxa-cta-button` の余白の付け方の変更)。
- タブの右クリックメニューの文言(「重複タブを閉じる」「閉じたタブを開き直す」)。
- Alpenglow のとき、サイドバーのランチャーの背景にテーマの画像が出なくなった(ツールバーの背景が `body` に移ったため)。CCSS なしの Firefox でも同じ。
- サイドバー、ブックマークのメニュー、about: ページの文字の描き方(149 の段と同じ揺れ)。
- `sidebar-bars` だけ、タブバーの文字が ClearType からグレースケールの描き方に変わった。配置は同じ。`addonbar_move_bookmarks_toolbar_to_bottom.css` のブックマークツールバー(`position: fixed`、`z-index: 1`)と、`body` に増えた `contain: paint` の組み合わせと見ている。見た目の差は文字のにじみ方だけなので直さない(→ 151 の段で直した。原因はツールバー全体の `z-index: 3` だった。151 のメモを参照)。

### 機械チェック

- `node tools/syntaxcheck.js . firefox-149-2026-12-04 <HEAD>`:変えた 3 ファイルで、ルール数が減ったものなし。
- `check-step.sh` をパッチ 2 本込みの CSS で回し直した(`on-master/`)。上の「読んだ変更」のとおり。

## 実機で確認してほしいこと(3 点とも確認済み)

次の 3 点は、2026-12-04 に Windows 11 実機の Firefox 150.0.3 で確かめた(確認済み)。

1. **パッチ 1**:`megabar_expanding_breakout_disabled` を外して候補を開くと、URL バーの入力欄の下の角が、149 のタグでは 13.3px、パッチ 1 では 0px になる(`getComputedStyle`)。150 では入力欄に背景も枠もない(`rgba(0, 0, 0, 0)`)ので、画面上の見た目はどちらも同じ。
2. **パッチ 2 と高コントラスト**:`ui.useAccessibilityTheme` を 1 にした(`forced-colors` と `prefers-contrast` がどちらも一致する)プロファイルで `default` と `my-local-setup` を撮り、149(149 のタグ)と 150(パッチ 2 込み)、150 での 149 のタグとパッチ 2 込みを比べた。URL バーはどれも同じ(高コントラストでは Firefox が枠の色を決めるため)。通常の配色では、上の固定の画面の比較のとおり、パッチ 2 で `my-local-setup` の枠が 149 と同じに戻った。
3. **`sidebar-bars` のタブの文字**:拡大して比べた。149 は色のにじみのある ClearType、150 は灰色のにじみの描き方。文字の位置・太さ・タブの配置は同じ。

## 誤検出だったもの

- `attrcheck.py` の `remote`:`toggleAttribute("remote")` は `SanityTest.sys.mjs` の内部のブラウザーだけ。

## 手順への反映

(生データは `analysis/raw/firefox-150/`。`check-step.log` は 2026-12-04 に 149 → 150 で回した `check-step.sh` の画面出力。`on-master/` はパッチ 2 本込みの CSS で回し直した結果)

- 手順書 4 節に「CCSS が昔の見た目を戻すために借りている Firefox の変数」を足した。`release-vardiff.txt` には `--input-border-color [2 CCSS files]` と出ていたが、値の変化は「改名」でも「消えた」でもないので、読み飛ばしやすい。CCSS が Firefox の変数を自分の変数に代入しているところ(`--x: var(--firefox-var)`)は、値の変化を見る。

## タグの後の遡り実行(2026-12-05)

150 のタグの後、en-US の Firefox 140〜150 で、各版のタグの CSS と一つ前の版のタグの CSS を styleprobe で測り直した(default ケース、22 本)。版をまたぐ比較と同じ版での CSS の比較を行い、出た差を各版の作業メモと照らした。

- 記録に無い回帰が 1 つあり、直した(下記)。
- 141 のタイトルバーのボタン、143 の `#urlbar-background`、147 の `moz-urlbar` と移動ボタン、148 の新しいサイドバーは、各版のメモに記録済み。
- 記録に無かったが影響しない差:150 の `#navigator-toolbox` の `position`(relative → static)、148 の画像の `overflow: clip`。どちらも関係するケースを撮影し、大きさや位置が変わらないことを確かめた。`.textbox-input` の差は about:addons の CSS でだけ使われる。150 のタグ → master は、消したオプションの識別子が無くなっただけ。

### 直した回帰:Sidebars ボタンの後の戻るボタン(buttons ケース)

- **原因**:Fx148 から、ナビゲーションツールバーの先頭に Sidebars ボタン(`#sidebar-button`)が既定で置かれる。`browser-shared.css` は先頭のボタンにだけ開始側の余白(`--toolbar-start-end-padding`)を付けるので、2 番目になった戻るボタンはこの余白を失う。`custom_backforward_connected_to_location_bar.css` は戻るボタンのアイコンを `width: 100%` にしているため、丸が 47px から 53px に広がり、ナビゲーションツールバーが 83px から 89px に伸びた。
- **直し**:`#sidebar-button:first-child + #back-button` に、先頭のときと同じ開始側の余白を付けた。
- **確認**(Fx150):ナビゲーションツールバー 83px、戻るボタンのアイコン 47px で、147 と同じ。default、buttons、urlbar、winclassic、my-local-setup の 5 ケースを直しの前後で撮り比べ、差は buttons だけだった。
- master に cherry-pick し、タグ `firefox-150-2026-12-05` を付けた(リリースは作らない)。
