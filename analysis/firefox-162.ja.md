# Firefox 161 → 162

手順書 `docs/agent-procedure.ja.md` で進めている。調査、修正、リリースの準備まで済んだ。ブランチ `fix162`(push していない)。公開の手順は末尾の「引き継ぎ」。

A = Firefox 161.0.1 + `firefox-161-2026-12-11`(`51061bbf`)、B = Firefox 162.0 + 同じタグ。162 は `browser.nova.enabled` がロックされているので、撮影は Nova の既定(Nova 有効)だけ。撮影は作業フォルダーの `run-162`(`a-en`、`a-ja`、`b-en`、`b-ja`、`report-ab-*`、156 の基準との比較 `report-156-on-*`、`suite/`、`sweep-b-*`、`chromeurls.txt`、`probe-a.json` / `probe-b.json`、`nova-scenes-on-h.txt` / `-v.txt`、`urlrows/`、optcheck 2/4 の `opt-b.json`、PDF の表示 `pdf/`、コンテナーの設定 `containers/`、rem の確認 `rem/`)。静的チェックは `.work/out/firefox-162`、Nova のモジュールの作り直しの試しは `.work/out/nova-162`。

## 結論

Nova がロックされたので、見た目の基準は Firefox 156.0.1(Nova 無効)だけになった。依頼者の判断は「156 との違いは全部戻す」。違いのうち CSS で戻せるものはすべて直した。

- **確定(直したもの)**
  1. **Nova のロック**:162 の `firefox.js` は `browser.nova.enabled` と `browser.newtabpage.activity-stream.nova.enabled` を `locked` で `true` にする。about:config では Nova 無効にできない(AutoConfig の `unlockPref` で外せるが、確認用の Firefox だけで使う)。Nova のモジュールはすべての利用者で常に効く。
  2. **検索バー `findbar_compact`**:`.findbar-container` の `height` が `min-height` になり、22px → 29px に伸びた(`ac4fb41e`)。
  3. **分割表示**:下の欄の名前の変更(`split-view-footer` → `address-footer`)、タブの間隔と余白、折りたたんだ縦のタブでの位置(標準とコンパクト)(`ac4fb41e`、`df3225d1`、`f09a7734`、`b8b517e8`、`8cbaf7e7`)。
  4. **設定の小窓(17 個)とコンテナーの設定**:`chrome://` の内容のドキュメントなので `userChrome.css` が当たらない。`nova_classic_appearance_content.css` を届かせた(`ac4fb41e`)。
  5. **トークンになった固定の値**:px・数値・色がトークンに置き換わり、大きさや色が変わった宣言を `tools/pxkeep.py` で 156 の値に戻す(窓 96 件、ページ 61 件)。カスタマイズの画面、履歴の消去の窓、ダウンロードの欄の文字の大きさ(係数の変数がなくなった)、案内の吹き出しのボタンの色などを含む。
  6. **タブグループの色**:`tab.tokens.css` のダークの 9 色が Nova の分岐の外で変わった。
  7. **PDF の表示**:`viewer.css` の Nova の分岐を `nova_classic.py` で戻す(依頼者の判断「userContent で戻す」)(`c0c75022`〜`73a7c02a`)。
  8. **履歴の消去の窓**:題名の中央寄せ、右上の閉じるボタン、赤い「削除」(依頼者の判断「3 点とも戻す」)。
  9. **システムカラー**:`ButtonBorder` の線の色が明るい配色で rgb(143,143,157) → rgb(129,127,132)、暗い配色で rgb(148,146,151)。`ThreeDShadow` など 3 つは暗い配色だけ変わる。利用者のスタイルでは定義し直せないので、使っている宣言を `tools/syscolors.py` で書き直し、要素名だけの規則と変数は手で書いた(`ae9536a0`、`dca78b46`、`283778a4`)。履歴、ページの情報、Firefox について、ブックマーク、履歴の消去、ファイルを開く窓の枠に出ていた。
  10. **展開した縦のタブ**(157 から。これまで比べていなかった):タブの高さが 2px 低い(`contain-intrinsic-block-size` が文字の余白を含まない。`classic_squared_tabs` と `_australized`)、「新しいタブ」の文字の色(`e2b4852a`、`25429cbe`)。
  11. **無効なボタン**:ブックマーク、サイドバーの見出し、履歴の窓のボタンが、灰色の文字から薄さ 0.5 になった(`toolbarbutton.css`)(`a4cd3efa`、`d3f05896`)。
  12. **履歴の窓の検索欄**(暗い配色の背景、枠の濃さ)、**ドロップダウンの枠**(`menulist` が Nova の `--select-border-color` を使う。ブックマークの保存先の欄)(`a4cd3efa`)。
  13. **サイドバーの見出しの文字の色**(暗い配色で rgb の差 2)(`cff82e8e`)。
  14. **コンパクトのブックマークバー**:ブックマークの左右の間隔が 1px でなく 2px になっていた。Firefox の変化ではなく、`bookmarks_toolbar_old_height`(160 で足した規則)と `pxkeep.py` の規則が、コンパクトの規則(`margin-inline: 1px`)に勝っていた(`3bc23e44`、`f0081a86`)。
  15. **明るい文字の暗いテーマの `custom_tab_color_settings`**:背景のタブの文字が読めなかった(1.35:1。161 でも同じ)(`ac4fb41e`)。
  16. `tabs_below_main_content` の暗い配色の線の色(`f29f41ab`)。
  17. **サイドバーのパネル**:160 から見出しがパネルのページの外(窓の側)にあり、枠・背景が見出しを含まず、検索欄が 12px 低かった。見出しを枠の中に戻し、履歴・同期タブ・カスタマイズ・パスワード・拡張機能のパネルの余白、閉じるボタンの地の色も 156 と同じにした。パスワード・AI チャットボット・ページの補助のパネルは、Nova の値を戻す規則が当たっていなかった(`nova_classic.py` の対象に足した)(`2c534dda`)。
  18. **アイコンの差し替えのオプションと「すべてのタブ」のボタン**:この版の作業で足した規則が、アイコンのオプション(19 個)に勝っていた。「新しいタブ」の文字と、折りたたんだ縦のタブの閉じるボタンの色も同じ(`5cc0b594`)。
  19. **`toolbar_icons_old_color`** がプライベートウィンドウで効かなかった(161 から)(`2c534dda`)。
  20. **オプションを切った構成だけに出る差**(`841fed0f`)。既定のオプションが値を決めるので、既定の構成では見えなかった。
      - ナビゲーションバーの両端の余白 8px → 4px(コンパクト 6px → 4px)、タイトルバーありのタブの帯の両端(161 も同じ)。
      - 分割表示のタブの高さ(36px → 24px。この版で足した規則が原因)、左右の余白、タブの間の線の位置。
      - 縦のタブで、ブックマークツールバーと通知の帯に背景色が付いていた(156 は透明で、タイトルバーの色が見える)。
      - コンパクトのパネルのメニュー項目の高さ 24px → 28px(`--panel-menuitem-padding-block` 4px → 6px。Nova の分岐の外。161 も同じ)。

  21. **閉じたパネルの余白・文字・色**(`392944a4`)。どの場面でも開かないので、ウィンドウの全要素の計算済みスタイルを 156 と比べて見つけた。
      - 翻訳、サイト情報、保護、プロファイラー、アカウントのパネルの見出し・説明・下の帯の余白と文字の位置。原因は `nova_classic.py` の書き戻し:1 つの要素に別の名前で当たる、より詳細な Firefox の規則(`.panel-header` に対する `#select-translations-panel-header-row`)に、`!important` の値が勝っていた。
      - サイト情報のパネルの「安全でない接続」の部分が、安全な接続でも出る(Nova の規則の順序)。
      - アカウントのカードとログインのボタンの大きさ、案内の吹き出しのボタンの余白、状態の文字の枠の色(`syscolors.py` の規則が勝っていた)、パスワードのパネルの入力欄の枠、説明のリンクの並び、ダイアログの外枠、コンパクトのログインの案内など、部品ごとの値。
      - 書き戻した規則は、同じ部品を使う別のウィンドウにも当たる(ブックマークの編集ウィンドウの保存先の欄が 16px 広がった)。`window_scan.js` で確かめる(`32fe17b8`)。
  22. **部品の中のボタン**(`392944a4`):要素名だけの `button` の規則が `moz-button` の内側(Shadow DOM)にも届き、ホバーと無効のときに背景と枠が付いていた。
  23. **ブックマークメニューの行** 32 → 33.5px(`392944a4`):メニューのアイコンの余白の規則(`ac4fb41e` で足したもの)が、ブックマークの行の例外に勝っていた。変数だけを変えるようにした。
  24. **縦のタブの端の影と、サイドバーの区切り線**(`392944a4`):一覧があふれたときの端を、162 はマスクでぼかす(156 は薄い影)。161 用の対策が効かなくなっていた。折りたたんだサイドバーのタブと道具の間の線は、162 ではあふれたときだけ出る。

  32. **PDF ビューア**(`a3a968f7`、`34732b44`、`e3457e5b`):サイドバーのボタンの角と焦点の枠、リンク、署名のタブ、検索の帯、ツールの小さな面、ホバーと焦点の状態。`pdf_scan.js` が閉じた面と焦点の状態を見ていなかった。
  33. **ホバー・焦点・押した状態**(`e3457e5b`、`f890b7b6`):窓のボタン、アドレスバーの候補行のホバーの濃さ(17%)など。これまでの比較は通常の状態だけだった。
  34. **ページのメニューとダイアログ**(`b9ed7d28`、`f890b7b6`):`panel-list`、`dialog` の枠・余白・地の色(設定の小窓と about:logins の暗い配色を含む)。
  35. **縦のタブの道具の列**(`6a920be2`):折りたたんだ帯の `gap` が 2 段に折り返した行の間に入り、12.5px 離れていた。区切り線の地の色も戻した。
  36. **プライベートウィンドウのページ**(`78437c69`):Nova の背景の絵、上に寄った配置、狭い案内の欄。`body::before` と並べ方の変化で、色と大きさだけの比較では出なかった。文言は Firefox の変更なので残る。
  37. **別ウィンドウのボタン**(`e4c100d7`、`f3dd9585`):ピクチャーインピクチャーの操作ボタンに暗い地の色が付き、画面共有の表示の停止・最小化のボタンのホバーが灰色になっていた。生成した要素名だけの規則(`:root button:where(:hover)` など)が `!important` で、その窓の `player.css`、`webRTC-indicator.css` に勝っていた。`nova_classic.py` で、要素名だけの規則とブックマークのパネルの規則(`editBookmarkPanel.css`)をブラウザーの窓に限った。
  38. **ピクチャーインピクチャーの小さな面**(`f3dd9585`、`cc93910b`):再生速度と字幕の面の余白、文字の大きさと書体、全画面のアイコンの大きさ、焦点の枠。字幕の面は部品が変わったので、位置を画像で合わせた。
  39. **データの取り込みの窓**(`e4c100d7`〜`c46a59c6`):窓として開くと `userChrome.css`、設定の小窓として開くと `userContent.css` が当たる。窓の側に規則がなく、余白・ボタンの枠・メニューの色が違っていた。`pxkeep.py` は両方に書く。
  40. **履歴・ページの情報・Firefox について の窓**:検索欄の焦点の枠、説明の文字の色、開閉ボタンと無効なボタンの枠の色(`e4c100d7`、`f3dd9585`)。
  41. **Firefox View の空の一覧**:見出しの太さ、説明の余白、リンクの色、取り込みのダイアログの余白と影(`e4c100d7`、`cc93910b`)。
  43. **ブラウザーの画面の中に出るダイアログ**(`7a854184`、`1d087641`):確認・入力・権限・アプリの選択、ブックマークの編集、データの消去、リフレッシュ。`SubDialog` が `in-content/common.css` を足し、`:root[subdialog]` を付けるので、別ウィンドウの規則でなくページの規則が要る。地の色、文字、ボタン、入力欄の枠が Nova のままだった。`nova_classic.py` に `:root[subdialog]` の組を足した。
  44. **印刷のプレビュー**(`1a3d84ef`)と、スクリーンショットの確認、画像の文字、共有の画面:同じくページの組に入れた。部数などの数の欄の大きさは手書き。
  45. **設定から開く別の部品の小窓**(`0ff0ac3e`、`72e4724d`):パスワード、住所、カード、証明書、更新の履歴、アプリの選択、データの消去。設定の小窓の組を `preferences/dialogs/` の外まで広げた。
  46. **自分の色を持つページ**(`0ff0ac3e`):危険なサイトの警告(赤い地に白い文字)と about:compat は、`:root` で変数を書き換えるので、about: 全体の規則に負けていた。
  47. **印刷のページ設定、通知、証明書の窓、プロファイルの名前の欄、about:addons の検索欄の下の余白**(`91da3b2a`、`0ff0ac3e`、`72e4724d`、`54b6469a`)。about:addons の空の一覧の案内の上の余白は、入れ物が `inline` なので中のカードに付けた(`2928a84a`)。
  48. **最後の全要素の比較で見つけた差**:別ウィンドウの枠とメニューの文字は暗い配色だけ(`4b991f7d`)。印刷のプレビューの余白の欄の幅(部数の欄の規則が `input[type="number"]` 全部に当たっていた)、画面の中の取り込みの窓の幅、無効な絵の選択肢のホバーの文字色(`66edf9c2`、`230492a4`)。証明書のページの選んだタブの下線(ボタンの枠の色の規則が上書きしていた)、画面の中のデータの消去の地の色(明るい配色、設定のページの色)(`52b2cfdc`)。

