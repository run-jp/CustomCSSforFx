# Firefox 161 → 162

手順書 `docs/agent-procedure.ja.md` で進めている。調査(セッション 1)と修正の途中(セッション 2)まで。ブランチ `fix162`(push していない)。続きは末尾の「引き継ぎ」。

A = Firefox 161.0.1 + `firefox-161-2026-12-11`(`51061bbf`)、B = Firefox 162.0 + 同じタグ。162 は `browser.nova.enabled` がロックされているので、撮影は Nova の既定(Nova 有効)だけ。撮影は作業フォルダーの `run-162`(`a-en`、`a-ja`、`b-en`、`b-ja`、`report-ab-*`、156 の基準との比較 `report-156-on-*`、`suite/`、`sweep-b-*`、`chromeurls.txt`、`probe-a.json` / `probe-b.json`、`nova-scenes-on-h.txt` / `-v.txt`、`urlrows/`、optcheck 2/4 の `opt-b.json`、PDF の表示 `pdf/`、コンテナーの設定 `containers/`、rem の確認 `rem/`)。静的チェックは `.work/out/firefox-162`、Nova のモジュールの作り直しの試しは `.work/out/nova-162`。

## 結論

- **確定**
  1. **Nova のロック**:162 の `firefox.js` は `browser.nova.enabled` と `browser.newtabpage.activity-stream.nova.enabled` を `locked` で `true` にする。about:config では Nova 無効にできない。AutoConfig の `unlockPref` で外せる(確認用の Firefox だけで確認。外すと値はユーザーの設定に従う)。Nova 無効の CSS(`view-proton.css`、`-moz-pref("browser.nova.enabled")` の分岐 223 ファイル、`not` の分岐 53 ファイル)は残っている。CustomCSSforFx の Nova のモジュールは、すべての利用者で常に効く。
  2. **検索バー `findbar_compact`(既定で無効)**:162 の `findbar.css` は `.findbar-container` の `height` を `min-height` にした。モジュールは `height: unset` だけなので、32px(コンパクトでは 28px)の最低の高さが残る。suite の `findbar`:開いた検索バーの高さ 22px → 29px。同じ型(`height` → `min-height`)の変更は 161 → 162 でこの 1 件だけ。`.findbar-container` に触れるモジュールは `findbar_compact` と `findbar_on_top` だけで、高さは前者だけ。
  3. **分割表示の下の欄の名前の変更**:162 は `split-view-footer` を `address-footer` にした。`nova_classic_appearance_extra.css` の `split-view-footer` の規則(選択していない側の欄の位置)は当たらなくなった。`nova_uncovered.py` は 161 の 115 件 / 65 セレクター → 162 の 118 件 / 67 セレクターで、増えたのはこの `address-footer` の `inset-*` と `.split-view-panel.deck-selected::after` の `outline-offset`。ほかに `split-view-footer` を書いたモジュールはない。
  4. **コンテナーの設定(持ち越し b)**:156 と比べた(`containers/ctn-page-*`、`ctn-dlg-*`)。
     - 設定のページ(about:preferences#containers):一覧のアイコンが小さい。162 の `preferences.css` は Nova の分岐で `.containers-identity-item` に `--box-icon-padding` を足し、`moz-box-common.css` がアイコンの内側の余白にする。生成したモジュールは色(`--box-icon-start-fill`)だけ戻し、Nova だけの変数は戻さない。ページの上の「組織の管理」の欄と検索欄も 156 より上に詰まる(検索欄 y 115 → 88)。
     - 編集の窓(`chrome://browser/content/preferences/dialogs/containers.xhtml`):色の見本が Nova の色(灰・水色・緑の色合いが違う)、ボタンが紫の丸い形、入力欄が丸い。生成したモジュールには `.container-editor` の規則があるのに効かない。設定のページの小窓は内容のドキュメント(content の docshell)なので `userChrome.css` が当たらず、`nova_classic_appearance_content.css` は `url-prefix("about:")` だけなので当たらない。同じ形の小窓は `preferences/dialogs/` に 17 個(`applicationManager`、`browserLanguages`、`colors`、`connection`、`containers`、`dohExceptions`、`fonts`、`languages`、`permissions`、`selectBookmark`、`siteContainer`、`siteDataRemoveSelected`、`siteDataSettings`、`sitePermissions`、`syncChooseWhatToSync`、`translations`、`vpnSiteRule`)。どれも Nova のトークンのまま(未撮影)。
     - 162 でロボットのアイコン(`identity-icon-robot`)が増えた。156 にはない部品。
  5. **156 の基準との違い(持ち越し c)**:162 の Nova 有効 + CustomCSSforFx を `baseline/nova-off-156` と比べた(`report-156-on-*`、`scenes-156-on-*.txt`、`probe-156-b.txt`)。161 の 7 つのうち:
     - サイドバーの中身の左の余白 0 → 6px:**162 でなくなった**。162 の `sidebar.css` が隠したサイドバーの列の左の余白 0 を Nova の側に移し、Nova 有効では 0 になる(実機:`#sidebar` x 6 → 0、幅 334 → 340。156 と同じ)。
     - アプリメニューの履歴のアイコンの色(灰色 → 黒)、検索エンジンのボタンの文字と枠の色、タブの一覧の見出し 10.8 → 12px、ログインの案内の間隔 8 → 6px、my-local-setup のブックマークの間隔、コンテナーのメニューのアイコンの位置とダウンロード完了の印の色:**162 でも残る**(値は 161 と同じ)。
     - 162 で増えた違い:カスタマイズの画面(見出しの文字 15.6 → 17.6px、説明 13.2 → 13.6px、`#customization-header` 14.4 → 13.6px、下の欄の線の色、パレットの項目の薄さ 0.5 → 0.6、`#widget-overflow-fixed-list` の高さ 191 → 187px)。どれも `customizeMode.css` の px と数値をトークンにした変更で、Nova の分岐の外。ボタンの `moz-button` への置き換え(カスタマイズの「完了」「リセット」、ダウンロードのブロックの「許可」「削除」、プライベートの窓のダウンロードの欄のボタン、通知バーのボタン:高さ 30 → 24px)。
  6. **トークンの値の変化**:`tab.tokens.css` のダークのタブグループの色(9 色すべて。たとえば青の背景 blue-10 → blue-30、文字 blue-60 → blue-90)が Nova の分岐の外で変わった。`tokendiff.py` は `tokens-*.css` だけを見るので出ない(ツールの抜け)。

- **疑い**
  7. **px → rem**(`remtokens.py` 52 件):実機で確かめたもの:履歴の消去の窓(`sanitizeDialog_v2.css`)は 161 より小さい(余白 16 → 12px、項目の間 4 → 3px。窓が約 4px 低い)。データの取り込みの窓(`migration-wizard.css`)は 8px 低い(306 vs 314px。中身は `<migration-wizard>` の Shadow DOM)。拡張機能のパネル(`unified-extensions.css` 2 → 1.5px、4 → 3px)は `nova_scenes.js` の `ext` で 161 と同じ。about:privatebrowsing は差なし、about:sessionrestore は 108px の差(ボタンの文字)。UITour(案内のときだけ)、about:tabcrashed、blockedSite は測っていない。
  8. **既定のファビコンの地球の絵**:162 のブックマークツールバーとタブの地球のアイコンの線が 161 より太い(`page-icon:` の既定の絵。CSS と `defaultFavicon.svg` は同じ)。原因は未確認。
  9. **縦のタブ**:タブが `display: flex` → `grid`(`nova_scenes.js` の縦のタブの全場面、62 件)。位置と大きさは変わっていない。
  10. **タブグループのパネル**:`#tabgroup-preview-panel` の `margin-left` −4px → 12px(位置は同じ)。色の見本は `moz-visual-picker` になり、Nova だけの `--visual-picker-item-border-radius` は戻らない(撮影の場面にない)。
  11. **通知バー `notification_old_size`(既定で無効)**:`.notification-button` は `moz-button` の外側になった。`min-height` と文字の大きさが中のボタンに届くかは未確認。
  12. **about:addons の文字の描き方**(ja の A/B だけ):左の欄とボタンの文字のにじみの方式が違う。en では出ない。描画の揺れの可能性。

- **確かめて差がなかったもの**:A/B の撮影の差は about:license の中身(Firefox のページの変化)とサイドバーの 6px(上の 5)だけ。menu_sweep は両言語 `out of line: 0`。`chromeurls.txt` 74 件、欠け 0。styleprobe の A/B はレイアウトの変化 0(`.tab-group-editor-swatch` などはパネルを開くまで作られない)。タスクバータブの窓は 161 と同じ寸法(アプリメニューのボタン 89×22、戻る x 117、アドレスバー x 340)、`taskbartab_root.py --check` 0 件。プライベートの窓の印(`Aris-t2/CustomCSSforFx#722`)は CustomCSSforFx ありでは 161・162 とも出ない。アプリメニューのアカウントの行、「サイトの不具合を報告」のボタン、音声・PiP のアイコンの場所の変更は、撮影で差なし。

- **判断が要るもの**
  13. **PDF の表示(持ち越し a)**:162 の `viewer.css` に `@media -moz-pref("pdfjs.enableNova") and -moz-pref("browser.nova.enabled")` の分岐が 80 ある。`pdfjs.enableNova` は既定で `true`、ロックされていない。JS の切り替えはない(CSS だけ)。`pdfjs.enableNova=false` で上の帯は 156 と同じ見た目に戻る(`pdf/pdf-162-pdfjsoff.png`)。Nova のときだけ「PDFs just got easier」の案内の帯が出る。`userContent.css` で戻すなら、`nova_classic.py` を `viewer.css` に広げ、2 つの条件の `@media` を扱う必要がある。
  14. 上の 4〜6 と 7 の項目ごとに、156 に戻すか。
  15. optcheck の `config/custom_tab_color_settings`:明るい文字の暗いテーマ(`lwt-dark`)で、背景のタブの文字が読めない(1.35:1)。161 でも同じ(前の版から)。
  16. 台帳の候補 `browser.smartwindow.agent.suggestions.enabled`、`browser.smartwindow.firstrun.singlePageWithAutoModel`(AI の窓。UI の切り替えではなさそう)。

## 手順とツールの抜け

- 撮影用の `tools/visual/user.js` に `browser.bypassAutoTriggerActions` を足す案(手元だけ。新しいプロファイルの最初の起動でタスクバーへのピン留めの OS の確認が出て、撮影の妨げになった。`PIN_FIREFOX_TASKBAR_WIN_OS_PROMPT`)。
- `docs/procedure/5-1-static.ja.md` の変更案(手元だけ):Nova がロックされた版では Nova 無効の撮影・記録を取らず、Nova 有効を基準と比べる。`tokendiff.py` が見ない `*.tokens.css` を `cssdiff.txt` で見る。
- `nova_uncovered.py` は変数を数えないので、Nova だけの変数(上の 4 の `--box-icon-padding`、10 の `--visual-picker-item-border-radius`)が出ない。
- Nova のモジュールは、設定のページの小窓(`chrome://` の内容のドキュメント)に届かない(上の 4)。

## 作業時間

- 00:38〜04:30(UTC)。うち撮影などの連続実行 01:46〜03:49。利用上限での中断を含む。

## 引き継ぎ(セッション 2 の終わり)

ブランチ `fix162`(push していない)。`work` の上に、調査メモ `22f72dd2`、CSS `ac4fb41e`、ツールと手順 `c142521d`。手順書と撮影用の `user.js` は `work` の `13573c6e`(依頼者の OK 済み。fix162 はこの上)。

- **済んだ修正**(`ac4fb41e`、`c142521d`)
  - 確定 2(`findbar_compact`)、3(`address-footer`)、4(設定の小窓に `nova_classic_appearance_content.css` を届ける)、6(タブグループの色)、15(`custom_tab_color_settings`)。
  - 疑い 7:`tools/pxkeep.py` で、固定の値がトークンになって寸法が変わった宣言を 156 の値に戻す(窓 70 件、ページ 59 件)。疑い 10(色見本の角)、11(通知バーのボタンの文字。`--button-font-size`)。
  - 履歴の消去の窓:依頼者の判断「3 点とも戻す」で、題名の中央寄せ・右上の閉じるボタン・赤い「削除」を 156 の形に。項目の間の余白も 156 に。窓から開いたもの(`R3-SAN`/`R6-SAN`)と設定から開いたもの(`R5-SANP`/`R6-SANP`)で 156 と同じ(文言の違いを除く)。ライブラリから開いたものは寸法を測って同じ(ボタンの枠の色 `buttonborder` は Firefox の描画の変化、幅 15px の差は文言の長さ)。
  - データの取り込みの窓:背景色(設定が足す `preferences.css` の `--background-color-canvas`)と中身の幅(`22.34em`)を 156 に。`R6-MIG` で 156 と同じ。
  - about:addons:右の余白 22.5px をなくし、見出しと検索欄の位置を 156 に(`R6-AD`)。空の一覧の案内のカードは 162 の新しい部品。
  - 縦のタブの閉じるボタンと先頭のタブ、隠したサイドバーの列の余白、タブのプレビューの角(156 と同じ 8px なので規則を消した)。
- **確かめが残っているもの**
  - `c142521d` の最後の `pxkeep.py` の変更(`:not()` の対象を詳細度と条件で選ぶ)で書き直した `pxkeep.py: begin` 〜 `end` は、実機で未確認。きっかけは、`#nav-bar` の `toolbarspring` の `min-width` が 1px → 10px になったこと(`run-162/fix3/scenes-156-h.txt`、この変更の前の版で撮ったもの)。`nova_scenes.js`(横・縦)と `styleprobe.py` を取り直し、156 の基準と比べる。
  - `run-162/fix3/scenes-156-v.txt` と `probe-156.txt`(上の変更の前)は読んでいない。
  - 通知バー(`--enable notification_old_size`)、縦のタブ、サイドバーの直しの再確認。
  - 設定の小窓 17 個の 156 との比較(撮影のスクリプトは用意したが未実行)。
  - 疑い 8(地球のアイコン):161 と 162 は同じ絵で、156 との差は描画の変化(CSS では戻せない)と見ている。記録だけ。疑い 9(縦のタブの grid):見た目は変わらない、記録だけ。疑い 12:ja の about:addons を撮り直す。
  - 判断が要るもの 13(PDF の表示):依頼者の判断「userContent で戻す」。未着手(`nova_classic.py` を `viewer.css` の 2 つの条件の `@media` に広げる)。
  - 判断が要るもの 14 の残り(156 の基準との違いのうち、Firefox の部品の変更による差):依頼者の判断「全部戻す」。上の済んだもの以外(アプリメニューの履歴のアイコンの色、検索エンジンのボタンの色、タブの一覧の見出し、ログインの案内の間隔、コンテナーのメニューのアイコン、ダウンロード完了の印の色など)を一つずつ確かめる。
  - 台帳の候補 16 は UI の切り替えではないと見て足さない(確かめが要る)。
  - 同じ書き方のモジュールの洗い出し:`moz-button` の文字の大きさ(該当なし)、`searchmode-switcher` の muted の変数(Firefox で 1 か所だけ)まで。ほかの直し(`min-height`、タブの文字の色)の洗い出しは未了。
  - `nova_uncovered.py` が Nova だけの変数を数えない抜け(手順とツールの抜けの 3 つ目)。
- **最後にやること**:静的チェック(`check-step.sh`、`refcheck`、`undefvar`、`deadcheck`、`nova_uncovered`)、撮影(A/B、156 の基準との比較、suite、optcheck で触ったモジュール、en/ja)、メモの結論の書き直し、最終報告。
- **手元だけのもの**:`fix162` のコミットはすべてローカル(`work` の `13573c6e` もローカル)。`.work/out/firefox-162-fix` に `check-step.sh` を修正後の CSS で実行中(切り離して起動。終わったかは `.work/out/check-step-162-fix.log` の `exit=`)。Firefox は動いていない。撮影の出力は作業フォルダーの `run-162/px`、`fix3`、`dlg`。
