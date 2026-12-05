# Firefox 141 → 142(やり直し)

2026-10-25 / 手順書 `docs/agent-procedure.ja.md`(第2版)で実施。master への反映とタグは 2026-12-03

## 結論

- **重さ:軽。** master パッチは 1 本(タグ `firefox-142-2026-12-03`)
  1. URL バー候補の「…」ボタンのクラス名に新名 `.urlbarView-button-result-menu` を追加。
- 機械チェックでは、CCSS の全モジュールが使うセレクタ・CSS 変数のうち、142 で消えたものは無い。142 は「壊れる」より「見た目が少し変わるかもしれない」段。
- 新しく台帳に載せたのは信頼パネル(`browser.urlbar.trustPanel.featureGate`)。142 で初めて CSS に `-moz-pref()` の分岐として現れた。既定値は firefox.js ではなく `UrlbarPrefs.sys.mjs` にあり、`prefledger.py` が読めていなかったので、読むように直した。

## 台帳

| pref | 正式版 | Nightly | 段階 |
| --- | --- | --- | --- |
| `sidebar.revamp` | false | false | off |
| `sidebar.revamp.round-content-area` | false | true | nightly-on(CCSS に関係する部分なし) |
| `browser.profiles.enabled` | false | true | nightly-on(CCSS に関係する部分なし) |
| `browser.urlbar.trustPanel.featureGate` | false | false | off(**142 で追加**) |
| `browser.privatebrowsing.felt-privacy-v1`、`security.certerrors.felt-privacy-v1`、`browser.theme.native-theme` | false | false | off |

信頼パネルは、有効になると `#identity-icon-box` と `#tracking-protection-icon-container` を隠し、`#trust-icon-container` に置き換える。Nightly で有効になる段(148 の見込み)で、新しいアイコン向けのルールを足す。

生データの `check-step.log` と `prefledger.txt` は `prefledger.py` を直す前の出力で、信頼パネルは「candidates」に `None` として出ている。上の表の値は、直したあとに `UrlbarPrefs.sys.mjs` から読んだもの。

## 見つかった変更と対応

| 変更 | 見つけ方 | CCSS への影響 | 対応 |
| --- | --- | --- | --- |
| `.urlbarView-button-menu` → `.urlbarView-button-result-menu`(JS は当面両方を付ける) | `kindcheck.py` | `ac_popup_megabar_title_and_url_50percent_width.css`、`ac_popup_megabar_url_only.css` が旧名を使う。今は両方付くので効くが、旧名が消えると効かなくなる | パッチ 1:両方に新名を追加 |
| タブのドラッグ中は `[dragtarget]` で `position: absolute; z-index: 3`。`#tabbrowser-tabs[movingtab] .tabbrowser-tab:is(:active,[multiselected])` の `z-index: 2` は廃止 | `propdiff.py` / `cssdiff.py` | `[movingtab]` を使うタブの外観モジュール | パッチなし。実機で確認(下記) |
| 組み込み Light / Dark テーマが 1 本の manifest に統合。`light-dark-overrides.css`(`#urlbar` の `--urlbar-box-*` の上書き)が消え、manifest の色に | 差分を読んで | URL バー内のボタンの背景が変わるかもしれない | パッチなし。実機で確認(下記) |
| タブグループ:折りたたみ時も選択中のタブが出て、隠れたタブ数 `.tab-group-overflow-count` が出る | 差分を読んで | `default_tabs_no_tab_line.css` は `.tab-group-line` だけを隠す | パッチなし。実機で確認(下記) |
| `:root[taskbartab]`(Windows のウェブアプリ窓)でボタンを `display: revert` | `propdiff.py` | なし | 対応不要 |
| `#sidebar-header` を JS が隠す処理 | `jshiddencheck.py` | 新方式サイドバーのときだけ。`sidebar.revamp` が off なので今は影響なし(157 で既定が変わる) | 対応不要 |

ほかに、Pocket パネル(`#PanelUI-savetopocket`)の削除、IP 保護パネル(`#PanelUI-ipprotection*`)とタブのコンテキストメニュー項目の追加、Windows のタイトルバーボタンのホバー色の変数化、ツリーの区切り線の 1 本化があるが、どれも CCSS への影響は無い(対象が無くなるだけ、または新しい項目にアイコンが付かないだけ)。

## 実機で確認してほしいこと

1. URL バー候補の「…」ボタン(パッチ 1 の 2 モジュール)
2. タブをドラッグしたときのタブの外観(`classic_squared_tabs*`、`default_tabs_photon*`)
3. 組み込み Light / Dark テーマでの URL バー内のボタンの背景
4. タブグループを折りたたんだときの表示(`default_tabs_no_tab_line.css`)

## 実機での確認結果

2026-12-03、Windows 11 の Firefox 142.0.1 で、master(2e70798)と本家 14e12f0 を比べた。2〜4 は master と本家で CSS が同じなので、Firefox 141.0.3 と 142.0.1 で master を比べた。

1. 「…」ボタン:142.0.1 ではボタンに旧名と新名の両方が付くので、master も本家も `z-index: 1` が効き、ボタンが URL の文字より上にある。旧名をボタンから外して(旧名が消えた後の Firefox を想定して)比べると、本家ではボタンの位置で URL の欄が上になり(`z-index: auto`)、master ではボタンが上のまま。
2. タブのドラッグ:`classic_squared_tabs.css`、`classic_squared_tabs_australized.css`、CCSS のタブ外観なしでは、141 と変わらない。**`default_tabs_photon.css` と `default_tabs_photon_alt.css` では、ドラッグ中のタブの高さが 28px から 24px に縮み、上に寄って見える**(141 では縮まない)。ドラッグ中のタブが `position: absolute` になり、まわりの高さに合わせて伸びなくなったため。ドラッグ中のタブに `min-height: var(--tab-min-height)` を指定すると 28px に戻ることは確かめた。パッチはまだ作っていない。(145 の段で修正。`analysis/firefox-145.ja.md`)
3. 組み込みテーマ:Light / Dark とも、URL バー内のボタンの背景の色は 141 と同じ(画素の値で比べた)。
4. タブグループ:142 では、折りたたんだグループの名前と、隠れたタブ数(「+1」)の下に線が出る。`default_tabs_no_tab_line.css` を入れても出る。141 では、折りたたんだグループの名前の下に線は無い。Firefox 側の変化で、このモジュールはもともとタブの下の線だけを隠すもの。(145 の段で、この線も隠すように修正)

## 手順への反映

(生データは `analysis/raw/firefox-142/`。`check-step.log` は `check-step.sh` の画面出力)

- **pref の既定値が firefox.js 以外にある**:`browser.urlbar.*` の多くは `UrlbarPrefs.sys.mjs` に既定値がある。`prefledger.py` で読むようにした。他の部品(`StaticPrefList.yaml` など)は取得していないので、引き続き手順書 4 の「見えないもの」に残す。
- **ドラッグ中だけの見た目は、機械チェックでも静止画でも出ない**:実機でタブを実際にドラッグして見つけた。手順書 4 に「操作中だけの見た目」として加えた。
