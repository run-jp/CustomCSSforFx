# Firefox 153.0.4 → 153.9.0esr

ブランチ `153esr`(タグ `firefox-153-2026-12-07` から。push していない)。旧サイドバー(`sidebar.revamp` = false、ESR の既定)を基準にし、新サイドバーも確かめた。Nova は 153 のリリースと同じ扱い(153 に Nova のモジュールはなく、既定で無効)。

A = Firefox 153.0.4 + `firefox-153-2026-12-07`、B = Firefox 153.9.0esr + 同じタグ、C = Firefox 153.9.0esr + `153esr`。静的チェックと比較の出力は `analysis/raw/firefox-153esr/`。撮影は作業フォルダーの `run-153esr9`(A・B。`a-en`、`a-ja`、`aold-*`、`b-en`、`b-ja`、`bnew-en`、`suite/`、`sweep-*`)と `run-153esr9p2`(`bnew-ja`、`sweep-a-ja`、`c-en`、`c-ja`、`cnew-en`、`cnew-ja`、`suite/`、`sweep-c-*`、`probe-c.json`)。

## 結論

- 対応完了。CSS のコミット 24 本(下の「パッチ」)。リリースの準備まで。タグ、push、リリースは未実施。
- 153.0.4 → 153.9.0esr の Firefox 側の違い:組み込みの Dark テーマと既定のテーマのダークモードは `[lwtheme]` を付けない。信頼パネル(`#trust-icon-container`)が有効。Windows のタスクバーのタブ(ルートの id が `taskbartab-<id>`)が有効。新しい検索バー(`+` の表示なし)。旧サイドバーの切り替えメニューに AI チャット、ページの助手、パスワードがある。
- 154〜161 の修正のうち、153 にもある崩れに当たるものを移植した。Nova、`hide-launcher` のパネル一覧、160 のサイドバーの見出しの結合、ミニウィンドウ、154 以降の変数名の変更に当たるものは 153 にないので移さない。

## 設定と影響

| 設定・変化 | 扱い |
| --- | --- |
| `sidebar.revamp`(ESR は false) | 旧サイドバーを基準に撮影。新サイドバーは `--pref sidebar.revamp=true` で撮影 |
| 組み込みの Dark・ダークモードで `[lwtheme]` なし | 色付きのモジュール 9 本の暗い背景の規則を `tools/dark_media_default_theme.py` で書き換え |
| 信頼パネル | `identitybox_colors` の重ねを信頼パネル無効のときだけに |
| タスクバーのタブ | 既定で有効なモジュールを `tools/taskbartab_root.py` で書き換え、`appbutton_in_titlebar` でサイトのアイコンの前を空ける |

## 実機確認

- C の撮影(en・ja、旧・新サイドバー)を B と比べた差は、ダーク(色付きのアイコン)、`urlbar` と `my-local-setup` の安全なページ(信頼パネルのアイコンが見える)、`my-local-setup` のサイドバー(閉じるボタンが 16px で Firefox の既定と同じ)だけで、すべて意図した変化。
- 新サイドバー ja の A → B(`report-abnew-ja`)の差の範囲は en と同じ。
- suite:B → C の差は `selector-check`(shadow-cross 4 → 0)と `downloads-huge`(進行の輪を Firefox の大きさに。新サイドバーではボタンの高さ 64 → 52)。
- menu_sweep(C の en・ja、A の ja):`out of line: 0`。styleprobe(B → C):なくなった識別子は消した規則のもの、増えたのは足した規則のもので、値の変化 0。
- アカウントのパネル(ログイン済みのプロフィール):「オンにする」の見た目は修正前と同じ。アイコンの規則を持つボタン 53 個のうち、Fluent が文字だけを入れてアイコンの要素がないのはこのボタンだけ(en・ja)。
- selector_check(旧・新サイドバー)0 件、shadow-cross 0 件。chromeurls 0 件。undefvarcheck 0 件。deadcheck の `--kind` 0 件(タグは 3 件)、`--markup` はタグと同じ(実行時に組み立てる名前と拡張機能の id)。
- `buttons_on_navbar_huge_48px_size`(新サイドバー):ナビゲーションツールバー 64 → 48px、サイドバーのボタン 68×64 → 52×48、アカウントのアバター 32px。ほかの `buttons_on_navbar_*` 10 本は直す必要なし。
- `sidebar_appearance_grey(_v2)` と組み込みの Dark、`_dark(_v2)` と Light:パネルの検索欄とカードがモジュールの色に合う。`lwtheme_bright` / `_dark`:逆の明るさのテーマで文字が背景と同じ色にならない。
- optcheck(既定で無効のオプションを 1 本ずつ、既定・Dark・明るい lwtheme・暗い lwtheme、旧・新サイドバー):`153esr` で変えたモジュールの仲間 127 本(新旧のサイドバー)と、担当分 1/4 の 41 本(旧サイドバー)。見つかったのは下の #11 と #12 だけ。そのほかの出力は、チェックの誤り 2 種(高さ 0 のメニューバーが切り取る文字、Firefox がツールバーの先頭の項目に付ける外側の余白)で、`optcheck.js` を直した。直した後、関わる 11 本を新旧のサイドバーで調べ直して 0 件(161 も 0 件)。
- 最終のコミット(`153esr` 2b497ce、161 は `master` 51061bb)での撮り直し:153 ESR は修正前の撮影と比べて差なし。161 は `firefox-161-2026-12-10` と比べて、#2、#3、#11 に当たる撮影ケースと 48px のボタン(suite のダウンロードボタン 64 → 52px)だけが変わった。menu_sweep(161 の en・ja)`out of line: 0`、selector_check 0 件。ほかに出た 2 か所(Alpenglow の ja の `about:addons` で文字のふちが色付きか灰色か、161 の縦のタブで検索エンジンのアイコンが虫めがねか Google か)は、古いコミットと新しいコミットを交互に 3 回ずつ撮ると全部同じ画像になり、違う画像は古いコミット側にも新しいコミット側にも出ていたので、撮影ごとの Firefox の描画の揺れ。
- タスクバーのタブの窓:Firefox のボタンが左上、サイトのアイコンが 8 → 95px(161 の master と同じ位置)。

