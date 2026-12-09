# Firefox 157 → 158

手順書 `docs/agent-procedure.ja.md` で進めている。調査のセッション(4 準備、5.1〜5.3、5.5 の A と B、7 外部の報告)と、修正のセッション(5.4、5.5 の修正後の検証、同じ型の洗い出し)まで。記録と公開(5.6〜5.8)は、記録と `master` への反映、タグの作成まで。push とリリースは依頼を待つ。

## 結論

- **158 の重さ:軽〜中。** 対象は Firefox 158.0.1(en-US と ja)。正式版の既定の UI は 157 と同じ(Nova、新しいサイドバー、新しい設定画面、新しい検索バー、信頼パネル、分割表示、コンテナーが有効)。CSS の修正が要るのは、変数の改名、アドレスバー候補の入れ子の廃止、アドレスバーの部品の間隔、アカウントのパネルの項目の削除、以前から何にも当たらない規則。
- **崩れの一覧**(1〜5 と 10 は修正済み。下の「パッチ」)
  1. **タブの読み込み中アイコンの色**:`--tab-loading-fill` が `--tab-icon-fill-loading` に改名された。`classic_squared_tabs`(既定で有効)と `classic_squared_tabs_australized` の色の指定が効かない(実機:158 で `--tab-loading-fill` は未定義、`--tab-icon-fill-loading` に Firefox の値)。
  2. **アドレスバー候補の入れ子 `.urlbarView-body-outer` / `-inner` の廃止**:`.urlbarView-results` が `.urlbarView` の直下になり、Nova 無効の区切り線は `#urlbar[open] > .urlbarView > .urlbarView-results` の `border-top` に移った。`megabar_expanding_breakout_disabled`(既定で有効)が消していた区切り線が Nova 無効で戻る(実機:158 + 157 のタグ、Nova 無効で `.urlbarView-results` に `1px solid`。157 は 0)。撮影でも Nova 無効の候補が 1px 下がる。`ac_popup_megabar_result_separator` の線(撮影 `urlbar` ケースで候補が 1px 上がる)、`ac_popup_megabar_compact_results`(既定で有効)の余白、`urlbar_background_color_dark` の背景も同じ原因で効かない。
  3. **アドレスバーの識別情報の箱と入力欄の間隔が 3px 広い**(`ac_popup_megabar_compact_results`、既定で有効):158 は入力欄の箱の外側の余白を `calc(var(--urlbar-input-gap) - var(--urlbar-component-gap))` にし、部品の間を `column-gap: var(--urlbar-component-gap)`(3px)で空ける。モジュールは識別情報の箱に `--urlbar-input-gap` の右の余白を付け、入力欄の左の余白を 0 にするので、間隔が 6.2 → 9.2px になる(Firefox だけでは 6.2px、157 はどちらも 6.2px)。撮影では既定・dark ほか 13 ケースでアドレスの文字の位置が変わり、このモジュールを外す `urlbar` ケースと `bare` では変わらない。
  4. **アカウントのパネルの `#PanelUI-fxa-menu-setup-sync-button` の削除**:`appbutton_popup_icons`、`_colorized` の規則が空振り。158 でパネルに足された項目(`#PanelUI-fxa-menu-sync-status-button`、`#PanelUI-fxa-menu-get-firefox-mobile`、`#PanelUI-fxa-menu-sync-status-off-button` など)のアイコンの有無は、サインインしたプロファイルで未確認。
  5. **以前から何にも当たらない規則**(今回の洗い出しで見つけた。同じ規則の中に正しい書き方がある):`#urlbarView-results`(`ac_popup_firefox_background_logo`、`ac_popup_megabar_result_highlighting_aero`。id は `urlbar-results`)、`#titlebar-min`・`#titlebar-max`・`#titlebar-close`(`menubar_color`。今は class)、`#private-browsing-indicator` と `.private-browsing-indicator`(`private_mode_indicator_hidden`)。
- **疑い(修正のセッションで実機で確かめた。どれも修正不要)**
  6. `identitybox_labels_hidden` の `#identity-box { margin-inline-end: 4px }` と、`custom_backforward_connected_to_location_bar` の許可アイコンの `margin-inline-start: 8px`:3 と同じく `column-gap` が足される。→ **崩れなし**。識別情報の箱とアドレスの間は 157 と同じ 6.2px(信頼パネル有効・無効、許可アイコンあり)。許可アイコンどうしの間隔(8px)も同じ。変わったのは、部品の箱どうしの間に Firefox が足した 3px(検索ボタン → 信頼アイコン、識別情報のアイコン → 許可アイコンの箱)だけで、CCSS なしでも同じ。
  7. `notification_old_size`(既定で無効):情報バーの余白の変数が `--info-bar-margin` に統合された。→ **崩れなし**。モジュールはこの変数を使わない。情報バーの高さはモジュールありで 34px、なしで 40px と 157 と同じ。左右の内側の余白 8 → 12px は Firefox の値(`--message-bar-container-padding-inline`)で、モジュールなしでも同じ。
  8. `tab_audio_icon`(既定で無効):借りている `--button-background-color-ghost-hover` の Windows 用の上書きがなくなり、値が変わった。→ **Firefox 側の変化**。背景は 157 の `#d2c8ec` から `#764edd` の 32% に変わり、明るいタブの上ではほぼ同じ色(約 `rgb(211,198,244)`)。Firefox のボタンのホバーの色に合わせるというモジュールの意図どおり。
  9. Aris-t2/CustomCSSforFx#722(2026-10-22):158 からタブの題名とブックマークの文字の影が全画面かどうかで変わる、という報告。`custom_tab_text_settings` を有効にした 157 と 158(en)で、通常と全画面の画面を比べて同じだった(計算済みの `text-shadow` も同じ)。全画面ではブックマークツールバーが隠れるので、報告の「ブックマーク」の条件は分からない。撮影では 158 で文字のアンチエイリアスが変わった箇所があり(ブックマークツールバーを下に置く `sidebar-bars`、about:addons など)、報告はこの Firefox 側の描画の変化の可能性がある。 **記録:157・158 で再現せず、Firefox 側の描画の変化の可能性。修正不要**(依頼者の判断、2026-12-08)。
  10. **`private_mode_indicator_hidden`(既定で有効)がプライベートウィンドウの表示を隠さない**(修正のセッションで見つけた):Nova(157 から既定)では、文字付きの表示の代わりにアイコンだけのボタン `.private-browsing-indicator-button` が出る。モジュールは id の `#private-browsing-indicator-with-label` と、158 にない `.private-browsing-indicator` だけを指し、範囲も `#TabsToolbar` に限っていたので、ボタンと縦のタブのときのナビゲーションツールバーの表示が出ていた(実機:158 + 157 のタグでボタンが表示、修正後は横・縦のタブ、Nova 有効・無効ですべて `display: none`)。`tabs_below_titlebar_above_navigation_toolbar` の `#TabsToolbar .private-browsing-indicator` も同じ古い名前。
