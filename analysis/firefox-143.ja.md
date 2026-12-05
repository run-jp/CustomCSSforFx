# Firefox 142 → 143(やり直し)

2026-10-25 / 手順書 `docs/agent-procedure.ja.md`(第2版)で実施。master への反映、実機での確認とタグは 2026-12-04

## 結論

- **重さ:重。** master パッチは 3 本(タグ `firefox-143-2026-12-04`)
  1. メニューアイコン:`list-style-image` のある所に `--menuitem-icon` を追加(やり直しのパッチのまま)
  2. URL バー背景の class 化、ツールバーの値なし属性(`[autohide]`、`[collapsed]`)、削除された in-content 変数と `--tab-overflow-pinned-tabs-width` のフォールバック(やり直しのパッチのまま)
  3. **実機で見つけた 1 の誤りの修正**:1 のままだと、CCSS のメニューアイコンが逆に**消える**。`--menuitem-icon` をやめ、`.menu-icon` に `content` を直接指定する形に置き換えた(`tools/menuicon_content.ps1`)
- 台帳に新検索バー(`browser.search.widget.new`)を載せた。143 で初めて CSS に `-moz-pref()` の分岐として現れた(台帳への追加は作業ブランチを作ったときに済んでいる)。

## 台帳

| pref | 正式版 | Nightly | 段階 |
| --- | --- | --- | --- |
| `browser.search.widget.new` | false | false | off(**143 で追加**) |
| `browser.urlbar.trustPanel.featureGate` | false | false | off |
| `sidebar.revamp.round-content-area`、`browser.profiles.enabled` | false | true | nightly-on(CCSS に関係する部分なし) |
| `sidebar.revamp`、`browser.privatebrowsing.felt-privacy-v1`、`security.certerrors.felt-privacy-v1`、`browser.theme.native-theme` | false | false | off |

新検索バーは `<moz-urlbar id="searchbar-new">` で、有効になると旧 `#searchbar` は `display: none` になる。新検索バーは URL バーと同じ部品(`.urlbar-input-container` など)でできているので、検索バー向けのモジュールは URL バー用のセレクタを流用して書き直すことになる。Nightly で有効になる段(148 の見込み)で対応する。

候補のうち `browser.tabs.groups.*`(タブグループのプレビュー、AI のグループ提案)、`browser.newtabpage.sponsor-protection.enabled`、`messaging-system.*` は、CCSS の UI に関係しないので載せない。

## 見つかった変更と対応

| 変更 | CCSS への影響 | 対応 |
| --- | --- | --- |
| メニューのアイコンを `.menu-icon` の `content: var(--menuitem-icon)` で描くようになった。`list-style-image` は使われない | CCSS の `list-style-image` で付けたメニューのアイコンが出ない(本家では Firefox 自身のアイコンが出る) | パッチ 1 と 3 |
| `#urlbar-background` → `.urlbar-background`(class) | URL バーの背景・枠のモジュール 7 本が効かない | パッチ 2 |
| ツールバーの `autohide`、`collapsed` が `toggleAttribute` 方式に(値が `"true"/"false"` ではなく、空/属性なし) | `[autohide="true"]` などが一致しない。メニューバーを出したときのタブの位置などがずれる | パッチ 2 |
| `--in-content-page-background` / `--in-content-page-color` などの削除 | about:addons・about:preferences の背景・文字の色 | パッチ 2 |
| `--tab-overflow-pinned-tabs-width` の削除(常に 0px だった) | 使っているルールが無効になる | パッチ 2 |
| URL バー候補のマークアップが静的に、検索モード切替の子要素が id → class、識別情報パネルの xhtml の移動、縦タブのピン留めドロップ領域など | 小さいか、無し | パッチなし |

誤検出:`#connection-icon`(`identitybox_*` 7 ファイル。142 にあったのは IP 保護パネルの同名の要素)、`#panelMenu_bookmarksToolbar`(Windows・macOS の CSS から消えただけ)、`.panel-header` の非表示(IP 保護パネルの中だけ)。

### パッチ 1 の誤りと、パッチ 3

パッチ 1 は、`list-style-image: url(…)` の 905 か所に同じ値の `--menuitem-icon` を足したもの(`tools/migrate_menuitem_icon.py`)。CSS としては正しいが、**カスタムプロパティに入れた相対の `url()` は、`var()` で使う側のシートを基準に解決される**。使う側は Firefox の `menu.css` なので、`./../../image/folder-item.png` が `chrome://global/image/folder-item.png` になり、何も描かれない。Firefox 143.0.4 で、ブックマークメニューのフォルダのアイコンが、本家では Firefox 自身のアイコン、パッチ 1 だけの master では**アイコンなし**になることを確かめた(`getComputedStyle` の `content` が `url("chrome://global/image/…")`)。

