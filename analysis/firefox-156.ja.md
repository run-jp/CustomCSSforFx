# Firefox 155 → 156

手順書 `docs/agent-procedure.ja.md` で進めた。対応完了。

## 結論

- **156 の重さ:中(崩れ 3 件と、何にも効かない宣言 1 件を修正)。** 155 の対応タグ `firefox-155-2026-12-07` の上に積む。
- **直したもの**
  1. **ポップアップの窓にブックマークツールバーが出る**:ルート要素の `chromehidden` 属性がなくなり、`toolbar=no` の窓には `[popup-window]` が付く。`#main-window:not([chromehidden*="toolbar"])` がすべての窓に当たり、ポップアップの窓の下端に高さ 25px のツールバーが出た。`#main-window:not([popup-window])` に置き換えた(パッチ 1)。
  2. **戻るボタンが横長の楕円になる**(`custom_backforward_connected`、`custom_backforward_connected_to_location_bar`、`_alt` 併用でも同じ。`toolbar_mode_icons_and_text` と併用したとき):アイコンの `width: 100%` と `height: 100%` から、156 ではボタンの幅が 57 → 89px、アイコンが 53 → 85px に広がり、後ろのボタンとアドレスバーが 32px 右へずれた。アイコンを `align-self: stretch` と `aspect-ratio: 1` で大きさを決めるように変えた(パッチ 3)。
  3. **`popup_menus_menu_background` の `--panel-background`**:156 では Firefox のどこからも読まれない。2 行を消した(パッチ 2)。
  4. **ポップアップの窓の下端に空の帯が出る**(`addonbar_move_bookmarks_toolbar_to_bottom` で 25px、`tabs_below_main_content` で 28px。155 のタグを 155 で見ても同じ):`#browser` の `margin-bottom` がすべての窓に当たり、ブックマークツールバーやタブ列を出さないポップアップの窓(`toolbar` なしの窓、拡張機能のポップアップの窓、chromeless の窓)にも余白が残った。`#main-window:not([popup-window])` に限った(パッチ 4・5)。
- **崩れでなかったもの**:調査のときに崩れ 2 とした「アドレスバーの検索エンジンの一覧の背景」。156 では一覧(`panel-list`)が XUL の `panel` に入り(`[inxulpanel]`)、背景は `panel` の `::part(content)` が `--panel-background-color` で塗る。モジュールの `Menu` はそこに当たっている(実機で `rgba(255, 255, 255, 0.6)`、155 と同じ値)。155 は一覧自身も同じ色を重ねて塗っていたので、ブックマークツールバーの上に重なる部分だけ 156 のほうが少し透けて見える(1 枚分)。ほかのメニューと同じ塗り方で、Firefox 側の変化。調査のときの `light-dark(#ffffff, #23222b)` は、一覧の変数の値で、156 では何も塗らない。
- **Firefox 側の変化(CustomCSSforFx なしでも同じ、修正不要)**:アドレスバーの検索モードの切り替えボタンが 2px 広く文字が右へ、サイドバーのランチャーで選択中のボタンの背景が薄く、ページ内検索の入力欄の色(dark)、ページの横スクロールバーのつまみの長さ、履歴パネルの同期の案内の位置。`scratch-bare` で 155 と 156 を撮って確かめた。
- **崩れでないと確かめたもの**:`--toolbarbutton-background-color-hover` / `-active` と `--button-background-color-ghost-hover` の値(`toolbar_mode_icons_and_text`、`tab_audio_icon`、ライト・ダークとも 155 と同じ)、`preferences_alternative_appearance_v2`(設定画面の差 36px、文字の描画の揺れ)、`.urlbarView` の `display`(候補の行の位置と大きさは 155 と同じ)、履歴のパネルの「(空)」の項目(下の「手順とツールの抜け」)。

## パッチ

| # | 内容 | ファイル | コミット |
| --- | --- | --- | --- |
| 1 | `[chromehidden*="toolbar"]` を `[popup-window]` に | `addonbar_move_bookmarks_toolbar_to_bottom`、`addonbar_move_bookmarks_toolbar_to_bottom_tabs_on_bottom_compatibility`、`addonbar_status_in_addonbar`(5 規則) | `babb538` |
| 2 | 読まれなくなった `--panel-background` を削除 | `popup_menus_menu_background.css` | `d039fe6` |
| 3 | 戻るボタンのアイコンを `width: auto; height: auto; align-self: stretch; aspect-ratio: 1` に | `custom_backforward_connected`、`custom_backforward_connected_to_location_bar` | `03dee27` |
| 4 | `#browser` の下の余白を `[popup-window]` の窓では付けない | `addonbar_move_bookmarks_toolbar_to_bottom` | `0fefe5d` |
| 5 | 同上 | `tabs_below_main_content` | `be074df` |