- **Firefox 側の変化(修正不要の見込み)**:アプリメニューの幅 22.5em → 25em とサインインの案内の作り直し。アプリメニューの履歴の項目のアイコンが `fill: currentColor`(157 は紫、158 は文字色。CCSS なしでも同じ)。新しいサイドバーのランチャーのブックマークのボタンの位置(CCSS なしでも同じ)。about:license のページの行間。ピン留めタブの通知の点の色。ミニウィンドウ(`browser.mini-window.enabled=false`)用の非表示の規則(`release-checks.txt` の hidden と layout)。CFR のアイコンと about:addons の `.message-bar` の削除(CCSS に規則なし)。`[lwt-toolbar-field-brighttext]` は 153 で書き換え済み。

## パッチ

| # | 内容 | ファイル | コミット |
| --- | --- | --- | --- |
| 1 | タブの読み込み中アイコンの色を `--tab-icon-fill-loading` に(崩れ 1。対応表 `tools/maps/fx158-vars.txt`、`bcc3730`) | `classic_squared_tabs`、`_australized` | `8b5b9b6` |
| 2 | 候補の一覧が `.urlbarView` の直下になったのに合わせる:区切り線、背景、一覧の左右の余白(Firefox が一覧に付けた負の余白を残す)。識別情報の箱の右の余白から `--urlbar-component-gap` を引く(崩れ 2・3) | `megabar_expanding_breakout_disabled`、`ac_popup_megabar_result_separator`、`urlbar_background_color_dark`、`ac_popup_megabar_compact_results`、`identitybox_colors` | `a74a265` |
| 3 | プライベートウィンドウのアイコンだけのボタンも隠す、ナビゲーションツールバーの表示も隠す(崩れ 10) | `private_mode_indicator_hidden`、`tabs_below_titlebar_above_navigation_toolbar` | `52ea723` |
| 4 | 何にも当たらないセレクターを消す:消えた `#PanelUI-fxa-menu-setup-sync-button`、古い id の `#urlbarView-results`、`#titlebar-min`・`-max`・`-close`、`.urlbarView-body-outer`(崩れ 4・5) | `appbutton_popup_icons`、`_colorized`、`ac_popup_firefox_background_logo`、`ac_popup_megabar_result_highlighting_aero`、`menubar_color`、`ac_popup_megabar_compact_results` | `2dc2919` |
| 5 | 一覧の左右の余白を残す(2 と同じ型。洗い出しで見つけた) | `ac_popup_megabar_searchwith_and_visit_items_hidden` | `318ccf4` |

- 同じ型の洗い出し:`tools/samepattern.py firefox-157-2026-12-08..318ccf4` は広い名前(`#urlbar`、`#main-window` など)だけを出した。名前でない原因は別に探した。アドレスバーの部品(`.urlbar-input-container` の子と `#identity-box` の子)に余白を付ける規則は 6 件で、パッチ 2 の 2 件のほかは崩れなし(上の疑い 6)。`identitybox_colors` の `margin-inline-start: -30px` は、追跡防止のアイコンが出るとき(信頼パネル無効)に Firefox の 3px の間隔を打ち消さないので、パッチ 2 で直した(158 の既定では追跡防止のアイコンが隠れていて実機で出せなかった。計算は `-30px - 3px` で 157 と同じ重なり)。候補の一覧そのものに `margin` を付ける規則は 2 件で、パッチ 2・5 で直した。`.private-browsing-indicator` の古い名前は 2 件で、パッチ 3 で直した(タブのモジュールの `#private-browsing-indicator-with-label` はコメントの中)。`visibility: collapse` で隠す部品は `go_button_in_location_bar_hidden` の移動ボタンだけ(下)。
- `go_button_in_location_bar_hidden`(既定で無効):入力中、入力欄の右端からアドレスバーの右端までが 10.2 → 7.2px。Firefox が入力欄の右の余白を `--urlbar-input-gap` から `column-gap` の分を引いた 3.2px にし、隠した移動ボタンの前後に間隔が付かないため。入力欄が最後の部品のときの Firefox の作り(CCSS なしでも同じ余白)なので、修正不要とした。
- `menubar_color` の `:is(#titlebar-min, …)` から id を除いたので詳細度が下がる。ほかに同じ要素の `fill` を決める CCSS の規則はなく、実機で 157 と同じ色。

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