パッチ 3 は、`--menuitem-icon` の宣言 888 か所(87 ファイル)を消し、同じ値で `.menu-icon` に `content` を指定するルールに置き換えた。ルールは元のルールのすぐ後ろ(入れ子の中ならその中)に置き、セレクタは `:is(元のセレクタ) > .menu-icon` と `:is(元のセレクタ).menu-icon`。`:is()` は読めないセレクタ(ツリー行の疑似要素など)を捨てるだけなので、ルール全体が無効になることはない。コメントの中の宣言はそのまま。`content` の `url()` は CCSS のファイルを基準に解決されるので、アイコンが出る。

パッチ 3 のあと、ブックマークメニューの表示(「ブックマークツールバー」「他のブックマーク」のアイコン、フォルダのアイコン)は、Firefox 142.0.1 + 前のタグと同じになった。

## 実機での確認結果

2026-12-04、Windows 11 の Firefox 143.0.4 ja(インストーラーの SHA256 を `SHA256SUMS` と照合し、`SHA256SUMS.asc` の署名を Mozilla のリリース鍵で確認、Authenticode 署名も有効。`firefox.exe` の版と、起動中の `Services.appinfo.version` も 143.0.4)で、手順書 3.5.1 の画面の比較(15 ケース)を撮った。

| 比べたもの | 結果 |
| --- | --- |
| 143 で本家(14e12f0)と master(パッチ 1・2) | 本家ではほぼ全ケースで違いが出る。URL バーの枠が出ない、メニューバーを出したときにタブ列が 4px 上にずれる、ピン留めタブが消える。master ではどれも出ない |
| 142(前のタグ)と 143(パッチ 1〜3) | 違うのは、どのケースでも共通の次のものだけ。本家どうし(142 と 143)でも同じ違いが出るので、Firefox 側の変化 |
| 143 でパッチ 1・2 とパッチ 1〜3 | 15 ケースすべての画面で違いなし(撮る画面にメニューのアイコンが無いため。アイコンは別に撮って確かめた) |

142 → 143 の Firefox 側の変化(パッチなし):

- サイドバーを開いたときの内容領域の幅(内容の折り返しが変わる)
- URL バー候補の「…」ボタンの背景の濃さ
- 設定をすべて無効にしたとき(`bare`)のタブ列の位置(数 px)
- 実際に使われている設定(`my-local-setup`)で、ページの右クリックメニューの上の「戻る・進む・再読み込み・ブックマーク」の列が高くなり、メニュー全体が下に伸びる。本家でも同じ。`increase_ui_font_size.css`(`* { font-size: 12pt }`)と組み合わせたときだけで、`menus` ケース(フォントの大きさは既定)では変わらない。 **訂正(145 の段):** 原因は Firefox 側ではなく `popup_compact_menus.css` で、143 でアイコンの要素が `<img>` に替わってルールが当たらなくなったもの。145 の段で修正。

## 実機で確認してほしいこと

1. 右クリックメニューの「戻る・進む」などのアイコン、ブックマークツールバーのフォルダのドロップダウン、≡ メニューのアイコン(`appbutton_popup_icons.css`)など、メニューのアイコン全般(パッチ 3。撮って確かめたのはブックマークメニューだけ)
2. `my-local-setup` の右クリックメニューの上の列の高さ(Firefox 側の変化。直すかどうか)

## 手順への反映

(生データは `analysis/raw/firefox-143/`。`check-step.log` は `check-step.sh` の画面出力)

- **カスタムプロパティに入れた相対 url()**:機械チェックでも構文チェックでも分からず、実機でだけ分かった。手順書 4 に加え、`migrate_menuitem_icon.py` に注意書きを足した。
- **直した CSS での機械チェック**:Windows 11 実機に Python 3.13 を入れ、`check-step.sh` を回し直した(結果は `analysis/raw/firefox-143/after-fix/`)。まず 142 の状態の CSS で回し、やり直しのときの生データと同じ出力になることを確かめた(台帳の行が増えた分を除く)。そのためにツールのパスの区切りを `/` にそろえた。直した CSS では、`[autohide="true"]`・`[collapsed="true"]` の項目が消えた。残る `#urlbar-background`、`--in-content-*`、`--tab-overflow-pinned-tabs-width` は、旧名を残して新名を足した所なので、出たままでよい。
- `syntaxcheck.js` は Node が無いので回していない。代わりに 15 ケースの画面の比較と、Firefox が読み込んだルールで確かめた。書き換えのスクリプトは、Python を入れる前に書いたので PowerShell(`tools/menuicon_content.ps1`)。