ツールと手順:`147c16b`(下の「手順とツールの抜け」)。

## 設定と影響

台帳の段階は 155 と同じ(`browser.nova.enabled`、`sidebar.revamp`、`sidebar.updatedBookmarks.enabled` が nightly-on)。新しい候補(`browser.ipProtection.hasSeenFeature`、`browser.netError.searchCTA.enabled`、`browser.promo.relay.enabled`、`identity.fxaccounts.telemetry.clientInfoPing.enabled`)は UI を切り替えないので載せない。

## 実機確認

Windows 11 実機の Firefox 156.0.1 と 155.0.1(en-US と ja。156 のインストーラーは `SHA256SUMS` の署名と SHA256、Authenticode を確認)。A = 155 + `firefox-155-2026-12-07`、B = 156 + 同じタグ、C = 156 + `03dee27`。撮影は作業フォルダーの `run-156/`(A・B)と `run-156c/`(C と個別の測定)にあり、リポジトリには置いていない。

| 確認 | 結果 |
| --- | --- |
| 15 ケースの撮影、en・ja(A → B) | `buttons` ケースは崩れ(パッチ 3)。そのほかは上の Firefox 側の変化だけ |
| 15 ケースの撮影、en・ja(B → C、A → C) | B → C で差があるのは `buttons` ケースの 8 画面だけ(パッチ 3)。A → C では `buttons` の差が、ほかのケースと同じ Firefox 側の変化(検索モードの切り替えボタンなど)だけになった(例:`toolbox` は A → B 4400px → A → C 4px)。ほかのケースの画面は A → B と A → C で差の量が同じ。C の `buttons` と `dark` の画像を目で見て、丸い戻るボタンとダークの表示を確かめた |
| Nova を有効にした撮影(B → C、en。C は ja も) | B → C(en)で差があるのは `buttons` ケースの 8 画面だけ(パッチ 3)。C の ja も撮影した(`nc-ja`)。Nova の崩れは下の「Nova で崩れる項目」 |
| `scene.py suite`(A、B、B をもう一度、C) | A → B、B → B(2 回目)、B → C のどれも、11 の測定がすべて同じ。suite がプロファイルを作り直すので、`urlbar` の測定が回によって分かれることはなくなった |
| `menu_sweep.py`(C、en・ja) | en・ja とも文字のずれ 0 件 |
| ポップアップの窓(`scene.py run`、`toolbar=no` の窓を開く) | 3 モジュールとも、C のポップアップの窓は `[popup-window]` が付いて `#PersonalToolbar` が `display: none`、主の窓は 155 と同じ位置と大きさ(下端 727px・高さ 25px、併用時 700px、`addonbar_status_in_addonbar` は上端 67px・高さ 30px と `::before`) |
| 検索エンジンの一覧(`popup_menus_menu_background` を有効) | 上の「崩れでなかったもの」。155・156 とも `panel` の塗りは `Menu`。白の上の画素は同じで、ブックマークツールバーに重なる部分だけ 1 枚分薄い |
| ポップアップの窓(`scene.py run`、chromeless の窓と拡張機能のポップアップの窓を開く。en・ja) | 同梱の既定構成では `#nav-bar`・`#PersonalToolbar`・メニューバーが CSS なしと同じく `display: none` で、`#browser` の位置と大きさも同じ。パッチ 4・5 の前は、モジュールを有効にすると `#browser` の高さが CSS なしの 499px(拡張機能の窓は 460px)から 474 / 471px(435 / 432px)に縮んだ。パッチ後は CSS なしと同じ。主の窓の `#browser`・タブ列・ブックマークツールバーの位置と大きさはパッチの前後で同じ |
| 戻るボタン(`scene.py run`、ボタンとアイコンの位置と大きさ) | `custom_backforward_connected` / `_to_location_bar` を、それぞれ単独、`toolbar_mode_icons_and_text` 併用、`_alt` も併用で測った。C はどれも 155 と同じ(併用時ボタン 57 × 89px、アイコン 53 × 53px、アドレスバーの位置も同じ)。`browser.uidensity` 1・2 でも 155 と同じ(アイコン 53 × 53px、単独では 36 / 44px)。`toolbar_mode_icons_and_text` だけのときも変わらない |
| `syntaxcheck.js`(タグ → `03dee27`) | 変えた 6 ファイルとも規則の数は同じ |
| `undefvarcheck.py` | 0 件 |
| `deadcheck.py --markup --all` | 156 で C を見た結果は、155 のタグを 155 で見た結果と同じ 47 行(実行時に組み立てる名前と、カスタマイズの部品の id) |
| `check-step.sh`(修正前・修正後) | どちらも完走(`check-step.done` あり、修正後は 401 s)。生データは `analysis/raw/firefox-156/`(修正後は `on-work/`)。両方の全 112 項目を下の「機械チェックの仕分け」で仕分け、`triage.py` は終了コード 0 |
| 外部の報告 | `r/FirefoxCSS` で `CustomCSSforFx` を新しい順に検索し、156 の時期の投稿を読んだ。156 固有の報告はない(下の表) |

