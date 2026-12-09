# Firefox 159 → 160

手順書 `docs/agent-procedure.ja.md` で進めている。調査(セッション 1)まで。修正(5.4)はまだ。

A = Firefox 159.0.1 + `firefox-159-2026-12-09`(`7717d8d`)、B = Firefox 160.0.1 + 同じタグ。撮影は作業フォルダーの `run-160`(`a-en`、`b-en`、`a-ja`、`b-ja`、Nova 無効の `aoff-en` / `boff-en`、`sidebar.updatedBookmarks.enabled=true` の `apref-en` / `bpref-en`、`suite/`、`sweep-b-en` / `-ja`)。Nova のモジュールを作り直した確認用の撮影は `c-regen-en`(160.0 のツリーから作った一時コミット `5cc0b93`)。

## 結論(下書き。崩れの一覧)

- **確定**
  1. **Nova のモジュールを 160.0.1 のツリーから作り直す**:タグ `7717d8d` のままでは、160 で Nova 有効と無効の差が画面ごとに約 2,000px → 約 10,000px に増える(`report-offon-b-en`)。160.0 のツリーから作り直すと 159 と同じ水準に戻る(`report-offon-regen-en`)。ただし縦のタブは 1px ずれが残る(下の 2)。
  2. **入れた版(160.0.1)と静的チェックのツリー(`FIREFOX_160_0_RELEASE`)が違う**:160.0.1 は `tabs.css` に Nova 有効のときだけの `--tab-close-button-overhang` を足した。160.0 のツリーから作ったモジュールでは、縦のタブの最初のタブの上の余白が Nova 有効で 3px、無効で 4px になる(実機)。160.0.1 のツリーから作り直すと両方 4px(実機)。`fetch-trees.sh` は `FIREFOX_<N>_0_RELEASE` だけを取るので、ツールと手順書を、入れた版のタグ(`FIREFOX_160_0_1_RELEASE`)に合わせるよう直す。159.0.1 の差(`--color-accent-attention` を Nova 無効の分岐の外に出した)は、159 のモジュールが Nova 有効にも同じ値を書いていたので見た目は変わらない。
  3. **生成で戻らない Nova だけの値**(`--report` の「Nova 無効に値がない」一覧で 160 に増えたもの):サイドバーの同期タブの「タブなし」の文(`moz-card .notabs` の `padding-inline` と `color`)、サイドバーのカスタマイズの 2 つのチェックボックス(`moz-checkbox:is(#expand-on-hover, #hide-sidebar)` の `margin-block-start`)。撮影の画面にない。`nova_classic_appearance_extra.css` で戻し、実機で確かめる。
- **疑い(未確認)**
  4. **サイドバーの見出しの場所が変わった**:160 で `sidebar-panel-header` がサイドバーの文書からブラウザーのウィンドウ(`#sidebar-panel-header`、Shadow DOM を持つ部品)に移った。159 の場所の `box#sidebar-panel-header` はない。`sidebar_appearance_dark`、`_dark_v2`、`_grey`、`_grey_v2` の `sidebar-panel-header` の規則と、`sidebar_header_icons_colorized`、`sidebar_header_lwtheme`、`sidebar_width_unrestricted` の `#sidebar-header` の規則が、160 の見出しに意図どおり効くかは撮影のケースに入っていない。実機で確かめる。
  5. **Smart Window の切り替えボタン(`#ai-window-toggle`)の Nova の作り**:160 で中身が変わった(`.toolbarbutton-badge-stack::before` の丸)。生成ファイルが枠と位置を戻すが、既定でツールバーにないので撮影にない。ツールバーに置いて Nova 有効と無効を比べる。
  6. **新しい設定 `browser.mini-window.enabled`**(正式版で既定が有効になった):タブの右クリックメニューの「Move to Mini Window」(`#context_openTabInMiniWindow`)とページの右クリックメニューの `#context-use-mini-window` が増える。台帳に足し(5.2)、小さいウィンドウを CustomCSSforFx の既定構成で開いて崩れがないか確かめる。