- **直さないもの(理由)**
  25. **縦のタブの帯の幅** 46 → 44px:156 では帯が 44px の枠から 2px はみ出していた(コンパクト 46 → 42px も同じ)。見える幅とタブの位置は同じ。縦のタブのタブが `flex` → `grid` になった変化も見た目は同じ。
  26. **文字とアイコンの描き方**:about:addons の文字のにじみ、既定の地球のアイコンの線の太さは、Firefox の描画の変化。161 と 162 は同じ(Nova の有効・無効とも)。
  27. **Firefox の新しい部品と文言**:ファイルメニューとアプリメニューの項目、ロボットのアイコン、about:addons のテーマの一覧の分け方(Nova のテーマの選択の JS)、空の一覧の案内、同期タブの案内の絵と文、アプリメニューのログインの案内の文。サイドバーを開くとアイコンの列が隠れる(JS の動作。160 から)。
  28. **プロファイルの見本の色**:新しいプロファイルを作るときに、Firefox が `--toolbar-text-color` と(Nova では)`--background-color-information` の値を読んでプロファイルの記録に保存した色。CSS では変わらない。
  29. タブグループのパネルの `margin-left` −4 → 12px(位置は同じ)。
  30. **全要素の比較に残る差**(どれも見た目は同じか、Firefox の新しい作り):無効なスクロールボタンの薄さの付け方(`fill-opacity` → `opacity`)、アドレスバーと検索バーの作り(`display`、`position`、候補の一覧の左右 −1.5px)、検索エンジンの切り替えの閉じるボタンの余白、ダイアログの地の色(中のページが覆う)、サイドバーの上の角(見出しの側にある)、カードの保存の通知の左の余白(アイコンを除いた新しい配置)、選んだ文字の AI のパネル(コピーのボタンが増えて横並び)、AI の窓のアイコン、VPN のバッジの文字の大きさ、見えない部品(プライベートの印、AI の窓の説明)。暗いテーマの色付きアイコンの色は `6019e5a0`(157)で変えたもの。
  31. **オプションを切った構成だけの差**:ツールバーのアイコンの色(`toolbar_icons_old_color`)と、アドレスバーの検索ボタンの背景(`urlbar_background_old_colors`)は、Nova の分岐の外の変化で、そのオプションが 156 の色に戻す。切れば Firefox の今の色になる。

  42. **状態・疑似要素・別ウィンドウの比較に残る差**:見た目が同じか、Firefox の部品の作り替え。
      - 部品の中の要素の構造(`picker-item`、`moz-button` の `span`、about:addons とメニューの `hr` を枠線で描く)、閉じているパネルのフェードの途中の値、絵の置き場所(`chrome://` → `resource://`)、画面読み上げ用の `content` の代替文字。
      - 設定のページの検索欄の入れ物が縦並びになった(見えている子は 1 つなので位置は同じ)、設定の項目の順番と無効の条件が変わった(検索エンジンの欄の薄い文字、角の丸い行の入れ替わり)、VPN の案内の紫色(156 のあとで作り直された案内)、カード保存の通知の作り。
      - データの取り込みの窓の焦点の枠を、見出しでなく欄の全体に付ける。ピクチャーインピクチャーのアイコンの絵(線が太い)と、字幕の切り替えの中の絵。
      - 文字が空か見えない要素の色(ピクチャーインピクチャーの本文とアイコンだけのボタン、about:privatebrowsing の透明な検索欄の枠)。