`r/FirefoxCSS` の 156 の時期の投稿:

| 投稿 | 扱い |
| --- | --- |
| Help with CustomCSSforFx? | 崩れの話はページ内検索バーを上に置く設定だけで、155 で直した `findbar_on_top` と同じ |
| Vertical tab spacing? | Firefox 157・Nova 有効の縦タブの質問。157 で照合する |
| Whose Brave Enough To Take Over the Aris-t2 customcssforfx | 157 から崩れ始めたという話。157 で照合する |

**同じ型の洗い出し**

- パッチ 1:`chromehidden` を名指す規則は `current/` に残っていない(`samepattern.py`、`git grep`)。CCSS がルート要素(`#main-window`、`:root`)で見る属性(`uidensity`、`lwtheme`、`customizing`、`privatebrowsingmode`、`sizemode`、`lwtheme-brighttext`、`inDOMFullscreen`、`popup-window`、`lwt-toolbar-field`)は、どれも 156 のソースにある。
- パッチ 2:CCSS が入れても Firefox も CCSS も読まない変数は、`deadcheck.py --markup` で 155 と同じ(増えていない)。`--panel-background` を宣言する規則はほかにない。
- パッチ 3:`.toolbarbutton-icon` に `%` の幅と高さを両方付ける規則はこの 2 モジュールだけ。`%` の幅だけの `#forward-button` のアイコンは 156 でも 155 と同じ大きさ(上の測定)。`current/` のほかの `%` の幅(about: のページ、アドレスバーの候補、ブックマークツールバーの位置、複数段のタブの `stack`)は画像の部品ではなく、15 ケースの撮影に含まれる。
- パッチ 4・5:`#browser`、`#customization-container`、`#tabbrowser-tabbox`、`#appcontent` と、ルート要素・ツールボックス・サイドバーに余白を付ける規則を全モジュールから洗い出した。ポップアップの窓に当たって場所を取るのはこの 2 か所だけ(ほかは変数の定義と、ポップアップの窓に付かない `[customtitlebar]` の条件付き)。

**Nova で崩れる項目**(`browser.nova.enabled` は正式版で既定で無効。Nova が既定で有効になる版で直す)

| モジュール | 崩れ |
| --- | --- |
| `ac_popup_megabar_title_and_url_50percent_width` | 155 と同じ。タイトルと URL が詰まって重なる |
| `ac_popup_megabar_title_and_url_two_lines` | 155 と同じ。検索の候補の行が縦に割れる |
| `default_tabs_photon`、`default_tabs_photon_alt` | 選択していないコンテナーのタブの線:Nova は `--identity-stroke-color` から透明へ向かうグラデーション(`background-image`)で描く。モジュールの `background-color: var(--identity-icon-color)` がその下に入り、線の右端が透明にならずにモジュールの色(例:`rgb(55, 173, 255)`)で終わる。選択中のコンテナーのタブは線全体がモジュールの色。高さは 2px で、Nova なしと同じ(実機の測定と撮影) |

`default_tabs_tab_line_red_for_unloaded_tabs`、`default_tabs_tab_line_purple_in_private_mode` は、Nova でコンテナーの線の色を変えないので、Nova の線のまま(高さ 2px)。Nova は 156 でウィンドウの内側の余白(`.chrome-block`)をなくし、本文の位置が変わった(CustomCSSforFx なしでも同じ)。