未観測:全画面でブックマークツールバーを出す構成(#722 の記録のとおり、修正不要)。

**修正後の確認**(C = 158 + `318ccf4`。撮影と測定は作業フォルダーの `run-158fix/`)

| 確認 | 結果 |
| --- | --- |
| 15 ケースの撮影 B → C(en・ja) | 終了コード 0。差はアドレスの文字の位置(3px 左、崩れ 3。`urlbar` と `bare` のケースは変化なし)と、`urlbar` ケースの候補の区切り線(戻った)だけ。ja の `default` の窓の端とページの下の差は、デスクトップの背景とスクロールバーの撮影の揺れ。about:addons の `alpenglow` の文字は撮影の揺れ |
| A → C(en・ja、Nova 無効の en) | 残る差は Firefox 側の変化:調査で挙げたもの(信頼アイコンの 3px、ページの行間、アプリメニューの幅、文字の描画)と、A → B では区切り線のずれに埋もれていた、選択中の候補の履歴の印の色(158 の `view-nova.css` が選択中の行に `--link-color` を付けなくなった。CCSS に規則なし) |
| Nova 無効の撮影 B → C(en)、A → C | B → C で候補の区切り線が消え、行が 1px 上がった。A → C で候補の差はなし |
| 設定を有効にした撮影(`sidebar.updatedBookmarks.enabled=true`)B → C(en)、C(ja) | B → C の差は上と同じアドレスの文字の位置だけ |
| `scene.py suite` B → C(en) | 11 測定すべて同じ(読めないセレクターの検査 `selector-check` を含む) |
| `menu_sweep.py`(C、en・ja) | 文字のずれ 0 件 |
| 計算済みスタイルの実測(B と C、Nova 有効・無効) | 識別情報の箱とアドレスの間:A 6.2、B 9.2、C 6.2px(Nova 有効)。Nova 無効の候補の一覧:A は左右に 1.5px はみ出し、上の線なし。B は線 1px と、`ac_popup_megabar_compact_results` が負の余白を消して 1.5px 右にずれる(撮影では見落としていた)。C は A と同じ位置で線なし。読み込み中アイコンの色:C で `--tab-icon-fill-loading` が `#0A84FF` |
| プライベートウィンドウ(C、en) | 横のタブ・縦のタブ、Nova 有効・無効で、表示とボタンがすべて隠れる。`tabs_below_titlebar_above_navigation_toolbar` だけ有効のときは、タブ列の中だけ隠れる |
| アカウントのパネル(サインインしたプロファイル、C、en) | 名前と「アカウントを管理」、プロフィールを作成、同期オフのカード(「Turn on」)、同期の状態(JS で表示)、Firefox モバイル版の入手、サインアウト、Monitor の案内。アイコンの欠けや崩れはなし。モジュールのアイコンがある項目は文字が 4px 右(アイコンを 20px にする 154 からの作り)。同期の状態のアイコンは Firefox のもので、`_colorized` は色を付けない(157 と同じ)。≡ メニューの先頭のアカウントの行もアイコンあり。撮った画像にはメールアドレスが写るのでリポジトリに置かない |
| 静的チェック | `tools/deadcheck.py`:158 で増えた名前は 0(157 と同じ一覧)。`tools/oldvars.py` 0 件、`tools/undefvarcheck.py` 0 件。`tools/syntaxcheck.js` は 15 ファイル、規則の減少は意図した 2 件(`appbutton_popup_icons` の削除、`private_mode_indicator_hidden` の統合) |

アカウントのパネルの確認に、サインインしたプロファイル `profiles/fxa158-en`(`profiles.ini` の `ccss-fxa158-en`)を作った。作業フォルダーの `profiles-ini-created.txt` に記録した。

## タグの後の追加修正:候補の一覧の下半分(`bd83b54`)

開いた候補の一覧は、`.urlbar-background`(上半分。下の角は 0)と `.urlbarView-background`(下半分。上の角は 0、`clip-path` で継ぎ目を隠す)の 2 つの箱で描かれる。`.urlbarView` は背景も角の丸みも持たない。Nova 有効・無効の両方で同じ作り。これに合わない 6 モジュールを、158.0.1 en の実機(使い捨てのプロファイル、該当モジュールだけ有効)で確かめて直した。

| モジュール | 修正前(実測) | 修正後(実測) |
| --- | --- | --- |
| `urlbar_border_roundness` | 20px のとき、上の角 13.3px、下の角は Firefox の値(Nova 有効 24px、無効 10px)。`.urlbarView` への指定は効かない | 20px・10px、Nova 有効・無効の 4 通りで上下とも 13.3px・6.67px。閉じた状態は 20px・10px。継ぎ目は角なし |
| `urlbar_restore_visible_border`(既定で有効) | 枠は上半分だけ | 上下に同じ枠 |
| `urlbar_background_color_dark` | 下半分が白(結果の行の周りに白い縁) | 下半分も黒 |
| `urlbar_background_color` | 下半分は Firefox の色 | 下半分も同じ色 |
| `ac_popup_firefox_background_logo` | ロゴが `.urlbarView-background` の白に隠れて見えない | 下半分にロゴ |
| `megabar_disable_openviewonfocus` | 入力せずにクリックすると、ポップオーバーは開いたまま結果だけ隠れ、上半分の箱(下の角 0、影)が開いた形で残る | 閉じた形(角は `--urlbar-background-border-radius`)。`urlbar_border_roundness` と一緒でも上下 13.3px |

`urlbar_border_roundness` は Firefox の `--urlbar-background-border-radius` も設定し、`megabar_disable_openviewonfocus` はこの変数を使う。既定の構成(`default` ケース、Nova 有効・無効)の撮影の差は、候補の一覧の下半分の枠だけ(about:addons の文字は撮影の揺れ)。撮影と測定は作業フォルダーの `captures/fx158-nova-urlbar/` と `visual/fx158-en-nova-*-popupfix`。

新しい検索バー(`#searchbar-new`、ツールバーに追加して確認)の候補の一覧も同じ 2 つの箱で描かれ、`urlbar_background_color_dark` で下半分が白のまま残っていた。色の 2 モジュールと `urlbar_border_roundness` を検索バーにも当てた(`7316a79`)。修正後は Nova 有効・無効とも、黒の上下、10px の角が上下で一致。`urlbar_restore_visible_border` は検索バーが開いているときは枠を付けないので、上下とも Firefox の枠のまま。

## Nova 有効時の見た目(既定で有効の 3 モジュール)

Nova 有効の Firefox に入れても、形(角の丸み、寸法)と色を Nova 無効のときと同じにする。どれも `@media -moz-pref("browser.nova.enabled")` の中だけで効き、Nova 無効では何も変えない。

| ファイル | 内容 |
| --- | --- |
| `generalui/nova_classic_appearance.css`(userChrome) | `tools/nova_classic.py` が 158 のツリーから生成。ブラウザーの窓と、サイドバーのページ(`chrome://browser/content/sidebar/`)。Firefox の CSS で Nova の有無で値が変わる宣言を、Nova 無効の値に戻す。Firefox のカスケード順(レイヤー、詳細度、出現順)をそのまま並べ、詳細度 0(`:where()`)の `!important` で書く |
| `generalui/nova_classic_appearance_content.css`(userContent) | 同じツールの `content`。about: ページ(設定、アドオン、プライベートブラウジング、Firefox View)。文書ごとに読み込むトークンの組を分ける |
| `generalui/nova_classic_appearance_extra.css`(userChrome) | 生成で戻せないもの。Nova だけがツールバー群を切り抜く `overflow` |

生成の規則:

- テーマが root の `style` 属性に入れる変数(`LightweightThemeConsumer` と `ThemeVariableMap` の一覧、組み込みテーマの `theme_experiment`)は、属性に値があるときは上書きしない(Alpenglow などの色を保つ)。
- 部品のトークン(`*.tokens.css` の `:root, :host`)は、その部品の要素(`moz-promo` など)にも書き、部品の CSS の `:host(...)` の上書き(`moz-promo[type="vibrant"]`)をその後に書く。
- Nova 有効のプライベートウィンドウには Firefox が専用テーマ `firefox-privatewindow@mozilla.org` を付ける(Nova 無効では付けない)。その窓だけに、テーマの属性がないものとしたカスケードを書く。CCSS のモジュールのテーマ属性のセレクターには `tools/private_window_guard.py` で `:where(:not([theme-effective-id="firefox-privatewindow@mozilla.org"]))` を付けた(41 ファイル、515 か所。詳細度は変わらない)。

実機確認(158.0.1、Nova 有効と無効の撮影の比較。差の割合は画面の画素):

| 構成 | 結果 |
| --- | --- |
| 既定・ダーク・Alpenglow・ほか 12 構成(en)、既定・ダーク(ja) | ツールバー 2.2%、ほかの場面 0.3〜0.6%。差はアイコンの絵柄と文字の描画の揺れ。about:addons の 15%(ダーク 3%)は拡張機能が空のときの Nova だけの案内カード |
| `urlbar` 構成 | 候補の 2 行表示は 1.4%(選択中の行の 1px とアイコン) |
| ハイコントラスト(`ui.useAccessibilityTheme=1`) | 既定と同じ差だけ |
| プライベートウィンドウ(要素ごとの計算済みスタイルの比較) | 差なし |
| Nova 無効で、変更の前(`65bc281`)と後の比較(11 構成) | 差なし(Alpenglow の about:addons の文字は、同じ版どうしでも出る撮影の揺れ) |

戻せない差(Firefox の仕組みによる):

- アイコンの絵柄:Firefox の SVG が中で Nova と旧来の絵を切り替える。写しを読み込むと `context-fill` が効かず色が付かない。CCSS のアイコンの設定は使える。
- 小さい窓の自動のコンパクト表示:Nova では、`browser.uidensity` を利用者が選んでいないとき、窓の高さが小さいと JS が `uidensity="compact"` を付ける(タブレットモードではタッチ)。カスタマイズの「密度」で「標準」を選ぶと止まる。
- about:addons の案内カードなど、Nova だけにある新しい部品はそのまま(依頼者の判断で残す)。
- 部品の Shadow DOM の中だけで使う CSS(管理センターの漏洩警告、IP 保護、アプリメニューの案内)は、セレクター(`.card`、`#container`)が窓全体に当たるため生成の対象にしていない(依頼者の判断で当面この扱い)。

## 公開後の追加修正:安全なページで鍵アイコンが消える(`identitybox_colors`)

- 症状:`identitybox_colors` を有効にすると、証明書の正しい https のページで、アドレスバーの先頭の色付きの枠の中に鍵アイコンが出ない。Nova の有無、日本語版・英語版とも同じ。証明書のエラーのページ(`unknownIdentity`)では出る。
- 原因:このモジュールは、追跡防止のアイコン(`#tracking-protection-icon-container`)を `#identity-box` の色の中に入れるため、`#identity-box` に左の余白 30px と負のマージンを付けて重ねていた。トラストパネル(`browser.urlbar.trustPanel.featureGate`、既定で有効)では追跡防止のアイコンは `display: none` で、属性 `hidden` は付かないため規則が当たる。中身のない `#identity-box` が `.verifiedDomain` の色で `#trust-icon-container` の上に描かれ、鍵を隠していた。
- 修正:重ねる規則と追跡防止のアイコンの規則を `@media (not -moz-pref("browser.urlbar.trustPanel.featureGate"))` の中に移した。`#urlbar-input-container` の余白 0 は外に残した。
- 同じ書き方の洗い出し:`#tracking-protection-icon-container` に続く `#identity-box` の位置や余白を変えるモジュールは `identitybox_colors` だけ。`identitybox_padlock_icon_*` の同じセレクターはアイコンの画像を変えるだけで、トラストパネルでは `#identity-icon-box` が隠れるため何も描かない(トラストパネル無効の画像として残す)。
- 実機確認(158、ローカルの https サーバーと自作の CA で証明書の正しいページを開く):依頼者の構成と、既定の構成に `identitybox_colors` を足した構成で、Nova 有効・無効、ja・en とも鍵が出る。入力中、about:preferences の Firefox の表示も同じ。トラストパネル無効では修正の前と同じ表示(追跡防止のアイコンと鍵が一つの色の枠に入る)。
- 手順の抜け:実機の撮影の場面は証明書の正しい https のページを開かなかった(example.com は撮影環境では証明書のエラーのページになる)。撮影のすべてのケースに場面 `securepage`(`https://www.mozilla.org/en-US/` を新しいタブで開き、Firefox が安全なページとして表示したことを確かめてアドレスバーを撮る)を足した。

## 公開後の追加修正:Nova 有効の候補の行

- 症状:Nova 有効で、候補の行が Nova 無効と違う。ブックマークの星のバッジがアイコンに重ならない、「〜で検索」がタイトルの右に寄らない、「タブを切り替え」がボタンの形にならない。`ac_popup_megabar_*` を有効にした構成では、列の幅や位置も違う。
- 原因:Nova 有効では、Firefox はすべての候補の行を別の構造で作る(`#createRowContentForRichSuggestion`)。Nova 無効は `.urlbarView-row-inner > .urlbarView-no-wrap > (アイコン、タイトル、アクション)`、`.urlbarView-url`。Nova 有効は `.urlbarView-row-inner > (アイコン)、.urlbarView-row-body > .urlbarView-row-body-top > (.urlbarView-row-body-top-no-wrap > タイトル、アクション)、.urlbarView-url`。`[rich-suggestion]` は付かず、大きいアイコンの行は `[icon-size]` か `[type="rich-search"]`。生成ファイルの Proton の値も、モジュールの規則も、Nova 無効の構造のセレクターなので当たらなかった。
- 修正:
  - `tools/nova_classic.py`:`view-proton.css` の規則に、Nova の構造に書き換えたセレクターを足す(`nova_rows()`。大きいアイコンの行は下の `RICH_NOVA`)。動的な候補(`dynamicType`)は Nova 有効でも元の構造なので書き換えない。`view-nova.css` の宣言は、`display` と `overflow` 以外をすべて戻す。
  - `nova_classic_appearance_extra.css`:大きいアイコンの行以外で、`.urlbarView-row-body` と `.urlbarView-row-body-top` を `display: contents` にし、空の説明の行を隠す。`.urlbarView-row-body-top-no-wrap` を Nova 無効の `.urlbarView-no-wrap` と同じ位置に置く(アイコンの幅だけ左に広げ、同じ幅の余白を付ける)。
  - モジュール:新しいツール `tools/nova_rows.py` で、候補の行の規則に Nova の構造のセレクターを足した(`ac_popup_megabar_title_and_url_50percent_width`、`url_and_title_50percent_width`、`title_and_url_two_lines`、`url_only`、`searchwith_and_visit_items_hidden`、`starbutton_alternative_icon`、`_v2`)。前に手で書いた Nova 専用の規則は消した。`title_and_url_50percent_width` の検索・タブの切り替えなどの行のタイトルは、幅の計算をやめて残りの幅を取る(`flex: 1 1 0`)。
- Nova 無効の大きいアイコンの行も、Nova 有効のすべての行と同じ構造(行の本体、上の行)で作られる。そのため Nova の構造に書き換えたセレクターは、Nova 無効の大きいアイコンの行にも当たり、`title_and_url_two_lines` でベストマッチの行の URL が 26px ずれた(下の確かめ方で見つけた)。書き換えたセレクターには `:where(:not([rich-suggestion], [rich-suggestion] *))`(`GUARD`)を付け、Nova 無効では何にも当たらないようにした。Nova 有効では `[rich-suggestion]` がないので変わらない。詳細度も変わらない。
- 逆に、Nova 無効では通常の行にしか当たらないモジュールの規則(`[rich-suggestion]` を名指ししない規則)は、Nova の構造に書き換えると Nova 有効の大きいアイコンの行にも当たり、同じモジュールでベストマッチの行の URL がタイトルの横に並んだ。生成ファイルでも同じで、Proton の通常の行のタイトルの幅の規則(`[has-url]:not([type$="tab"])` の `max-width`)が Nova の大きいアイコンの行に当たっていた(既定の構成では `title_and_url_50percent_width` が上書きするので見えない)。`[rich-suggestion]` を名指ししない規則の書き換えたセレクターでは、ガードに Nova の大きいアイコンの行の中を除く条件も足した(`GUARD_PLAIN_ROWS`)。モジュールと生成ファイルの両方。
- 生成ツールの入れ子の解釈の誤り:`nova_classic.py` は入れ子の `&` を親のセレクターの文字列で置き換えていた。`&` が先頭になく、親が結合子を含むとき(`.urlbarView-results:not([wrap]) > &`、親は `.urlbarView-row[rich-suggestion] > … > .urlbarView-row-body-top-no-wrap`)、CSS では `:is(親)` なので要素の親が両方に当たる必要があり、Firefox ではこの規則は何にも当たらない。文字列の置き換えでは当たる規則になり、Nova 有効の大きいアイコンの行のタイトルが 70% に制限され、`title_and_url_two_lines` で URL がタイトルの横に並んだ。`&` を `:is(親)` で置き換えるようにした。あわせて、規則が当たる要素を見分ける `subjects()` が、最後が `:is()` のセレクターの要素を見分けられず、すべての要素として扱っていたのを直した。最後の要素が `:is()` だけで書かれたときは、その中の選択子の要素で見分ける(`:root` と `:host` を含むものは従来どおり)。要素名で見分ける規則は、`:is(menu, menuitem)` のように複数の要素名をすべて使う。修正の途中では、要素名を一つしか使わず、プライベートウィンドウのメニューの強調、検索バーのボタン、アドレスバーの先頭のボタンの規則が抜けた。プライベートウィンドウの計算済みスタイルの比較で見つけて直した。書き出す宣言は 3688(以前は 3854)。減った宣言は、Nova 有効と無効で Firefox が同じ値を付ける要素への書き戻し(天気のアイコン、パネルの右矢印、タブの音声のアイコンなど)で、見た目は変わらない。生成ファイル全体が変わるので、全構成の撮影とプライベートウィンドウで確かめ直した(下)。
- ツールの不具合と対処:最初の `nova_rows.py` は、規則の前のコメントの中の読点で選択子を区切り、コメントの文を含む選択子を書いた(3 か所)。選択子の一覧が無効になり、Nova 無効でも規則が丸ごと効かなかった。修正前のリリースとの比較(下の表)で見つけた。コメントを区切りの対象から外し、選択子でない文字を含むときは止まるようにした。
- 実機確認(158、候補の各部の位置と計算済みスタイルを記録して比べる。問い合わせはブックマーク、自動補完と履歴、検索の候補、ブックマーク・タブ・履歴の検索モード。大きいアイコンの行は、テスト用の候補の提供元を登録して出したベストマッチの行(`icon-size=52`)。ヒント、URL が下の行、天気はテスト用の提供元からは出せず、確かめていない):

| 構成 | Nova 有効と無効 | Nova 無効で修正前のリリース(`711e9ab`)と |
| --- | --- | --- |
| 既定から `title_and_url_50percent_width` を外したもの(en) | 同じ | 同じ |
| `url_and_title_50percent_width`、`title_and_url_two_lines`、`url_only`(en) | 同じ | 同じ |
| `searchwith_and_visit_items_hidden`、`starbutton_alternative_icon`、`_v2`(en) | 同じ | 同じ |
| 依頼者の構成(en) | 同じ | 同じ |
| 既定、依頼者の構成(ja) | 同じ | 同じ |

  大きいアイコンの行(ベストマッチ)も、既定、`url_and_title_50percent_width`、`title_and_url_two_lines`、`url_only`、`searchwith_and_visit_items_hidden` の構成(en)で、Nova 有効と無効、修正前のリリースと同じ。
  「同じ」は、Nova だけにある空の部品(`row-body-description`、`user-context`、`switchToTab-accessory`、`row-body-bottom`)を除く。
- 大きいアイコンの行(Nova 無効の `[rich-suggestion]`):Nova 有効では属性がないので、`[icon-size]`(ヒント、Firefox Suggest)、`[type="rich-search"]`(アイコン付きの検索候補)、`[type="weather"]:not([dynamicType])`(天気。アイコンの大きさを持たない)、`.with-bottom-url`(タイトルの下に URL の行)で見分ける(`RICH_NOVA`)。Nova 無効では、どれも `[rich-suggestion]` と一緒にしか付かない。そこで、モジュールと生成ファイルの `:not([rich-suggestion])` は `:not([rich-suggestion], <同じ一覧>)` に書き換える(`not_rich()`)。Nova 無効では当たる行は変わらず、Nova 有効では大きいアイコンの行に当たらない。

- 全体の確認(158 en、最終の版。下の「公開前の洗い出し」の修正を含む):
  - 候補の行(`tools/visual/urlrows.py` と同じ記録):上の表の構成、大きいアイコンの行の 5 構成、`ac_popup_megabar_result_separator`、`ac_popup_item_title_visible_on_hover_only`、`ac_popup_megabar_result_highlighting_aero`、`ac_popup_result_font_size`、`urlbar_background_color`、`increase_ui_font_size` の各構成で、Nova 有効と無効、Nova 無効で修正前のリリースと比べ、差は 0 件(Nova だけにある見えない部品を除く)。
  - 全 16 構成の撮影(en):Nova 有効と無効の差は Nova の新しいアイコンの形と about: のページの Nova の部品だけ。Nova 無効で修正前のリリースと比べた差は、`securepage` の鍵(上の修正)と about:addons の文字のアンチエイリアス(同じリビジョンを 2 回撮っても出る揺れ)。
  - 既定とダーク(ja):Nova 有効と無効の差は en と同じ。
  - プライベートウィンドウ(既定の構成、ツールバーとサイドバーの全要素の位置と計算済みスタイル):Nova 有効と無効で差なし。修正前のリリースでは、Nova 有効でメニューバーとタブバーの不透明度、アドレスバーの枠が Nova 無効と違っていた。
  - タブグループ、縦のタブ(グループあり・折りたたみ)、サイドバー、全タブの一覧の各場面の全要素:Nova 有効と無効の差は、縦のタブのサイドバーの下のボタンの間隔(下の戻せない差)と、ブックマークの読み込みの揺れによるツールバーの「»」だけ。
  - Firefox の画像や CSS の参照:71 のアドレスがすべて開ける。
  - 日本語版の全 16 構成(Firefox の既定。Nova 有効):修正前のリリースとの差は、候補の行(上の修正)、ブックマークのフォルダーのメニューの文字の色、ダーク・Alpenglow のメニューバーの項目。どれも Nova 無効の撮影との差には出ず、Nova 無効の見た目にそろった変化。Nova 有効と無効の差は en と同じ。
  - `scene.py suite`(en、修正前のリリース → 最終の版):候補の行の 8 値(上の修正。Nova 無効と同じ値)のほかは同じ。`menu_sweep.py`(en・ja):文字のずれ 0 件。
  - ツールの不具合:`selector_check.js` は、入れ子の規則のセレクターの一覧で、2 つ目以降の項目が結合子(`>`)で始まると読めないものとして数えていた(`title_and_url_two_lines` の 2 件。Firefox は読み、規則は効いている)。各項目を見るように直した。

## 公開後の整理:Firefox にない画像の参照

- `appbutton_popup_icons`:開発ツールとスマートウィンドウのアイコンを、158 にある画像(`chrome://global/skin/icons/developer.svg`、`chrome://browser/skin/smart-window-mono-32.svg`)に直した。
- `addonlists_show_buttons_instead_of_menu_popup`:削除のボタンの画像を `chrome://global/skin/icons/minus.svg` に直した(`zoom-out.svg` はない)。
- `top_toolbar_colors_tabs_on_top`、`_not_on_top`、`_not_on_top_v2` の、コメントで無効にしたウィンドウのボタンの画像の規則(`chrome://browser/skin/window-controls/*-themes.svg`)を消した。Firefox はボタンを文字(Segoe Fluent Icons)で描いてアイコンの画像を隠し、この画像のファイルもない。有効にしても何も変わらない。
- 手順の抜け:`refcheck.py` は `chrome://` の参照を調べない。`tools/visual/chromeurls.py` を足した。CSS の中の `chrome://`、`resource://` を Firefox で開き、開けないものを出す。結果:修正前のリリース(`711e9ab`)は 105 のアドレスのうち 7 つが開けない(上の 3 件)。修正後は 71 のアドレスがすべて開ける(減った分は、上の生成ファイルの書き戻しが減ったもの)。

## 公開後の確認:ブックマークツールバー(`default_tabs_with_colors`)

- 確かめたこと:`default_tabs_with_colors` だけを有効にした構成(`classic_squared_tabs` は外す)で、ブックマークツールバーの項目と文字が欠けないか。
- 結果(158 en、ツールバーに 6 個のブックマーク):既定、`default_tabs_with_colors` だけ、`top_toolbar_colors_tabs_on_top` だけ、両方の 4 構成とも、Nova 有効・無効で項目(高さ 24px)と文字(高さ 16px)が欠けず、位置も Nova 有効と無効で同じ。`default_tabs_with_colors` ではツールバーが 17px 下がるが、タブの高さが変わるためで、欠けはない。

## 公開前の洗い出し:Nova 有効と無効の差(同じ原因のモジュール)

- 確かめたこと:候補の行と同じ原因(Nova 有効の要素が Nova 無効の規則に当たらない、生成ファイルが Nova 無効の値を広く書きすぎる・消しすぎる)の差が、ほかの部品にないか。全モジュールで `@media -moz-pref("browser.nova.enabled")` を持つものと、ツールバー、サイドバー、メニュー、検索バー、全タブの一覧、縦のタブ、タブグループの全要素の計算済みスタイルを、Nova 有効と無効で比べた(158 en)。
- 生成ツールの修正(`nova_classic.py`):
  - `.close-icon.findbar-closebutton` のような、クラスを重ねた要素だけで切り替わる規則は、その組み合わせのときだけ書き戻す(`:where(<組み合わせ>)` を付ける)。付けないと、同じ `.close-icon` を持つ `.tab-close-button` などに検索バーの閉じるボタンの値が当たり、角の丸みが Nova 無効と違っていた。
  - `border-style`、`border-width`、`border-color` を `border` の一部として扱う。Nova の検索欄の枠が残っていた。
  - Nova だけが付ける値を消す一覧に `order` を足した。コンテナーのタブの線の順が Nova 無効と違っていた。
  - Nova 無効の規則が自分で決める変数を、Nova が別の要素で決めているときは消す。
  - 生成した宣言の数:chrome 3743、content 1491。
- `extra` に足した規則:
  - 縦のタブでタブバーを隠すと、Nova はブックマークツールバーにタイトルバーの class(`browser-titlebar`)を付ける。背景、文字の色、ウィンドウのドラッグ、`will-change`、非アクティブ時の不透明度を、Nova 無効のツールバーと同じにした。
  - 全タブの一覧のコンテナーのタブの項目:生成ファイルが Nova だけの右の余白を消すとき、Nova 無効の `.subviewbutton` の余白まで消えていたので戻した。
- モジュールの Nova 専用の規則を消した:`ac_popup_megabar_result_separator`(行の高さ。Nova 有効と無効でどちらも 34px になった)、`findbar_compact`(検索欄の高さと左右の余白)、`custom_backforward_connected_to_location_bar`、`default_tabs_photon`、`default_tabs_photon_alt`(コンテナーの線)。生成ファイルの修正で Nova 無効と同じになり、規則がない状態で Nova 有効と無効の計算済みスタイルが同じことを確かめた。
- 候補のアイコンと種類のバッジの縦位置:Nova 無効では、アイコンとバッジ(星など)は `.urlbarView-no-wrap` の中にあり、その箱の中央にそろう。Nova 有効では `.urlbarView-row-inner` の子で、行全体の中央にそろう。タイトルより行が高い構成で、Nova 有効ではアイコンが下がっていた(`url_only`、`url_and_title_50percent_width`、依頼者の構成で 2px、`title_and_url_two_lines` のバッジで 9px)。前の確認では「アイコンの縦位置の 0.35px の差」として見落としていた(行の比較の差を、行ごとの数で確かめていなかった)。
  - 修正:`extra` で、Nova の `.urlbarView-row-body-top-no-wrap`(Nova 無効の `.urlbarView-no-wrap` の位置に置いた箱)を `anchor-name` にし、アイコンを行の流れから外して(`position: absolute`)、アイコンとバッジをその箱の中央にそろえる(`align-self: anchor-center`、バッジは `top: anchor(... center)`)。箱はアイコンの幅を内側の余白に持つ(前の負のマージンはやめた)。
  - `title_and_url_two_lines` は、URL・検索・タブなどの行を文字の並び(`display: unset`)にする。この行ではアイコンを文字の中に戻す規則(`position: static`、`align-self: auto`、`top: auto`、余白なし)をモジュールに足した。Nova 無効では何も変わらない。
  - ツールの不具合:`nova_rows.py` は、Nova の構造のセレクターを足した規則で、元のセレクターの `:not([rich-suggestion])` を Nova の大きいアイコンの行も除く形(`not_rich()`)に書き換えた結果を捨てていた。直して全モジュールにかけ直した(変わったのは上の新しい規則だけ)。
- 選べないモジュール:`ac_popup_item_title_visible_on_hover_only` は `userChrome.css` に読み込みの行がない(元のプロジェクトから)。行の確認の一つがこのオプションを有効にできず、測っていなかった。`userChrome.css` に読み込みを足した版で測り直した(下)。セレクターは `.urlbarView-row-inner` の子孫を選ぶだけで、Nova の有無で同じ要素に当たる。
- 撮影の抜け:撮影のケースに縦のタブがなかった。ケースに `prefs`(そのケースだけの設定)を足し、`tabs-vertical` を足した(`cases.py`、`shoot.py`、`shoot_case.py`)。
- 戻せない差(Firefox 側):
  - 縦のタブのサイドバーの下のボタン(`sidebar-main` の中の `.tools-and-extensions`)の間隔:Nova 有効は 12.5px、無効は 1.5px。Shadow DOM の中の規則で、`userChrome.css` からは届かない。
  - 縦のタブのピン留めの案内:Nova 有効では Firefox の JavaScript が出さない(Bug 2052309)。CSS の差ではない。

## 公開前の追加修正:ページ内検索の閉じるボタンが大きい(`close_icon_*`)

- 症状(依頼者の環境、ja、表示倍率 125%、`close_icon_windows10redv2`):ページ内検索バーの閉じるボタンのアイコンが大きい。Nova の有無と関係ない。
- 原因:`close_icon_*` は閉じるボタンの画像を差し替える(1 倍は 16px か 20px、表示倍率 110% 以上は 32px か 40px の画像)。アイコンを 16px にする規則は元のプロジェクトでコメントにされていて、ほとんどの閉じるボタンは Firefox がボタンの大きさ(幅 20px、余白 2px)で抑えている。ページ内検索バーの閉じるボタンは Firefox が `width: auto` にするので、画像そのものの大きさで描かれる。ポップアップ通知の閉じるボタンも同じで、ボタン(20px)からはみ出す。157 も同じ規則で、158 の変化ではない。
- 修正:`tools/close_icon_size.py` で、10 モジュールすべてに `.close-icon > .toolbarbutton-icon`(ボタンの画像)を 16px にする規則を足した。
- 確かめたこと(158 en、Nova 有効):10 モジュール × 表示倍率 100%・125%・200% で、ページ内検索バーとポップアップ通知の閉じるボタンのアイコンが 16px、タブの閉じるボタンは変わらず 16px。依頼者の構成(ja、125%)で Nova 有効・無効とも 16px。修正前は 7 モジュールで 20〜40px だった(画像が 16px の 3 モジュールは 100% でも 125% でも 16px)。
- 撮影の抜け:撮影は表示倍率 100% なので、2 倍の画像の大きさは確かめていなかった。手順書(6 章)に、画像を差し替えるモジュールを 125% と 200% で測ることを足した。
- 同じ原因の洗い出し:閉じるボタンの画像を差し替えるモジュールは `close_icon_*` だけ。`findbar_on_top` は自分でアイコンを 16px にしている。
- 全体の確認(en は Nova 有効、ja は既定、全 16 構成。修正前の版と比べる):差は `my-local-setup`(`close_icon_windows10redv2`)のページ内検索バーの閉じるボタン(20px → 16px)だけ(ほかは `securepage` のファビコンの揺れ)。`scene.py suite` は同じ(読めないセレクターの検査は、ツールの修正で 2 件 → 0 件)。

## 未確認・判断待ち

- #722 の文字の影は、依頼者の判断で「157・158 で再現せず、Firefox 側の描画の変化の可能性。修正不要」と記録した。

## 外部の報告

- Aris-t2/CustomCSSforFx の Discussions:2026-10 以降に更新があるのは #722 と #790。158 の報告は #722 の文字の影の 1 件(上の 9)。#722 の 161 の about:addons の報告は 158 では再現しない。153.5 ESR のアドレスバーの色の質問は ESR の追随の前なので扱わない。Issues は #797(157)が最新。この fork の Discussions は 0 件。公開の前(2026-12-08 05 時 UTC)に見直し、Discussions・Issues とも新しい書き込みなし、この fork の Discussions・Issues も 0 件。
- r/FirefoxCSS(`CustomCSSforFx` で検索、158 の公開期間 2026-10-13〜10-27 の投稿):「Vertical tab spacing?」(157、縦のタブの間隔。Firefox の不具合 bug 2077541 として報告され Nightly で修正)、「Help with CustomCSSforFx?」(サポートの場所の相談。ページ内検索バーが上に出なくなった件は 155 で修正済み)。158 の CCSS の不具合の報告は無し。

## 作業時間とトークン

| 段階 | 時間 |
| --- | --- |
| 1. 調査(2026-12-08 00:25〜01:50 UTC) | 約 1 時間 25 分(check-step 9 分、撮影 40 分、suite と menu_sweep 13 分) |

## 機械チェックの仕分け

初回は `.work/out/firefox-158`(157 のタグの CSS)、修正後は `on-work/`(`318ccf4` の CSS)。どちらも生データを `analysis/raw/firefox-158/` に写した。

| 項目 | 出どころ | 扱い | メモ |
| --- | --- | --- | --- |
| `#PanelUI-fxa-menu-setup-sync-button` | checks:gone | パッチ | アカウントのパネルから消えた。パッチ 4。修正後の実行には出ない |
| `.urlbarView-body-inner` | checks:gone | パッチ | 候補の一覧が `.urlbarView` の直下になった。パッチ 2。修正後の実行には出ない |
| `.urlbarView-body-outer` | checks:gone | パッチ | 同上。パッチ 2・4 |
| `--tab-loading-fill` | checks:varuse | パッチ | `--tab-icon-fill-loading` に改名。パッチ 1 |
| `--tab-loading-fill` | vardiff:overridden | パッチ | 同上。修正後の実行には出ない |
| `addengines` | checks:attr | 影響なし | 増えた `toggleAttribute` はアドレスバーの検索モードの切り替えボタンの「+」の印。`browser.urlbar.unifiedSearchButton.always`(既定で無効)のときだけ付く。`searchbar_glassplus_indicator_hidden` の対象の古い検索バーの `[addengines=true]` は 157 と同じ |
| `#back-button` | checks:hidden | 影響なし | 足されたのはミニウィンドウ(`:root[mini-window]`、`browser.mini-window.enabled` は既定で無効)の規則だけ |
| `#forward-button` | checks:hidden | 影響なし | 同上 |
| `#page-action-buttons` | checks:hidden | 影響なし | ミニウィンドウの規則と、入力中(`#urlbar[usertyping]`)に箱ごと隠す規則(157 は中の項目を隠していた)。CCSS は `urlbar_background_color` で背景を付けるだけ |
| `#stop-reload-button` | checks:hidden | 影響なし | ミニウィンドウの規則だけ |
| `#urlbar-container` | checks:hidden | 影響なし | 同上 |
| `#back-button` | checks:layout | 影響なし | 同上(`display: none`) |
| `#forward-button` | checks:layout | 影響なし | 同上 |
| `#navigator-toolbox` | checks:layout | 影響なし | `position: absolute` はミニウィンドウの規則だけ |
| `#stop-reload-button` | checks:layout | 影響なし | ミニウィンドウの規則だけ |
| `.searchmode-switcher` | checks:layout | 影響なし | `position: absolute` は `.urlbar[variant-b]` の中だけ。`urlbar_searchmode_switcher_hidden` は `display: none` で隠す |
| `--button-background-color-ghost-hover` | vardiff:borrowed | 実機で確認 | `tab_audio_icon` のホバーの色。Windows 用の上書きがなくなった。明るいタブの上ではほぼ同じ色(結論の 8) |
| `--urlbar-border-radius` | vardiff:borrowed | 実機で確認 | 新しい文脈の値だけ。`custom_backforward_connected_to_location_bar` は修正後の計測(結論の 6)で 157 と同じ |
| `--urlbar-component-gap` | vardiff:borrowed | パッチ | 158 で足された部品の間隔。パッチ 2 で `ac_popup_megabar_compact_results` と `identitybox_colors` が読む(修正後の実行だけ) |
| `--button-background-color-hover` | vardiff:overridden | 影響なし | `addons_manager_alternative_appearance` が about:addons に自分の値を入れる。たどった先の色が変わっただけ。about:addons の撮影は配置の差なし |
| `--button-font-size-small` | vardiff:overridden | 影響なし | 定義は同じで、たどった先の値が増えただけ。CCSS が入れるのは about:addons のボタン |
| `--message-bar-background-color` | vardiff:overridden | 影響なし | 定義は同じ。about:addons の `.message-bar` が消え、解決した値がなくなった。CCSS は自分の値を入れる |
| `--newtab-background-card` | vardiff:overridden | 影響なし | Firefox の値が 80% の半透明に。`aboutnewtab/dark_appearance` は自分の値を入れる |
| `--page-nav-button-background-color-hover` | vardiff:overridden | 影響なし | 定義は同じで、たどった先の色(Nova)が変わっただけ。CCSS の 3 モジュールは自分の値を入れる |
| `--tab-background-color-selected` | vardiff:overridden | 影響なし | 同上。タブの 4 モジュールは自分の値を入れる。タブ列の撮影と suite は 157 と同じ |
| `--toolbar-field-border-color` | vardiff:overridden | 影響なし | Firefox の値が `--border-color-deemphasized` に。`urlbar_background_old_colors`(`_lwtheme`)は自分の値を入れる |
| `--button-font-size` | vardiff:overridden | 影響なし | 新しい文脈の値だけが増えた |
| `--button-icon-fill` | vardiff:overridden | 影響なし | 同上 |
| `--button-padding` | vardiff:overridden | 影響なし | 同上 |
| `--tab-icon-fill-loading` | vardiff:overridden | パッチ | パッチ 1 の新しい名前(修正後の実行だけ)。実機で `#0A84FF` |
| `browser.theme.native-theme` | ledger:unresolved | 誤検出 | 157 と同じ。`firefox.js` に既定値がない |
| `#sidebar-header` | pref:sidebar.updatedBookmarks.enabled:jshidden | 影響なし | 正式版では無効のまま(台帳)。設定を有効にした撮影 B → C は修正の差だけ |
