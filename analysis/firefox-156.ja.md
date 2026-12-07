# Firefox 155 → 156

手順書 `docs/agent-procedure.ja.md` で進めている。この版は調査のセッションの下書き。修正と記録は次のセッションで行う。

## 結論

- **156 の重さ:中(崩れ 3 件、修正前)。** 155 の対応タグ `firefox-155-2026-12-07` の上に積む。
- **崩れの一覧**(どれも 156 で直す)
  1. **ポップアップの窓にブックマークツールバーが出る**:ルート要素の `chromehidden` 属性がなくなり、`toolbar=no` の窓には `[popup-window]` が付く。`#main-window:not([chromehidden*="toolbar"])` がすべての窓に当たる。実機(156.0.1、`addonbar_move_bookmarks_toolbar_to_bottom`)で、ポップアップの窓の下端に高さ 25px のツールバーが出た(155 は `display: none`)。対象は `addonbar_move_bookmarks_toolbar_to_bottom`、`addonbar_move_bookmarks_toolbar_to_bottom_tabs_on_bottom_compatibility`、`addonbar_status_in_addonbar` の 5 規則。`:root[popup-window]` で置き換える。
  2. **アドレスバーの検索エンジンの一覧の背景**(`popup_menus_menu_background`):155 は `.searchmode-switcher-panel-list` が `--panel-list-background-color: var(--panel-background)` で、モジュールの `--panel-background: Menu` を受けていた。156 で `--panel-background` を読む規則がなくなり、一覧は `light-dark(#ffffff, #23222b)` のまま(実機で確認)。`--panel-background` の 2 行は何にも効かない。新しい変数で `Menu` を当て、古い名前は消す。
  3. **戻るボタンが横長の楕円になる**(`custom_backforward_connected`、`custom_backforward_connected_to_location_bar`、どちらも `_alt` 併用でも同じ。`toolbar_mode_icons_and_text` と併用したとき):アイコンの `width: 100%` が、156 でボタンの幅 57 → 89px、アイコン 53 → 85px に広がる(155 は 53 × 53 の円)。後ろのボタンとアドレスバーが 32px 右へずれる。どちらかのモジュールだけ、または `toolbar_mode_icons_and_text` だけでは変わらない。同じ書き方(`.toolbarbutton-icon` に `width: 100%`)はこの 2 モジュールだけ。
- **Firefox 側の変化(CustomCSSforFx なしでも同じ、修正不要)**:アドレスバーの検索モードの切り替えボタンが 2px 広く文字が右へ、サイドバーのランチャーで選択中のボタンの背景が薄く、ページ内検索の入力欄の色(dark)、ページの横スクロールバーのつまみの長さ、履歴パネルの同期の案内の位置。`scratch-bare` で 155 と 156 を撮って確かめた。
- **崩れでないと確かめたもの**:`--toolbarbutton-background-color-hover` / `-active` と `--button-background-color-ghost-hover` の値(`toolbar_mode_icons_and_text`、`tab_audio_icon`、ライト・ダークとも 155 と同じ)、`preferences_alternative_appearance_v2`(設定画面の差 36px、文字の描画の揺れ)、`.urlbarView` の `display`(候補の行の位置と大きさは 155 と同じ)。

## 設定と影響

台帳の段階は 155 と同じ(`browser.nova.enabled`、`sidebar.revamp`、`sidebar.updatedBookmarks.enabled` が nightly-on)。新しい候補(`browser.ipProtection.hasSeenFeature`、`browser.netError.searchCTA.enabled`、`browser.promo.relay.enabled`、`identity.fxaccounts.telemetry.clientInfoPing.enabled`)は UI を切り替えないので載せない。

## 実機確認(修正前)

Windows 11 実機の Firefox 156.0.1 と 155.0.1(en-US と ja。156 のインストーラーは `SHA256SUMS` の署名と SHA256、Authenticode を確認)。A = 155 + `firefox-155-2026-12-07`、B = 156 + 同じタグ。撮影は作業フォルダーの `run-156/` にあり、リポジトリには置いていない。

| 確認 | 結果 |
| --- | --- |
| 15 ケースの撮影、en・ja | `buttons` ケースは崩れ 3。そのほかは上の Firefox 側の変化だけ |
| Nova を有効にした撮影(B、en) | 下の「Nova で崩れる項目」 |
| `scene.py suite` | A と B で全測定が同じ(両方とも新しいプロファイルで測定) |
| `menu_sweep.py` | en・ja とも文字のずれ 0 件。≡ メニューの項目は 155 と同じ |
| ポップアップの窓、検索エンジンの一覧、戻るボタン | `scene.py run` で測定(崩れ 1〜3) |
| `check-step.sh` | `chromehidden`(3 ファイル)と `--panel-background`(1 ファイル)を検出。完走 588 s |
| 外部の報告 | `r/FirefoxCSS` で `CustomCSSforFx` を新しい順に検索し、156 の時期の投稿を読んだ。156 固有の報告はない(下の表) |

`r/FirefoxCSS` の 156 の時期の投稿:

| 投稿 | 扱い |
| --- | --- |
| Help with CustomCSSforFx? | 崩れの話はページ内検索バーを上に置く設定だけで、155 で直した `findbar_on_top` と同じ |
| Vertical tab spacing? | Firefox 157・Nova 有効の縦タブの質問。157 で照合する |
| Whose Brave Enough To Take Over the Aris-t2 customcssforfx | 157 から崩れ始めたという話。157 で照合する |

**Nova で崩れる項目**(`browser.nova.enabled` は正式版で既定で無効。Nova が既定で有効になる版で直す)

| モジュール | 崩れ |
| --- | --- |
| `ac_popup_megabar_title_and_url_50percent_width` | 155 と同じ。タイトルと URL が詰まって重なる |
| `ac_popup_megabar_title_and_url_two_lines` | 155 と同じ。検索の候補の行が縦に割れる |
| `default_tabs_photon`、`default_tabs_photon_alt` など `.tab-context-line` の色を変えるモジュール | 156 の Nova でコンテナーの線が `background` と透明な `border-block`、`height: 0` で描かれるようになった。`background-color` と `height: 2px` の上書きが合うかは未確認 |

Nova は 156 でウィンドウの内側の余白(`.chrome-block`)をなくし、本文の位置が変わった(CustomCSSforFx なしでも同じ)。

## 未確認・判断待ち

- 修正(崩れ 1〜3)と、修正後の確認(`samepattern.py`、撮影、suite、`menu_sweep.py`)。
- Nova の `.tab-context-line` の項目の確認。
- ツールと手順の抜け:`scene.py suite` の `urlbar` の測定が 1 回だけ候補 1 行で測れた(同じ条件の測り直しで 4 行)。A の撮影用プロファイル(`profiles/fx155-en`)が古いまま suite を回すと、ツールバーの並びが違って全部の位置がずれる。`menu_sweep.py` の ja で一度だけ履歴パネルに id のない項目が出た(測り直しで 0 件)。