- **台帳**:`browser.smartwindow.agent.suggestions.enabled`、`browser.smartwindow.firstrun.singlePageWithAutoModel` は AI の窓の中の動作で、UI の切り替えではないので足さない。

- **最後の確認**(最終 CSS、英語版・日本語版):静的チェック、全場面の撮影(各 179 枚)、場面・状態・別ウィンドウ・全要素の比較、オプション 31 個、メニューの位置、PDF と設定の小窓は前回と同じか意図した変化だけ。about:addons の空の一覧の案内の余白は `2928a84a` で効くことを確かめた。全ページの明・暗の比較で残った差(結論 48)は直し、直したページ(画面の中のダイアログ、印刷、設定、about:addons、証明書)を最新の CSS で撮り直して 156 と同じになった。残る差は結論 30・42 の種類と、開いたときの焦点の位置、読み込み中の表示、内容で変わる高さ。`syntaxcheck.js` の「規則が減った」1 件は生成モジュールを 156 の記録と比べたもので、161 から作り直した生成物の行数の違い。

## パッチ

| # | 内容 | ファイル | コミット |
| --- | --- | --- | --- |
| 1 | Nova のモジュールを 162.0 のツリーから作り直し、PDF ビューア・設定の小窓・閉じたパネル・部品の中まで届かせる(結論 1・4・7・21・22・37) | `nova_classic_appearance`、`_content` | `ac4fb41e`、`ae9536a0`、`c0c75022`、`5dc3ddac`、`841650b5`、`a4cd3efa`、`2c534dda`、`392944a4`、`69ffac94`、`e4c100d7` |
| 2 | 分割表示、カスタマイズの画面、検索バー、ダウンロード(結論 3・5) | `nova_classic_appearance_extra` | `ac4fb41e`、`df3225d1`、`f09a7734`、`646bbf3c`、`b8b517e8`、`8cbaf7e7` |
| 3 | システムカラー、枠、無効なボタン、サイドバーの見出しの色(結論 9・11〜13) | `nova_classic_appearance_extra`、`_content_extra` | `ae9536a0`、`588f1d42`、`283778a4`、`a4cd3efa`、`d3f05896`、`cff82e8e` |
| 4 | 縦のタブ(結論 10・24・35) | `classic_squared_tabs`、`_australized`、`nova_classic_appearance_extra` | `e2b4852a`、`25429cbe`、`392944a4`、`6a920be2` |
| 5 | サイドバーのパネル(結論 17・19) | `nova_classic_appearance_extra`、`toolbar_icons_old_color` | `2c534dda` |
| 6 | ブックマークバーとメニュー(結論 14・23) | `bookmarks_toolbar_old_height`、`nova_classic_appearance_extra` | `3bc23e44`、`f0081a86`、`392944a4` |
| 7 | アイコンのオプションが勝つようにする、オプションを切った構成(結論 18・20) | `nova_classic_appearance_extra` | `5cc0b594`、`841fed0f` |
| 8 | 個別のオプション(結論 2・15・16、通知のボタンの文字、検索ボタンの色) | `findbar_compact`、`custom_tab_color_settings`、`notification_old_size`、`urlbar_background_old_colors`、`tabs_below_main_content` | `ac4fb41e`、`f29f41ab` |
| 9 | PDF ビューアのダイアログ・ツール・状態、ページのメニューとダイアログ、プライベートウィンドウのページ(結論 32〜34・36) | `nova_classic_appearance_content_extra`、`_extra` | `73a7c02a`、`a3a968f7`、`34732b44`、`e3457e5b`、`b9ed7d28`、`f890b7b6`、`78437c69` |
| 10 | 別ウィンドウ、ピクチャーインピクチャー、画面共有の表示、データの取り込み、Firefox View(結論 37〜41) | `nova_classic_appearance_extra`、`_content_extra` | `32fe17b8`(`f3dd9585` で不要になり消した)、`e4c100d7`、`f3dd9585`、`14a497d9`、`c46a59c6`、`cc93910b` |
| 11 | 画面の中のダイアログ、印刷、設定から開く別の部品の小窓、自分の色を持つページ(結論 43〜47) | `nova_classic_appearance`、`_content`、`_extra`、`_content_extra` | `91da3b2a`、`0ff0ac3e`、`72e4724d`、`1a3d84ef`、`54b6469a`、`7a854184`、`1d087641`、`4b991f7d`、`2928a84a`、`66edf9c2`、`52b2cfdc`、`230492a4` |

### 外部の報告(7 章)

| 確認先 | 結果 |
| --- | --- |
| `Aris-t2/CustomCSSforFx` の Issues と Discussions | 161 の照合のあとに新しい Issue なし。Discussion `Aris-t2/CustomCSSforFx#722` の内容は対応済みか、この fork では再現しない |
| この fork の Issues と Discussions | 投稿なし |
| `r/FirefoxCSS` | 2026-12-13 に「CustomCSSforFx」の新しい順の検索を確認。最新は 26 日前の投稿(Firefox 160 の見た目の相談)で、161・162 についての報告はない |

## 手順とツールの抜け(直したもの)