## パッチ

| # | 内容 | ファイル | コミット |
| --- | --- | --- | --- |
| 1 | バッジ付きのボタンを 48px に。アバター 32px、拡張機能のアイコンの幅、ダウンロードの進行の輪 | `buttons_on_navbar_huge_48px_size` | `b78c2bf` `1b940fe` `e168e28` `52dcb7c` |
| 2 | パネルの `color-scheme` をモジュールの色に | `sidebar_appearance_grey(_v2)`、`_dark(_v2)` | `b853519` |
| 3 | 木の文字色をテーマの明るさで分ける | `sidebar_appearance_lwtheme_bright` / `_dark` | `0dfaf36` |
| 4 | 153 にある画像を指す。アカウントのパネルの「オンにする」(同期)にはアイコンの要素がない(Fluent が文字だけを入れる)ので、その規則は消す | `appbutton_popup_icons`、`addonlists_show_buttons_instead_of_menu_popup`、`top_toolbar_colors_*` | `02d93e3` `55c90dc` |
| 5 | 組み込みの Dark・ダークモードの色 | 色付きのモジュール 9 本 | `d3b4ba6` `7ae813f` |
| 6 | 何にも当たらない規則、利用者のスタイルが届かない規則 | 多数 | `1cb7083` `58e7287` `5d12c7b` `0fe9747` `163d980` `8dc0bf7` `78f0943` |
| 7 | 旧サイドバーのメニューの新しい項目のアイコン | `sidebar_header_icons(_colorized)` | `4b598c8` |
| 8 | 閉じるボタンのアイコン 16px | `close_icon_*` | `918df5b` |
| 9 | 信頼パネルのアイコンを隠さない | `identitybox_colors` | `d88867a` |
| 10 | タスクバーのタブの窓 | 既定で有効な 6 本 | `f0c891d` `fe5abdd` |
| 11 | サイドバーの色を持つテーマでも、パネルの文書の `color-scheme` をモジュールの色に | `sidebar_appearance_grey(_v2)`、`_dark(_v2)` | `4eb4b92` |
| 12 | ツールバーの文字色は、背景色と同じく暗いテーマでは変えない(黒い文字の色の組と Dark で読めなかった) | `general_toolbar_colors` | `204ba14` |
| 13 | 全画面で ≡ ボタンを `display: none` で隠す(`visibility: collapse` では幅が残り、全画面から戻っても検索バーと拡張機能のボタンがあふれたままになった。162 の `firefox-162-2026-12-15` 以降の修正と同じ) | `tabs_below_navigation_toolbar` | `8fed71ba` |

master にも同じ崩れがある 1〜3、11、12 は `fix161-sidebar` に直した(161 で確認済み)。`taskbartab_root.py` が master の `appbutton_in_titlebar` で書き換えずに出す縦のタブの 3 セレクターは、書き換えるとタスクバーのタブの窓でアイコンの前の空きが二重になる(161 で 95 → 190px)ので、そのままが正しい。

## 未確認・判断待ち

なし。
