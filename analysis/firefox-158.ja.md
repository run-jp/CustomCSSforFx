# Firefox 157 → 158

手順書 `docs/agent-procedure.ja.md` で進めている。調査のセッション(4 準備、5.1〜5.3、5.5 の A と B、7 外部の報告)まで。修正は未着手。

## 結論

- **158 の重さ:軽〜中。** 対象は Firefox 158.0.1(en-US と ja)。正式版の既定の UI は 157 と同じ(Nova、新しいサイドバー、新しい設定画面、新しい検索バー、信頼パネル、分割表示、コンテナーが有効)。CSS の修正が要るのは、変数の改名、アドレスバー候補の入れ子の廃止、アドレスバーの部品の間隔、アカウントのパネルの項目の削除、以前から何にも当たらない規則。
- **崩れの一覧**(修正のセッションで直す)
  1. **タブの読み込み中アイコンの色**:`--tab-loading-fill` が `--tab-icon-fill-loading` に改名された。`classic_squared_tabs`(既定で有効)と `classic_squared_tabs_australized` の色の指定が効かない(実機:158 で `--tab-loading-fill` は未定義、`--tab-icon-fill-loading` に Firefox の値)。
  2. **アドレスバー候補の入れ子 `.urlbarView-body-outer` / `-inner` の廃止**:`.urlbarView-results` が `.urlbarView` の直下になり、Nova 無効の区切り線は `#urlbar[open] > .urlbarView > .urlbarView-results` の `border-top` に移った。`megabar_expanding_breakout_disabled`(既定で有効)が消していた区切り線が Nova 無効で戻る(実機:158 + 157 のタグ、Nova 無効で `.urlbarView-results` に `1px solid`。157 は 0)。撮影でも Nova 無効の候補が 1px 下がる。`ac_popup_megabar_result_separator` の線(撮影 `urlbar` ケースで候補が 1px 上がる)、`ac_popup_megabar_compact_results`(既定で有効)の余白、`urlbar_background_color_dark` の背景も同じ原因で効かない。
  3. **アドレスバーの識別情報の箱と入力欄の間隔が 3px 広い**(`ac_popup_megabar_compact_results`、既定で有効):158 は入力欄の箱の外側の余白を `calc(var(--urlbar-input-gap) - var(--urlbar-component-gap))` にし、部品の間を `column-gap: var(--urlbar-component-gap)`(3px)で空ける。モジュールは識別情報の箱に `--urlbar-input-gap` の右の余白を付け、入力欄の左の余白を 0 にするので、間隔が 6.2 → 9.2px になる(Firefox だけでは 6.2px、157 はどちらも 6.2px)。撮影では既定・dark ほか 13 ケースでアドレスの文字の位置が変わり、このモジュールを外す `urlbar` ケースと `bare` では変わらない。
  4. **アカウントのパネルの `#PanelUI-fxa-menu-setup-sync-button` の削除**:`appbutton_popup_icons`、`_colorized` の規則が空振り。158 でパネルに足された項目(`#PanelUI-fxa-menu-sync-status-button`、`#PanelUI-fxa-menu-get-firefox-mobile`、`#PanelUI-fxa-menu-sync-status-off-button` など)のアイコンの有無は、サインインしたプロファイルで未確認。
  5. **以前から何にも当たらない規則**(今回の洗い出しで見つけた。同じ規則の中に正しい書き方がある):`#urlbarView-results`(`ac_popup_firefox_background_logo`、`ac_popup_megabar_result_highlighting_aero`。id は `urlbar-results`)、`#titlebar-min`・`#titlebar-max`・`#titlebar-close`(`menubar_color`。今は class)、`#private-browsing-indicator` と `.private-browsing-indicator`(`private_mode_indicator_hidden`)。
- **疑い(修正のセッションで実機で確かめる)**
  6. `identitybox_labels_hidden` の `#identity-box { margin-inline-end: 4px }` と、`custom_backforward_connected_to_location_bar` の許可アイコンの `margin-inline-start: 8px`:3 と同じく `column-gap` が足される。
  7. `notification_old_size`(既定で無効):情報バーの余白の変数が `--info-bar-margin` に統合された。
  8. `tab_audio_icon`(既定で無効):借りている `--button-background-color-ghost-hover` の Windows 用の上書きがなくなり、値が変わった(Firefox 側の変化の見込み)。
  9. Aris-t2/CustomCSSforFx#722(2026-10-22):158 からタブの題名とブックマークの文字の影が全画面かどうかで変わる、という報告。`custom_tab_text_settings` を有効にした 157 と 158(en)で、通常と全画面の画面を比べて同じだった(計算済みの `text-shadow` も同じ)。全画面ではブックマークツールバーが隠れるので、報告の「ブックマーク」の条件は分からない。撮影では 158 で文字のアンチエイリアスが変わった箇所があり(ブックマークツールバーを下に置く `sidebar-bars`、about:addons など)、報告はこの Firefox 側の描画の変化の可能性がある。