**手順とツールの抜け**(`147c16b`)

| 抜け | 再現した条件 | 反映 |
| --- | --- | --- |
| `scene.py suite` の `urlbar` の測定で、アドレスバーの高さが 202px と 66px に分かれた | 同じプロファイルで suite を回し直すと、前の回の `urlbar-rows` が入れた履歴(題名に `rather`)が `rather` の検索に出る | suite は始めに撮影用プロファイルを作り直す(`--keep-profile` で省く)。`urlbar.js` と `urlbar_rows.js` は検索の終わり(`lastQueryContextPromise`)を待ち、`urlbar_rows.js` は履歴の行が 3 行そろわなければエラーを返す。`urlbar.js` は行の数も記録する |
| A の撮影用プロファイル(`profiles/fx155-en`)が古いまま suite を回すと、ツールバーの並びが違って全部の位置がずれる | 前の版の撮影で使ったプロファイルが残っている | 同上(suite の始めに作り直す)。手順書 5.5 に書いた |
| `menu_sweep.py` の ja で、履歴のパネルに id のない項目が 1 回だけ出た | 履歴が空のとき、Firefox は一覧に無効の「(空)」の項目(`places-empty-bookmarks-folder`)を入れる。起動のたびに履歴の有無が違う | `menu_sweep.py` は Places の一覧の中の項目を数えない。この項目は 155・156 とも文字の位置が見出し「最近の履歴」と同じ 16px で、ほかの項目(アイコンあり 36px)とは並ばない。Firefox の作りどおりで、崩れではない |
| `check-runner` がエージェントの一覧に出ない | セッションをリポジトリの外のフォルダーで始めた | 手順書 5 章:セッションはリポジトリのフォルダーで始める。出ないときは汎用のサブエージェントを `haiku` で起動し、`check-runner.md` の本文を指示の先頭に付ける |
| 軽いモデルが、終わった実行を「終わっていない」と返した | 実行の途中で出力のファイルを読んで推測した | `check-runner.md`:終わったかは終了コードと完了の印だけで決め、分からないときは結論を書かずに材料を返す。手順書 5 章:「終わっていない」「失敗した」と返ったら自分で確かめる |

## 未確認・判断待ち

- なし。Nova を有効にしたときだけの崩れ 3 件は「Nova で崩れる項目」に記録し、Nova が正式版で既定で有効になる版で直す。

## 作業時間とトークン

| 段階 | 時間 | トークン |
| --- | --- | --- |
| 2. 修正(2026-12-07 14:23〜15:45 UTC) | 約 1 時間 20 分(うち最終の確認の実行が約 55 分) | 主のモデル:会話の文脈で約 28 万。軽いモデル(最終の確認の実行):約 7 万 |
| 3. 記録と公開(2026-12-07 16:07〜16:15 UTC) | 約 10 分(push の許可待ちを含む) | 主のモデル:会話の文脈で約 11 万。軽いモデル:使わず |

155 は段階に分けておらず、段階ごとの時間とトークンの記録がないので、比べられない。

## 機械チェックの仕分け