- `pxkeep.py`(新):固定の値がトークンになった宣言。値の一部だけを決める、より詳細な規則(`margin` に対する `margin-inline`)も書き戻す。
- `syscolors.py`(新):Nova で変わるシステムカラー。要素名だけの規則と変数は標準エラーに出る。
- `nova_classic.py`:PDF ビューア、設定の小窓、部品のトークンを継ぐ要素(`container-select`、`menulist`)。
- `nova_uncovered.py`:Nova だけの変数も一覧にする。
- `nova_scenes.js`:展開した縦のタブ。`sidebar.expandOnHover=false` がないと折りたたんだまま取れる。
- `dialog_scan.js`、`pdf_scan.js`、`window_scan.js`、`state_scan.js`、`scan_compare.py`(新):設定の小窓、PDF、別ウィンドウ、表示密度と無効なボタン。156 の記録を `analysis/baseline/nova-off-156/` に足した。
- `extrabeat.py`(新):手で書いた Nova の規則のうち、オプションに勝っているもの。
- `sidebar_scan.js`(新):サイドバーのパネル 6 つ。見出しは 156 ではページの中、162 では窓の側なので、窓の部品だけを比べる `nova_scenes.js` では差が出なかった。
- `scene.py run --disable-all`(新):オプションをすべて切った構成とタイトルバーありの構成で `nova_scenes.js` を 156 と比べる(手順書 5.1)。156 の記録 6 本を足した。
- `document_scan.js`(新):閉じたパネルも含む全要素の比較(手順書 5.1)。これまでの比較は開いた場面だけで、開かないパネルの差は出なかった。オプションをすべて切った構成も比べる。156 の記録 6 本を足した。
- `nova_classic.py`:`tools/window-elements.txt`(`window_elements.js` で取る要素の一覧)で、別の名前で同じ要素に当たる規則も書く。`display` は `[hidden]` の要素を表示させない。要素名だけの規則は部品の Shadow DOM に届かせない。スタイルシートを `browser.xhtml` が読み込む順に並べる(同じ詳細度なら後の規則が勝つ。順序が違うと、オプションなしでタブの閉じるボタンの余白が変わる)。
- 確認用のプロファイルに前の実行の暗いテーマが残ると、色の差が偽の結果になる。比べる前に `scene.py reset` で作り直す(手順書 5.1)。
- `beaten_scan.py`(新)と `control_scan.js`、`control_compare.py`:ホバー・焦点・押した状態・無効、疑似要素、並べ方を、窓・別ウィンドウ・about: のページ・設定の小窓・PDF ビューア・プライベートウィンドウのページの全要素で比べる(手順書 5.1)。それまでの道具は通常の状態の色と大きさだけで、プライベートウィンドウのページ、Firefox View、ピクチャーインピクチャー、画面共有の表示、データの取り込みの窓を見ていなかった。
- `beaten_scan.js`(新):生成した規則が Firefox のより詳細な規則に勝っている所の一覧。
- `nova_classic.py`:`:host(...) &` の中の Nova の宣言は拾えない(手順書 5.4 の手書きの対象)。要素名だけの規則とブックマークのパネルの規則は、ブラウザーの窓だけに書く。
- `pdf_scan.js`:ツールの面を一つずつ(`pdf-all`)と焦点の状態(`pdf-focus`)。
- `vislib.py`・`runchain.py`:確認用の Firefox を、名前でなくプロセス ID で止める。
- `beaten_scan.py`:画面の中のダイアログ(`inside`)、印刷(`print`)、設定から開く別の部品の小窓、別ウィンドウ 15 種、about: のページ 30 種を足した。それまでは同じ文書を別ウィンドウとして開いたときだけを見ていて、`common.css` が足される場面を見ていなかった。
- `nova_classic.py`:`:root[subdialog]` の組、印刷などの組。
- 縦のタブの実行のあと、確認用プロファイルにサイドバーの状態が残り、次の比較に偽の差が出る。比べる前に `scene.py reset` で作り直す。
- `beaten_scan.py`:プロファイル管理のページ(about:newprofile、about:editprofile など)を開くと、確認用のプロファイルがプロファイルグループに入り、別のテーマが付いて次の比較に偽の差が出る。これらのページは開かない。

## 作業時間

- 調査と修正の前半 2026-12-12 00:38〜09:10(UTC)、後半 09:11〜2026-12-12 19:19(UTC)。利用上限での中断と再起動を含む。
- リリースの準備 2026-12-12 20:29〜2026-12-13 03:58(UTC)。全ページの状態の比較で見つかった差の修正を含む。

## 引き継ぎ

- `fix162` のコミットはすべて手元だけ(push していない)。`master` に載せる分は `prep/firefox-162` に cherry-pick してあり、最後のコミットがヘッダー。
- `master`、タグ、`work`、リリースの OK を依頼者の言葉でもらう。
- 作業フォルダーの `profiles/fx156-en.old-20261212` は、暗いテーマが残っていた 156 の確認用プロファイル(作り直す前のもの)。依頼者が消すと決めるまで残す。

## 公開後の修正(出し直し)

`firefox-162-2026-12-13` の公開後に見つかった 3 件(4 は `firefox-162-2026-12-15` の公開後)を直し、新しい日付のタグで出し直す。

1. **スクリーンショットの画面(ページの右クリック →「スクリーンショットを撮る」)が Nova の見た目**:範囲の大きさの表示と、キャンセル・コピー・ダウンロードのボタンの列が、角の丸み、紫の枠、紫のボタンだった。画面はページの中の影の木(匿名コンテンツ、`#screenshots-component`)で、`overlay.css` が `in-content/common.css` を読み込み、トークンは影の木の持ち主(`:host(.anonymous-content-host)`)に付く。`nova_classic_appearance_content.css` は about: のページの `:root` にしか書かないので届かなかった。`userContent.css` の規則は影の木の中まで届く(162 で試験の規則を入れて確認)。`nova_classic.py` に影の木の組(`shadow:#screenshots-component`)を足し、トークンを `#screenshots-component` に書き戻す。持ち主で値が決まるトークン(`--button-border`、`--focus-outline` など、書き戻したトークンを参照するもの)も同じ所に書き、テーマの属性の除外は付けない。窓向けの出力は変わらない。
   - 実機(Firefox 162.0 en・ja、明・暗、156.0.1 + `firefox-156-2026-12-08` と比較):範囲を選ぶ前の画面、範囲の大きさ、ボタンの列、ツールバーの「ページ全体/表示範囲」のパネル、プレビューの小窓が一致。残る差はアイコンの絵柄(コピー、再読み込み)だけで、SVG の中の Nova の切り替え(158 の「戻せない差」と同じ種類)。撮影はページと窓を Firefox の中で描いた画像(`drawSnapshot`)で比べた。ボタンにマウスを乗せた状態は、合成した操作での当たりの位置が版で揺れて同じ状態を撮れなかった。色はトークンで決まり、書き戻したトークンは 156 の値。
   - 同じ形の洗い出し:162 のソースで `insertAnonymousContent` を使うのはスクリーンショットとページ内検索の強調だけで、後者は style 属性だけで色を付ける。`:host(.anonymous-content-host)` にトークンを付けるのはデザインシステムのトークン、`in-content/common-shared.css`、AI の窓の共通 CSS(窓のページで、匿名コンテンツではない)だけ。
2. **`popup_compact_menus`(既定は無効)でブックマークの編集パネル(Ctrl+D)などの余白がなくなる**(`Aris-t2/CustomCSSforFx#790`):151 で `--arrowpanel-padding` が `--panel-padding` にまとめられ、パネルの中身もこの変数で余白を取るようになった。モジュールは `:root` と矢印のパネル、Windows のメニューで `--panel-padding` を 0 にするので、中身の余白も 0 になった(151 から 162 まで、153 ESR も同じ)。`:root` の 0 をやめ、中身の要素(ブックマークの編集、翻訳、通知、密度のパネル、ツアーのボタン、サイトの問題の報告の中身、音声認識の通知の見出し)に Firefox の値を戻す。密度のパネルは自分で 8px を持つので 8px。パネル自体の余白は 0 のまま。
   - 実機(計算済みスタイル):モジュールありの 162 en・ja が、モジュールありの 150.0.3 と一致(ブックマークの編集、通知の本文と幅、翻訳 4 か所、密度のパネル、ツアー)。既定の構成(モジュールなし)は修正の前後で同じ。保存ボタンは 156 と同じ色(`oklch(0.55 0.24 260)`、角 8px、太さ 600)で、実際に使われている構成でも同じ。
   - 同じ形の洗い出し:151 でまとめられた変数のうち、150 のモジュールが古い名前を設定していなかったのは `--panel-padding` だけ(`popup_compact_menus_squared` と `popup_menus_menu_background` は新旧両方を設定していた)。`--panel-padding` を設定するモジュールはほかにない。メニューの行の変数(`--panel-menuitem-*`)は、150 の古い名前の使い手がそのまま新しい名前に移り、増えた使い手は 151 以降の新しい部品だけ。
   - 153 ESR にも同じ修正が要る(153 のソースも同じまとめ方)。153 では、ツアーと音声認識の見出しは変数を使わず、おすすめの通知の下の文(`#cfr-notification-footer-text-and-addon-info`)が使う。