- **Firefox 側の変化(修正不要の見込み)**:アプリメニューの幅 22.5em → 25em とサインインの案内の作り直し。アプリメニューの履歴の項目のアイコンが `fill: currentColor`(157 は紫、158 は文字色。CCSS なしでも同じ)。新しいサイドバーのランチャーのブックマークのボタンの位置(CCSS なしでも同じ)。about:license のページの行間。ピン留めタブの通知の点の色。ミニウィンドウ(`browser.mini-window.enabled=false`)用の非表示の規則(`release-checks.txt` の hidden と layout)。CFR のアイコンと about:addons の `.message-bar` の削除(CCSS に規則なし)。`[lwt-toolbar-field-brighttext]` は 153 で書き換え済み。

## 設定と影響

台帳の設定はすべて 157 と同じ状態(`prefledger.txt`)。`browser.privateWindowRedesign.enabled` は正式版・Nightly とも無効。候補の `browser.netError.illustration.enabled`(エラーページの絵)と `browser.smartwindow.*` は CCSS が扱う UI に当たらないので台帳に足さない。`browser.design-tokens.nova` は old-gone(UI ファイルから消えた。CCSS に規則なし)。

既定の設定の実測(158.0.1 en、新しいプロファイル):`sidebar.revamp=true`、`sidebar.verticalTabs=false`、`sidebar.visibility=hide-on-close`(Firefox が書く)、`browser.nova.enabled=true`、`browser.settings-redesign.enabled=true`、`browser.search.widget.new=true`、`browser.urlbar.trustPanel.featureGate=true`、`browser.tabs.splitView.enabled=true`、`browser.profiles.enabled=true`、`privacy.userContext.enabled=true`、`browser.privateWindowRedesign.enabled=false`、`sidebar.updatedBookmarks.enabled=false`、`browser.smartwindow.enabled=false`、`browser.mini-window.enabled=false`、`browser.ml.chat.enabled=true`。

## 実機確認

Windows 11 実機の Firefox 158.0.1 と 157.0.1(en-US と ja)。A = 157 + `firefox-157-2026-12-08`、B = 158 + 同じタグ。撮影は作業フォルダーの `run-158/` にある。

| 確認 | 結果 |
| --- | --- |
| 15 ケースの撮影 A → B(en・ja) | 終了コード 0、全ケース撮影。差は上の崩れ 2・3 と、Firefox 側の変化(アプリメニューの幅、履歴のアイコンの色、サイドバーのランチャー、ページの行間、文字の描画) |
| Nova 無効の撮影 A → B(en) | 候補が 1px 下がる(崩れ 2)。ほかは上と同じ |
| `scene.py suite` A → B(en) | 11 測定すべて同じ(タブ列、アドレスバー、候補の行、ダウンロード、読めないセレクター、複数段、下置き、photon、メニューのスクロールバー、ページ内検索バー) |
| `menu_sweep.py`(B、en・ja) | 文字のずれ 0 件。項目の一覧は 157 と同じ |
| about:addons(#722 の 161 の報告、`addons_manager_alternative_appearance`) | 158 では配置の差なし(文字の描画だけ) |
| `findbar_on_top`(r/FirefoxCSS の投稿で触れられた件) | suite の `findbar` が 157 と同じ |

未観測:アカウントのパネル(サインインした状態)、全画面でブックマークツールバーを出す構成。

## 外部の報告

- Aris-t2/CustomCSSforFx の Discussions:2026-10 以降に更新があるのは #722 と #790。158 の報告は #722 の文字の影の 1 件(上の 9)。#722 の 161 の about:addons の報告は 158 では再現しない。153.5 ESR のアドレスバーの色の質問は ESR の追随の前なので扱わない。Issues は #797(157)が最新。この fork の Discussions は 0 件。
- r/FirefoxCSS(`CustomCSSforFx` で検索、158 の公開期間 2026-10-13〜10-27 の投稿):「Vertical tab spacing?」(157、縦のタブの間隔。Firefox の不具合 bug 2077541 として報告され Nightly で修正)、「Help with CustomCSSforFx?」(サポートの場所の相談。ページ内検索バーが上に出なくなった件は 155 で修正済み)。158 の CCSS の不具合の報告は無し。

## 作業時間とトークン

| 段階 | 時間 |
| --- | --- |
| 1. 調査(2026-12-08 00:25〜01:50 UTC) | 約 1 時間 25 分(check-step 9 分、撮影 40 分、suite と menu_sweep 13 分) |