- **判断が要る**
  7. **ブックマークツールバーの項目の間隔が狭くなった**(Nova 有効・無効の両方):160 は `toolbarbutton.bookmark-item` の余白を `2px` / `4px` から `--space-xxsmall` / `--space-xsmall`(rem)に変えた。ブラウザーのウィンドウの文字の大きさは 12px なので、外側の余白 2px → 1.5px、左右の内側の余白 4px → 3px になり、1 行に 13 件並ぶ(159 は 12 件)。ツールバーの高さは 30px → 29px、ページの表示が 1px 上がる(全画面の差の大部分はこの 1px)。Firefox 側の変化で、CustomCSSforFx の既定構成は 159 と同じ値を指定していない。
- **Firefox 側の変化(修正不要の見込み)**
  - Windows のタブの一覧のボタン(`#alltabs-button`)の絵が下向きの矢印から `search-tabs.svg` になった(Windows だけの指定が消えた)。矢印に戻すオプション `alltabs_button_old_icon` はある。
  - サイドバーを開くと、ランチャー(`#sidebar-container`)が隠れる(`sidebar.visibility` が `hide-on-close` の横のタブ。159 は 50px の幅で表示)。見出しがウィンドウ側に移り、検索欄が下がった。Nova 無効でも同じ。
  - about:license などのページの本文の違い、`#PopupAutoComplete` の余白、`.dialogBox` の色の変数。
- **差がなかったもの**:suite の `tabstrip`、`urlbar`、`urlbar-rows`、`downloads`、`selector-check`、`tabstrip-multirow`、`tabstrip-below`、`selected-tab-photon`、`downloads-huge` は同じ。`menu-scrollbar` と `findbar` の差は 1px のずれだけ。`menu_sweep` は両言語とも `out of line: 0`。`chromeurls.py` は 71 件すべて開けた。`undefvarcheck.py` は現行と作り直したモジュールの両方で 0 件。

### Nova 無効の見た目と設定

- 160 のソースに `browser/themes/shared/urlbar/view-proton.css` があり、`browser/themes` と `toolkit/themes` の 226 ファイルに `-moz-pref("browser.nova.enabled")` の分岐が残る(`not` の分岐 56 か所)。
- `firefox.js` は `pref("browser.nova.enabled", true)` でロックなし。Nova 無効の撮影(`--pref browser.nova.enabled=false`)も撮れた。
- 台帳の設定の正式版の既定値は 159 と同じ。台帳にない候補は `browser.mini-window.enabled`(上の 6)、`browser.smartwindow.aitab.menus`、`browser.smartwindow.resumeCards.enabled`、`browser.tabs.groups.alternateMenu`(Nightly だけ)、`browser.urlbar.suggest.temporal`。

### 外部の報告(7 章)

| 確認先 | 結果 |
| --- | --- |
| `Aris-t2/CustomCSSforFx` の Issues と Discussions | 159 の照合のあとに新しい投稿・更新なし(最新は Issue `Aris-t2/CustomCSSforFx#797`、Discussion `Aris-t2/CustomCSSforFx#722` の 2026-12-03 の更新。どちらも確認済み) |
| この fork の Discussions | 投稿なし |
| `r/FirefoxCSS`(Edge で読んだ) | 160 の期間の投稿は「making firefox 160 look like firefox 29」の 1 件。Linux Mint で Australis 風にしたいという相談で、CustomCSSforFx の崩れの報告ではない。コメント 1 件は ESR を勧め、162 で Nova 無効の UI が消えると書く(既知)。再現条件や回避策の情報はない |

## 未確認・判断待ち

- 上の 3〜6(実機での確認)と 7(判断)。
- 機械チェックの仕分けは、160.0.1 のツリーで静的チェックをやり直してから書く。

## 作業時間

調査のセッション:2026-12-09 20:10〜22:30(UTC)、約 2 時間 20 分(うち check-step 約 8 分、撮影・suite・menu_sweep 約 85 分、作り直したモジュールの撮影 約 9 分)。