| 項目 | 出どころ | 扱い | メモ |
| --- | --- | --- | --- |
| `[chromehidden` | checks:gone | パッチ | ルート要素の `chromehidden` がなくなった。パッチ 1 |
| `--panel-background` | checks:varuse | パッチ | Firefox が読まなくなった。パッチ 2 |
| `#nav-bar` | checks:hidden | 影響なし | 隠すのは拡張機能のポップアップの窓と chromeless の窓(`[web-extension-popup-window]`、`[chromeless-window]`)だけ。CCSS に `#nav-bar` 自身の `display`・`visibility` を変える規則はない。どちらの窓も `toolbar` なしで開くので `[popup-window]` も付き、パッチ 1 の条件に入る(ソース) |
| `#nav-bar` | checks:layout | 影響なし | 同上 |
| `.main-content` | checks:layout | 実機で確認 | about:preferences の `overflow: visible`。`preferences_alternative_appearance`(既定構成の about: の撮影)は 155 と同じ、`_v2` は差 36px が文字の描画の揺れだけ(実機確認の表) |
| `.urlbar-input-box` | checks:layout | 実機で確認 | `display: flex` の明示。`identitybox_colors` と `ac_popup_megabar_compact_results` は `urlbar` と `my-local-setup` の撮影で 155 と同じ(Firefox 側の変化を除く) |
| `.urlbarView` | checks:layout | 実機で確認 | `display` の宣言の順序が変わった。候補の行の位置と大きさは 155 と同じ(`urlbar` の撮影と suite の測定) |
| `--button-text-color` | vardiff:borrowed | 影響なし | `.searchmode-switcher`(アドレスバーの検索モードの切り替えボタン)の中の定義が消えただけ。CCSS がこの変数を使うのは about:addons で、そこでの定義は 155 と同じ |
| `--toolbarbutton-background-color-active` | vardiff:borrowed | 実機で確認 | `--button-background-color-ghost-active` をたどるようになった。`toolbar_mode_icons_and_text` で読む値はライト・ダークとも 155 と同じ(実機) |
| `--urlbarView-second-line-indent` | vardiff:borrowed | 実機で確認 | 定義は同じで、たどった先の `--urlbar-basic-component-size` が変わった。`ac_popup_megabar_title_and_url_two_lines` は `urlbar` の撮影で 155 と同じ。Nova での崩れは「Nova で崩れる項目」 |
| `--button-background-color-ghost-hover` | vardiff:borrowed | 実機で確認 | 新しい定義はフォームの自動補完の行(`autocomplete-row-item`)の中だけ。`tab_audio_icon` で読む値は 155 と同じ(実機) |
| `--toolbarbutton-background-color-hover` | vardiff:borrowed | 実機で確認 | 同上(`--button-background-color-ghost-hover`)。値は 155 と同じ(実機) |
| `--urlbar-height` | vardiff:borrowed | 影響なし | 新しい定義は新しいタブのページの `moz-urlbar`(コンテンツの中)だけ。`megabar_expanding_breakout_disabled` が効くツールバーのアドレスバーは `my-local-setup` の撮影で 155 と同じ |
| `--urlbar-input-container-padding` | vardiff:borrowed | 影響なし | 同上 |
| `--background-color-canvas` | vardiff:overridden | 影響なし | 定義は同じで、たどった先のテーマや新しい文脈の値が増えただけ。`addons_manager_alternative_appearance` は about: の撮影(default・dark・alpenglow)で 155 と同じ |
| `--button-background-color-hover` | vardiff:overridden | 影響なし | `.searchmode-switcher`(アドレスバーの検索モードの切り替えボタン)の中の定義が消えただけ。CCSS がこの変数を使うのは about:addons で、そこでの定義は 155 と同じ |
| `--button-border` | vardiff:overridden | 影響なし | `.searchmode-switcher`(アドレスバーの検索モードの切り替えボタン)の中の定義が消えただけ。CCSS がこの変数を使うのは about:addons で、そこでの定義は 155 と同じ |
| `--button-icon-fill` | vardiff:overridden | 影響なし | 新しい文脈の値が増えただけ。`tab_audio_icon_colorized` は `my-local-setup` の撮影で 155 と同じ |
| `--button-size-icon-small` | vardiff:overridden | 実機で確認 | トークンの既定値が `--button-min-height-small` をたどるようになった。`tab_audio_icon` は自分で 22px を入れ、アイコンの大きさは 155 と同じ(実機) |
| `--button-text-color-hover` | vardiff:overridden | 影響なし | `.searchmode-switcher`(アドレスバーの検索モードの切り替えボタン)の中の定義が消えただけ。CCSS がこの変数を使うのは about:addons で、そこでの定義は 155 と同じ |
| `--panel-background` | vardiff:overridden | パッチ | 同上。パッチ 2 |
| `--panel-background-color` | vardiff:overridden | 実機で確認 | 定義は同じで、たどった先の値が増えただけ。`popup_menus_menu_background` の塗りは 155 と同じ `Menu`(実機。結論の「崩れでなかったもの」) |
| `--button-font-size-small` | vardiff:overridden | 影響なし | 新しい定義は印刷のダイアログの `#orientation-control` の中だけ。CCSS が入れるのは about:addons のボタン |
| `browser.theme.native-theme` | ledger:unresolved | 誤検出 | 155 と同じ。既定値がない |
| `browser.design-tokens.nova` | ledger:unresolved | 誤検出 | 155 と同じ。参照はコメントだけ |
| `browser.privateWindowRedesign.enabled` | ledger:unresolved | 影響なし | 156 で増えた参照は案内のメッセージの表示条件(`OnboardingMessageProvider`)だけ。既定値も CSS の分岐もない |
| `--urlbarView-second-line-indent` | pref:browser.nova.enabled:off-to-on:gone | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.urlbarView-body-inner` | pref:browser.nova.enabled:off-to-on:kind | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.urlbarView-userContext-icon` | pref:browser.nova.enabled:off-to-on:kind | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.urlbarView-userContext-iconMode` | pref:browser.nova.enabled:off-to-on:kind | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.urlbarView-userContext-textMode` | pref:browser.nova.enabled:off-to-on:kind | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--urlbarView-second-line-indent` | pref:browser.nova.enabled:off-to-on:vardef | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `#appMenu-fxa-label2` | pref:browser.nova.enabled:off-to-on:hidden | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `#browser` | pref:browser.nova.enabled:off-to-on:layout | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.panel-header` | pref:browser.nova.enabled:off-to-on:layout | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.urlbarView` | pref:browser.nova.enabled:off-to-on:layout | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.urlbarView-row-body-top` | pref:browser.nova.enabled:off-to-on:layout | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.tab-icon-stack` | pref:browser.nova.enabled:on:kind | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.urlbarView-body-inner` | pref:browser.nova.enabled:on:kind | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `#customization-container` | pref:browser.nova.enabled:on:layout | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `#sidebar-container` | pref:browser.nova.enabled:on:layout | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `.urlbarView` | pref:browser.nova.enabled:on:layout | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `#sidebar-box` | pref:sidebar.revamp:off-to-on:layout | 影響なし | `sidebar.revamp` の中の `position: relative` で、155 と同じ規則。`sidebar-bars` の撮影は Firefox 側の変化だけ |
| `#sidebar-header` | pref:sidebar.revamp:jshidden | 影響なし | 155 と同じ分岐。`sidebar-bars` の撮影は Firefox 側の変化だけ |
| `#sidebar-header` | pref:sidebar.updatedBookmarks.enabled:jshidden | 影響なし | 同上 |
| `--button-background-color-ghost-hover` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbarbutton-background-color-active` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbarbutton-background-color-hover` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--urlbar-input-container-padding` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-background-color-hover` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--panel-background-color` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-icon-fill` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-padding` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-size-icon` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--panel-menuitem-padding` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--panel-padding` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--tab-min-height` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbarbutton-padding-inner` | pref:browser.nova.enabled:on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-background-color-ghost-hover` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-text-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--chrome-content-separator-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--focus-outline-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--link-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-background-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbarbutton-background-color-active` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbarbutton-background-color-hover` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--urlbar-height` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--urlbar-input-container-padding` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--urlbarView-second-line-indent` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--tabs-navbar-separator-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-text-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--background-color-canvas` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-background-color-hover` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-border` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-border-color-ghost` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-icon-fill` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-size-icon` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-text-color-hover` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--content-search-handoff-ui-caret-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--content-search-handoff-ui-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--content-search-handoff-ui-fill` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--icon-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--message-bar-background-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--newtab-text-primary-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--newtab-text-secondary-text` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-background-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-background-color-hover` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-text-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-text-color-hover` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-text-color-selected` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--panel-background-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--panel-text-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--tab-background-color-selected` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--tab-min-height` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-field-background-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-field-background-color-focus` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-field-border-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-field-border-color-focus` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-field-text-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbar-field-text-color-focus` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--toolbarbutton-padding-inner` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--button-padding` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--content-search-handoff-ui-background-color` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-background-color-selected` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--page-nav-button-indicator-width` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--panel-border-radius` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--panel-menuitem-padding` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--panel-padding` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--tab-loading-fill` | pref:browser.nova.enabled:off-to-on-vardiff | 実機で確認 | Nova を有効にしたときの変化(正式版では既定で無効)。Nova を有効にした撮影(B → C、en・ja)で見た崩れは「Nova で崩れる項目」に載せ、正式版で既定で有効になる版で直す |
| `--chrome-content-separator-color` | pref:sidebar.revamp:off-to-on-vardiff | 影響なし | 155 と同じ分岐。`sidebar-bars` の撮影は Firefox 側の変化だけ |
| `--button-border` | pref:sidebar.revamp:off-to-on-vardiff | 影響なし | 155 と同じ分岐。`sidebar-bars` の撮影は Firefox 側の変化だけ |
| `--button-border-color-ghost` | pref:sidebar.revamp:off-to-on-vardiff | 影響なし | 155 と同じ分岐。`sidebar-bars` の撮影は Firefox 側の変化だけ |