3. **チェックボックスとラジオボタンの形と色が 156 と違う**(Ctrl+D のパネルで見つかった):Nova の切り替えとは関係がなく、Firefox が描く部品(`widget/Theme.cpp`)の変更。157 でチェックボックスの角が 2px から 4px になり、チェックの印が塗りの多角形から線に、ラジオの点が小さく(内側の輪 2px → 3px)なった。158 で枠の灰色(`ButtonBorder`、無効の枠)が変わった。156.0.1 と 157〜161 を Nova の切り替えの両方で撮って確かめた(156 は Nova を入れても旧い形、161 は Nova を切っても新しい形)。新しいモジュール `checkbox_radio_classic.css`(窓)と `checkbox_radio_classic_content.css`(about: と chrome: のページ、新しいタブのページを除く)で、156 の角、チェックの印、中間の棒、ラジオの点、枠と塗りの色(通常・ポインタ・押下・無効)、フォーカスの輪を CSS で描く。色は 156 の実測値と 156 のソースの計算(アクセント色の暗くし方、印の色)。チェックの印はグラデーションの組み合わせで描く:履歴の消去の窓などは CSP で画像(`data:`)を読まないため。ハイコントラスト(ページの `forced-colors`、窓の `prefers-contrast: more`)では Firefox の描画のまま。
   - 実機(Firefox 162.0、明・暗、156.0.1 + `firefox-156-2026-12-08` と比較、`scene.py checkboxes`):HTML と XUL の 15 状態を設定画面と窓で 6 倍まで比べ、角・印・点・色が一致。残る差は 1 倍の印のにじみ方(1px 以内の位置のずれ。156 の描画自身も置き場所で同じくらい揺れる)と、小数の位置に置いたときのフォーカスの輪の上端のにじみ。ハイコントラストではモジュールの有無で画素が同じ。
   - 出てくる場所(156.0.1 と並べて確認):設定画面(一般、検索)、履歴の消去の窓、印刷(その他の設定のラジオとチェックボックス)、Ctrl+D、about:config の警告、ページ情報の許可(無効のラジオ)、ページ内検索。対象にしないもの:密度のパネルの選択肢(`.subviewradio`、Firefox が自分で描く)、新しいタブのページの設定(自分で描く)、拡張機能のページ、ウェブのページ(ページが `accent-color` や自前の描き方を持つので上書きしない)。
   - 153 ESR は 157 より前の描き方なので要らない(153.9.0esr を `scene.py checkboxes` で撮り、156 と同じ形)。
4. **全画面(F11)から戻すと検索バーと拡張機能のボタンが「»」と拡張機能のメニューに移ったまま戻らない**(`tabs_below_navigation_toolbar`):全画面で ≡ ボタンを `visibility: collapse` で隠していた。隠したボタンにも幅(`appbutton_hidden` との組み合わせで 4px)が残り、Firefox のツールバーのあふれの判定がそれを数えるので、アドレスバーが行を埋めていると項目が押し出され、ツールバーの終わりの余白がないと全画面を出ても戻らなかった。`display: none` に変える。Firefox だけ(CustomCSSforFx なし)では起きない。
   - 実機(Firefox 162.0、`my-local-setup` + 検索バー + 拡張機能のボタン 5 個、ツールバーの終わりの余白あり・なし、F11 を 3 往復):修正前は全画面で毎回あふれ、余白なしでは戻っても残る。修正後は 0 回。
   - 同じ書き方の洗い出し:`current/` の `visibility: collapse` 41 か所のうち、全画面でツールバーの項目を隠すのは `appbutton_in_titlebar`、`appbutton_in_titlebar_icon_only`(`_label_and_icon` が読み込む)、`menubar_in_fullscreen_mode_alt`、`addonbar_move_bookmarks_toolbar_to_bottom`。既定の構成と、`my-local-setup` でそれぞれを有効にした構成を同じ操作(余白あり・なし、3 往復)で確かめ、あふれ 0 回。`appbutton_in_titlebar` 系はボタンを配置から外しているので、隠したときの幅が 0。ほかの 36 か所はタブ、アドレスバーの中、メニュー、ポップアップの中の要素で、ツールバーのあふれの判定に入らない。
   - 153 ESR(153.9.0esr)にも同じ規則があり、同じ操作で再現した。`153esr` にも同じ修正を入れ、修正後 0 回。
- 最後の確認(3 件を直したコミットで):全撮影 en・ja は `firefox-162-2026-12-13` との差がページ内検索のチェックボックス(3 の修正)と、前からの揺れ(ja のアドオンの画面の文字のにじみ)だけ。156.0.1 との比較は修正前と同じ差の範囲。suite はタブ列の `last` の 1 値だけ(前回と同じ揺れ)。メニューの行のずれ en・ja 0 件。静的チェック(`syntaxcheck.js`、`selector_check.js`、`undefvarcheck.py`)0 件。Ctrl+D の画像は 156 と同じ形。

## 機械チェックの仕分け

`.work/out/firefox-162`(161 → 162.0 のツリー、最終の CSS)。生データは `analysis/raw/firefox-162/`(`fix/`、`fix2/` は途中の CSS の実行)。

| `#ai-window-toggle` | checks:kind | 影響なし | AI の窓のボタン。162 でも `CustomizableUI` と `browser-shared.css` にあり、参照の書き方が変わっただけ。規則は生成した Nova のモジュールと `extra` だけ |
| `.logo-and-wordmark` | checks:hidden | 影響なし | 新しいタブの検索欄を固定したときだけの規則が増えた。生成した Nova のモジュールは固定していないときの値を書く |
| `.icon` | checks:layout | 影響なし | ほかの部品の `.icon` の規則が増えただけ。`notification_old_size` と `dark_appearance` が書く部品の形は変わらない |
| `.logo-and-wordmark` | checks:layout | 影響なし | 新しいタブの検索欄を固定したときだけの規則が増えた。生成した Nova のモジュールは固定していないときの値を書く |
| `.meta` | checks:layout | 影響なし | 別のページの `.meta` の規則が増えただけ。about:logins のモジュールの対象は変わらない |
| `.search-inner-wrapper` | checks:layout | 影響なし | 新しいタブの検索欄の作り。規則は Nova のページ用の `extra` だけ |
| `.search-wrapper` | checks:layout | 影響なし | 新しいタブの検索欄の固定の表示。`dark_appearance` は色だけを書く |
| `.tab-group-editor-swatches` | checks:layout | パッチ | 色の見本が `moz-visual-picker` になった。生成した Nova のモジュールと `extra` で 156 の形に戻した |
| `.toggle-button` | checks:layout | 影響なし | 新しいタブの部品の規則が増えただけ。規則は生成した Nova のページ用のモジュールだけ |
| `.wordmark` | checks:layout | 影響なし | 新しいタブのロゴの規則が増えただけ。規則は生成した Nova のページ用のモジュールだけ |
| `--background-color-list-item-hover` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--border-color-selected` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--box-shadow-level-2` | vardiff:borrowed | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--button-background-color-menu` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-menu-disabled` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-active` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-destructive-active` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-destructive-hover` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-disabled` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-hover` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-hover-color` | vardiff:borrowed | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--button-hover-text-color` | vardiff:borrowed | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--button-secondary-bg-color` | vardiff:borrowed | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--button-secondary-hover-bg-color` | vardiff:borrowed | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--button-text-color-active` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-destructive-active` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-disabled` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-primary-selected` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--comment-focus-outline-color` | vardiff:borrowed | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--content-area-shadow` | vardiff:borrowed | 実機で確認 | モジュールが読む。`sidebar_appearance_dark`、`sidebar_appearance_dark_v2`、`sidebar_appearance_grey`、`sidebar_appearance_grey_v2` は `optcheck`(問題 0) |
| `--download-progress-fill-color` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--editor-toolbar-hover-fg-color` | vardiff:borrowed | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--focus-outline` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--focus-ring-outline` | vardiff:borrowed | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--fxview-element-background-active` | vardiff:borrowed | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--fxview-element-background-hover` | vardiff:borrowed | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--fxview-text-color-hover` | vardiff:borrowed | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--hover-outline-color` | vardiff:borrowed | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--menu-text-color` | vardiff:borrowed | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--menuitem-focus-outline-color` | vardiff:borrowed | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--message-bar-icon-background-color` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--popup-box-shadow` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--sidebar-divider-image` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--sig-link-color` | vardiff:borrowed | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--tab-border` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-dragover-outline-color` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--text-color-deemphasized` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--text-color-list-item-hover` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbarbutton-background-color` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbarbutton-background-color-disabled` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbarbutton-icon-fill-active` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbarbutton-icon-fill-disabled` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbarbutton-icon-fill-hover` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--uei-button-bgcolor` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--uei-button-color` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--uei-icon-size` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-box-text-color-focus` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbarview-result-button-selected-background-color` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbarview-result-button-selected-color` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--visual-picker-item-child-border-radius` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--box-shadow-level-1` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--card-border-color` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--focus-outline-offset` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--green-status-color` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--identity-icon` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--input-border-radius` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--panel-banner-item-update-supported-bgcolor` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--promo-dark-icon-border` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--promo-light-icon-border` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--red-status-color` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--sharing-warning-background-color` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--smartwindow-toggle-shadow-color` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--trustpanel-background` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--trustpanel-inner-border` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--trustpanel-inner-warning-border` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbarview-row-padding-inline` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--alt-text-tooltip-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--alt-text-tooltip-border` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--alt-text-tooltip-shadow` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--alt-text-warning-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--attachment-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--attachment-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--attachment-hover-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--background-color-box` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--background-color-box-info` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--background-color-canvas` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`addons_manager_alternative_appearance` は撮影(全構成)、`addons_manager_alternative_appearance_aero` はページの撮影(161 と比較) |
| `--background-color-critical` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--background-color-information` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--background-color-success` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--background-color-warning` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--badge-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--badge-text-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--badge-text-color-filled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--border-color-error` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--border-color-interactive` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--border-color-interactive-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--border-color-interactive-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--border-color-interactive-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--box-border-radius-end` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--box-border-radius-start` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--box-icon-start-fill` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--button-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-destructive` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-destructive-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-destructive-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-ghost` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-ghost-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-ghost-hover` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`tab_audio_icon` は `optcheck`(問題 0) |
| `--button-background-color-ghost-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-hover` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`addons_manager_alternative_appearance` は撮影(全構成) |
| `--button-background-color-menu-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-menu-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-muted` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`urlbar_background_old_colors` は撮影(全構成) |
| `--button-background-color-muted-active` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`urlbar_background_old_colors` は撮影(全構成) |
| `--button-background-color-muted-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-muted-hover` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`urlbar_background_old_colors` は撮影(全構成) |
| `--button-background-color-muted-selected` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`urlbar_background_old_colors` は撮影(全構成) |
| `--button-background-color-primary` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-primary-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-primary-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-primary-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`addonlists_show_buttons_instead_of_menu_popup` は `optcheck`(問題 0) |
| `--button-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-destructive` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-destructive-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-ghost` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`tab_audio_icon` は `optcheck`(問題 0) |
| `--button-border-color-ghost-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-ghost-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-ghost-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-ghost-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-muted` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-muted-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-muted-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-muted-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-muted-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-primary` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-primary-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-primary-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-primary-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-border-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-comment-active-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--button-comment-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--button-comment-hover-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--button-icon-fill` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`tab_audio_icon_colorized` は `optcheck`(問題 0) |
| `--button-padding` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`addons_manager_alternative_appearance` は撮影(全構成) |
| `--button-secondary-active-border-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--button-secondary-hover-border-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--button-signature-active-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--button-signature-hover-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--button-split-separator-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`addonlists_show_buttons_instead_of_menu_popup` は `optcheck`(問題 0) |
| `--button-text-color-destructive-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-destructive-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-ghost` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-ghost-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-ghost-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-ghost-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-ghost-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-hover` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`addons_manager_alternative_appearance` は撮影(全構成) |
| `--button-text-color-menu` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-menu-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-menu-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-menu-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-menu-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-muted` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`urlbar_background_old_colors` は撮影(全構成) |
| `--button-text-color-muted-active` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`urlbar_background_old_colors` は撮影(全構成) |
| `--button-text-color-muted-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-muted-hover` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`urlbar_background_old_colors` は撮影(全構成) |
| `--button-text-color-muted-selected` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`urlbar_background_old_colors` は撮影(全構成) |
| `--button-text-color-primary` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-primary-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-primary-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-primary-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--card-header-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--card-header-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--chrome-content-separator-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`default_tabs_photon` は `optcheck`(問題 0) |
| `--color-accent-primary-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-accent-primary-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-accent-primary-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--comment-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--comment-count-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--comment-date-fg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--comment-indicator-active-fg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--comment-indicator-focus-fg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--content-search-handoff-ui-fakefocus-border-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--content-search-handoff-ui-fakefocus-box-shadow-inner` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--content-search-handoff-ui-fakefocus-box-shadow-outer` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--dialog-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--dialog-shadow` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--doorhanger-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--doorhanger-hover-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--dropdown-btn-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--dropdown-btn-border` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--editor-toolbar-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--editor-toolbar-border-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--editor-toolbar-fg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--editor-toolbar-hover-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--editor-toolbar-shadow` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--field-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--field-border-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--field-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--focus-outline-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`urlbar_background_old_colors` は撮影(全構成)、`urlbar_background_old_colors_lwtheme` は `optcheck`(問題 0) |
| `--header-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--icon-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`preferences_alternative_appearance` は撮影(全構成)、`dark_appearance` はページの撮影(161 と比較) |
| `--icon-color-critical` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--icon-color-information` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--icon-color-success` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--icon-color-warning` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--image-current-page-number-fg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--image-dragging-placeholder-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--image-hover-border-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--image-page-number-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--indicator-warning-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--input-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--input-background-color-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--input-border` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--input-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--input-color-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--input-color-background-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--input-color-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--input-text-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--link-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`ac_popup_megabar_title_and_url_two_lines` は `optcheck`(問題 0) |
| `--link-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--link-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--main-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--menu-box-shadow` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--menuitem-active-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--menuitem-hover-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--menuitem-icon-fill` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--menuitem-text-active-fg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--menuitem-text-hover-fg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--message-bar-background-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`addons_manager_alternative_appearance` は撮影(全構成) |
| `--message-bar-background-color-critical` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--message-bar-background-color-success` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--message-bar-background-color-warning` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--message-bar-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--message-bar-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--message-bar-icon-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--message-bar-icon-container-border` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--message-bar-icon-container-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--message-bar-icon-container-padding-block-start` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--multiple-dragging-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--new-badge-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--new-badge-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--newtab-element-hover-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance` はページの撮影(161 と比較) |
| `--no-alt-text-badge-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--no-alt-text-badge-fg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--page-nav-button-background-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`preferences_alternative_appearance` は撮影(全構成)、`preferences_alternative_appearance_v2` はページの撮影(161 と比較) |
| `--page-nav-button-background-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--page-nav-button-background-color-hover` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`addons_manager_alternative_appearance`、`preferences_alternative_appearance` は撮影(全構成)、`preferences_alternative_appearance_v2` はページの撮影(161 と比較) |
| `--page-nav-button-background-color-selected` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`addons_manager_alternative_appearance`、`preferences_alternative_appearance` は撮影(全構成)、`preferences_alternative_appearance_v2` はページの撮影(161 と比較) |
| `--page-nav-button-indicator-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--page-nav-button-text-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`preferences_alternative_appearance` は撮影(全構成)、`preferences_alternative_appearance_v2` はページの撮影(161 と比較) |
| `--page-nav-button-text-color-hover` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`addons_manager_alternative_appearance`、`preferences_alternative_appearance` は撮影(全構成)、`preferences_alternative_appearance_v2` はページの撮影(161 と比較) |
| `--page-nav-button-text-color-selected` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`addons_manager_alternative_appearance`、`preferences_alternative_appearance` は撮影(全構成)、`preferences_alternative_appearance_v2` はページの撮影(161 と比較) |
| `--page-nav-hr-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--panel-background-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`popup_menus_menu_background` は `optcheck`(問題 0) |
| `--panel-banner-item-active-bgcolor` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--panel-banner-item-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--panel-banner-item-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--panel-banner-item-hover-bgcolor` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--panel-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--panel-icon-fill` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--panel-list-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--panel-list-box-shadow` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--panel-separator-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--panel-text-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`popup_menus_menu_background` は `optcheck`(問題 0) |
| `--preview-image-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--progressBar-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--progressBar-blend-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--progressBar-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--promo-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--promo-border` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--promo-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--promo-border-color-vibrant` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--select-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--select-border-color-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--select-border-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--selected-outline-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--sidebar-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--sidebar-border-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`sidebar_appearance_dark`、`sidebar_appearance_dark_v2`、`sidebar_appearance_grey`、`sidebar_appearance_grey_v2` は `optcheck`(問題 0) |
| `--sidebar-box-shadow` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--sidebar-narrow-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--sig-banner-error-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--sig-banner-error-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--sig-banner-verified-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--sig-banner-verified-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--sig-banner-warn-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--sig-banner-warn-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--sig-card-nested-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--sig-detail-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--sig-icon-default` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--sig-link-hover-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--sig-row-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--sig-summary-hover-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--smartbar-outline-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--status-undo-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--status-warning-bg` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--tab-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-background-color-selected` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`classic_squared_tabs` は撮影(全構成)、`classic_squared_tabs_australized`、`default_tabs_photon`、`default_tabs_photon_alt` は `optcheck`(問題 0) |
| `--tab-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-border-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-border-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-border-color-selected-trailing` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-blue` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-blue-invert` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-cyan` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-cyan-invert` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-green` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-green-invert` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-orange` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-orange-invert` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-pink` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-pink-invert` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-purple` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-purple-invert` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-red` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-red-invert` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-yellow` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-group-yellow-invert` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-icon-fill-loading` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`classic_squared_tabs` は撮影(全構成)、`classic_squared_tabs_australized` は `optcheck`(問題 0) |
| `--tab-text-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--table-row-background-color-alternate` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tabs-navbar-separator-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`default_tabs_photon_alt` は `optcheck`(問題 0) |
| `--text-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toggle-background-color-pressed` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toggle-background-color-pressed-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toggle-background-color-pressed-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toggle-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toggle-border-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toggle-border-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toggle-dot-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toggle-dot-background-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toggle-dot-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toggle-dot-background-color-on-pressed` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toggled-btn-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--toggled-btn-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--toggled-btn-text-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--toggled-hover-active-btn-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--toggled-hover-btn-outline` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--toolbar-field-background-color-focus` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`urlbar_background_old_colors` は撮影(全構成)、`urlbar_background_old_colors_lwtheme` は `optcheck`(問題 0) |
| `--toolbar-field-border-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`urlbar_background_old_colors` は撮影(全構成)、`urlbar_background_old_colors_lwtheme` は `optcheck`(問題 0) |
| `--toolbar-field-border-color-focus` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`urlbar_background_old_colors` は撮影(全構成)、`urlbar_background_old_colors_lwtheme` は `optcheck`(問題 0) |
| `--toolbar-field-text-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`urlbar_background_old_colors` は撮影(全構成)、`urlbar_background_old_colors_lwtheme` は `optcheck`(問題 0) |
| `--toolbar-field-text-color-focus` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`urlbar_background_old_colors` は撮影(全構成)、`urlbar_background_old_colors_lwtheme` は `optcheck`(問題 0) |
| `--toolbar-icon-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--toolbar-icon-hover-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--toolbarbutton-background-color-active` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`toolbar_mode_icons_and_text` は `optcheck`(問題 0) |
| `--toolbarbutton-background-color-hover` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`toolbar_mode_icons_and_text` は `optcheck`(問題 0) |
| `--toolbarbutton-icon-fill` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`toolbar_icons_old_color` は撮影(全構成)、`icons_white_icons`、`top_toolbar_colors_tabs_not_on_top`、`top_toolbar_colors_tabs_on_top` は `optcheck`(問題 0) |
| `--toolbarbutton-icon-fill-attention` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbarbutton-outline-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbarbutton-outline-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbarbutton-outline-color-disabled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbarbutton-outline-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbarbutton-outline-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbarseparator-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbox-background-gradient` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbox-background-image` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbox-text-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbox-text-color-current` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbox-text-color-inactive` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--treeitem-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--treeitem-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--treeitem-hover-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--treeitem-selected-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--treeitem-selected-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--uei-button-active-bgcolor` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--uei-button-active-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--uei-button-hover-bgcolor` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--uei-button-hover-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-background-border` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-background-border-focused` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`megabar_disable_openviewonfocus` は `optcheck`(問題 0) |
| `--urlbar-background-border-open` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`megabar_disable_openviewonfocus` は `optcheck`(問題 0) |
| `--urlbar-background-border-top-radius-open` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`megabar_disable_openviewonfocus` は `optcheck`(問題 0) |
| `--urlbar-background-outline-focused` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-box-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-box-background-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-box-background-color-focus` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-box-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-box-text-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-box-text-color-active` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-box-text-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-input-container-border` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-input-container-outline-open` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-input-container-outline-open-focused` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbarview-action-button-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbarview-action-button-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbarview-background-color-hover` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbarview-background-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbarview-favicon-margin-end` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbarview-icon-margin-end` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbarview-result-button-hover-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbarview-result-button-hover-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbarview-text-color-action` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbarview-text-color-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--visual-picker-item-border-radius` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--badge-background-color-filled` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--badge-padding-inline` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--body-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--box-shadow-color-darker-layer-1` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--box-shadow-color-darker-layer-2` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--box-shadow-color-lighter-layer-1` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--box-shadow-color-lighter-layer-2` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-padding-block-small` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-padding-inline-small` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-text-color-destructive` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-accent-attention` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-accent-primary` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-blue-0` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-blue-10` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-blue-20` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-blue-30` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-blue-40` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-blue-50` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-blue-60` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-blue-70` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-blue-80` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-cyan-0` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-cyan-10` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-cyan-20` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-cyan-30` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-cyan-40` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-cyan-50` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-cyan-80` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-cyan-90` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-gray-0` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`toolbar_icons_old_color` は撮影(全構成) |
| `--color-gray-20` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-gray-30` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-gray-50` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-gray-60` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-green-0` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-green-10` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-green-20` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-green-30` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-green-40` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-green-60` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-green-90` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-orange-0` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-orange-10` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-orange-20` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-orange-30` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-orange-40` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-orange-50` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-orange-60` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-orange-70` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-orange-90` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-pink-0` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-pink-10` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-pink-20` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-pink-30` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-pink-40` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-pink-50` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-pink-70` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-pink-80` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-pink-90` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-purple-0` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-purple-10` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-purple-20` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-purple-30` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-purple-40` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-purple-50` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-purple-60` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-purple-70` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-purple-90` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-red-0` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-red-10` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-red-20` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-red-30` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-red-40` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-red-50` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-red-60` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-red-70` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-red-80` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-violet-0` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-violet-10` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-violet-20` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-violet-30` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-violet-40` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-violet-50` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-violet-60` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-violet-70` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-violet-80` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-yellow-0` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-yellow-10` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-yellow-20` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-yellow-30` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-yellow-40` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-yellow-50` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-yellow-70` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-yellow-80` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--color-yellow-90` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--content-search-handoff-ui-background-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance` はページの撮影(161 と比較) |
| `--content-search-handoff-ui-caret-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance` はページの撮影(161 と比較) |
| `--content-search-handoff-ui-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance` はページの撮影(161 と比較) |
| `--content-search-handoff-ui-fill` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance` はページの撮影(161 と比較) |
| `--content-search-handoff-ui-unfocused-border-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--info-bar-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--info-bar-border-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--input-search-border-radius` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--newtab-background-card` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance` はページの撮影(161 と比較) |
| `--newtab-background-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance`、`dark_appearance_alternative_background` はページの撮影(161 と比較) |
| `--newtab-background-color-secondary` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance`、`dark_appearance_alternative_background` はページの撮影(161 と比較) |
| `--newtab-element-active-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance` はページの撮影(161 と比較) |
| `--newtab-element-secondary-active-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance` はページの撮影(161 と比較) |
| `--newtab-element-secondary-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance` はページの撮影(161 と比較) |
| `--newtab-element-secondary-hover-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance` はページの撮影(161 と比較) |
| `--newtab-primary-element-text-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance` はページの撮影(161 と比較) |
| `--newtab-text-primary-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance`、`dark_appearance_alternative_background` はページの撮影(161 と比較) |
| `--newtab-text-secondary-text` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance` はページの撮影(161 と比較) |
| `--newtab-wordmark-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`dark_appearance`、`dark_appearance_alternative_background` はページの撮影(161 と比較) |
| `--page-nav-focus-outline-offset` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--page-nav-focus-padding` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--promo-background-color-vibrant` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--promo-message-text-color-vibrant` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--sidebar-launcher-border` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--sidebar-toolbar-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--tab-box-shadow-selected` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-note-text-background` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tab-padding-block-start` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--tabpanel-background-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--text-color-error` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--toolbar-background-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`classic_squared_tabs` は撮影(全構成)、`sidebar_appearance_lwtheme_bright`、`sidebar_appearance_lwtheme_dark`、`sidebar_header_lwtheme`、`classic_squared_tabs_australized` ほか 7 は `optcheck`(問題 0) |
| `--toolbar-bg-color` | vardiff:overridden | 影響なし | 生成した Nova のページ用のモジュールだけが使う・書く。162.0 のツリーから作り直し、撮影のページ、設定の小窓、PDF を 156 と比べた(最後の確認) |
| `--toolbar-text-color` | vardiff:overridden | 実機で確認 | 値はモジュールが自分で書く。`classic_squared_tabs` は撮影(全構成)、`classic_squared_tabs_australized`、`default_tabs_with_colors`、`tabs_below_main_content`、`tabs_below_navigation_toolbar` は `optcheck`(問題 0) |
| `--toolbarbutton-icon-fill-attention-text` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--trustpanel-highlight-bg` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--uei-button-attention-dot-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-basic-component-size` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-border-radius` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-height` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbar-icon-padding` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbarview-separator-color` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--urlbarview-text-color-secondary` | vardiff:overridden | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `#category-experimental` | jshidden | 影響なし | 161 と同じ出方。設定の項目を Firefox が隠す条件で、`category_nightlyexperiments_hidden` は同じ項目を隠すだけ |
| `#info-title` | jshidden | 影響なし | プライベートブラウジングのページの文言の切り替え(Nova 有効のとき)。156 の JS も同じで、162 での変化ではない |
| `#info-body` | jshidden | 影響なし | プライベートブラウジングのページの文言の切り替え(Nova 有効のとき)。156 の JS も同じで、162 での変化ではない |
| `browser.theme.native-theme` | ledger:unresolved | 誤検出 | 161 と同じ出方(既定値を読む場所がない) |
| `.searchmode-switcher-close` | pref:browser.urlbar.unifiedSearchButton.always:off-to-on:layout | 影響なし | 既定で無効の設定を有効にしたときだけの差。検索エンジンの切り替えの閉じるボタンは結論 30 |
| `#sidebar-header` | pref:sidebar.updatedBookmarks.enabled:jshidden | 影響なし | 161 と同じ出方。既定で無効の設定を有効にしたときだけ Firefox が隠す |
| `--button-background-color-ghost-active` | vardiff:borrowed | 影響なし | 生成した Nova のモジュールだけが使う・書く。162.0 のツリーから作り直し、156 の基準と窓の全要素を比べた(最後の確認) |
| `--button-background-color-ghost-hover` | vardiff:borrowed | 実機で確認 | モジュールが読む。`tab_audio_icon` は `optcheck`(問題 0) |
| `--button-focus-outline-color` | vardiff:borrowed | 実機で確認 | PDF ビューアの焦点の枠に使う(結論 32)。`pdf_scan.js` の焦点の状態で 156 と同じ |
| `--link-fg-color` | vardiff:borrowed | 実機で確認 | PDF ビューアのリンク(結論 32)。`pdf_scan.js` で 156 と同じ |
| `--link-hover-fg-color` | vardiff:borrowed | 実機で確認 | PDF ビューアのリンクのホバー(結論 32)。`pdf_scan.js` で 156 と同じ |
| `--dialog-background-color` | vardiff:overridden | 実機で確認 | ページのダイアログの地の色に 156 の値を書く(結論 34)。明・暗とも 156 と同じ |
| `--focus-outline` | vardiff:overridden | 実機で確認 | 履歴の窓の検索欄だけ 156 の枠にする(結論 40) |
| `--logins-dialog-background-color` | vardiff:overridden | 実機で確認 | about:logins のダイアログの地の色(結論 34)。明・暗とも 156 と同じ |
| `--logins-dialog-border` | vardiff:overridden | 実機で確認 | about:logins のダイアログの枠(結論 34)。156 と同じ |
| `--organizer-deemphasized-color` | vardiff:overridden | 実機で確認 | 履歴の窓の薄い文字の色(結論 40)。明・暗とも 156 と同じ |
| `--focus-outline-offset` | vardiff:overridden | 実機で確認 | PDF ビューアの焦点の枠の位置(結論 32)。156 と同じ |
| `#private-browsing-myths` | jshidden | 実機で確認 | Nova でも、隠すのは既定で無効な設定のときだけ(`aboutPrivateBrowsing.js`)。表示されるので 156 の配置にする(結論 36)。画像と計算済みスタイルで確認 |
