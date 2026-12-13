<!-- 手順書の章。毎回読む核は ../agent-procedure.ja.md -->

## 付録 静的チェックの限界

- `cssdiff.py` と `propdiff.py` は同じファイル、条件、セレクター、プロパティの範囲で宣言順と `!important` を比較する。詳細度、ファイル間の順序、`@layer` の優先順位、`@scope` を含むカスケード全体は Firefox で確かめる。
- `pref_resolve.py` が解決するのは `-moz-pref()`。`@supports`、`@container`、`-moz-platform` などの条件は残る。`prefscope.py` に他の条件への依存が出た場合は、その条件を含めて確認する。
- `firefox.js` で解釈できない分岐や、プラットフォームによって結果が変わる設定は未解決になる。取得対象外の `StaticPrefList.yaml` などで決まる値も実装や実機で確認する。
- JavaScript の属性・非表示チェックは特定の書き方を拾う。CSS 上のクラスの消失は、マークアップからの消失と区別して確認する。
- `syntaxcheck.js` のルール数に `@import` は含まれない。`refcheck.py` は参照先のファイルがあるかを見るだけなので、有効な `@import` を消したりコメントにしたりしても、どちらのツールにも出ない。`@import` の変更は Firefox で確かめる。
- `vardiff.py` は変数をたどった値の文字列を比較する。画面上で色が同じか、寸法が適切かは Firefox で確認する。

## 付録 ツール一覧

| ツール | 用途 |
| --- | --- |
| `fetch-trees.sh` | Firefox のソースをバージョンごとに取得する |
| `newtab_files.py` | 新しいタブページの CSS と `activity-stream.bundle.js` を、インストール済みの Firefox(`browser/omni.ja`)からツリーへ写す |
| `check-step.sh` | 静的チェックをまとめて実行する（`check-release.sh`、`check-pref.sh`、`check.sh` を呼ぶ。共通部分は `checklib.sh`） |
| `release-zip.sh` | 対応タグからリリース用の zip を作る（ヘッダーと元のプロジェクトの URL を確かめる） |
| `fork_header.py` | リリースのヘッダーを書き、配布物の元のプロジェクトの URL を書き換える（`--check` で確かめるだけ） |
| `prefdiff.py` / `prefdiff_parse.py` | `firefox.js` の既定値の変化（正式版と Nightly） |
| `prefledger.py` / `prefscope.py` | 台帳の設定の状態と候補、設定が切り替える CSS と当たっているモジュール |
| `pref_resolve.py` / `mediaq.py` | CSS の `-moz-pref()` を設定値で解決したツリーを作る |
| `cssdiff.py` / `propdiff.py` / `hiddencheck.py` / `jshiddencheck.py` | Firefox の CSS の差分、レイアウト・非表示の変化、JavaScript が隠す要素 |
| `uidiff.py` / `kindcheck.py` / `vardefcheck.py` / `varusecheck.py` / `attrcheck.py` / `vardiff.py` | 識別子・変数・属性のチェック |
| `refcheck.py` | 画像や CSS への参照切れ |
| `visual/chromeurls.py` | Firefox の画像や CSS(`chrome://`、`resource://`)への参照切れを、Firefox で開いて確かめる |
| `cssdiff_index.py` | `cssdiff.txt` の索引。ファイルごとの行範囲と増減、CustomCSSforFx と共通の名前 |
| `visual/nova_scenes.js`、`visual/nova_scenes_compare.py` | パネルやタブの状態を作った場面ごとに、Nova 有効と無効で表示される要素の位置と値を比べる |
| `nova_uncovered.py` | `nova_classic.py --report` の「Nova 無効に値がない」宣言のうち、生成ファイルと `extra` のどの規則も値を戻さないもの |
| `remtokens.py` | px の値が rem のトークンに置き換わった宣言と、ブラウザーのウィンドウ(文字 12px)での新しい値 |
| `pxkeep.py` | 固定の値がデザイントークンに置き換わって寸法や色が変わった宣言を、156 の値に戻す規則を `extra` の決まった範囲に書く |
| `visual/window_scan.js`、`visual/state_scan.js`、`visual/scan_compare.py` | 別ウィンドウの色、表示密度ごとの大きさ、無効なボタンの見た目を 2 つの版で取って比べる |
| `visual/document_scan.js` | 閉じたパネルや隠れた部品も含む、ウィンドウの全要素の計算済みスタイル(明るいテーマと暗いテーマ)。`scan_compare.py` で 2 つの版を比べる |
| `visual/beaten_scan.py`、`visual/beaten_scan.js` | 窓、別ウィンドウ、画面の中のダイアログ、印刷、about: のページ、設定の小窓、PDF ビューア、プライベートウィンドウのページを順に開き、`nova_classic_*` の規則が Firefox のより詳細な規則に勝っている所を一覧にする。`--script` で `control_scan.js` を流す |
| `visual/control_scan.js`、`visual/control_compare.py` | 同じ範囲の全要素の色・線・余白・並べ方と、操作部品のホバー・焦点・押した状態・無効、`::before` / `::after` を記録し、2 つの版の違いを値ごとにまとめる |
| `visual/window_elements.js` | ウィンドウの要素の名前の木(`tools/window-elements.txt`)。`nova_classic.py` が読む |
| `syscolors.py` | Nova で色が変わるシステムカラーを使う Firefox の宣言を、156 の色で書き直す規則を `extra` の決まった範囲に書く |
| `tokendiff.py` | デザイントークンの値の変化(Nova の分岐の外と中に分けて) |
| `visual/urlrows.py` | アドレスバーの候補の各行の部品(アイコン、種類のバッジ、タイトル、URL など)の位置と計算済みスタイルを記録し、`--diff` で二つの記録を比べる(Nova だけにある見えない部品は除く。差があれば終了コード 1) |
| `close_icon_size.py` | `close_icon_*` の全モジュールに、閉じるボタンのアイコンを 16px にする規則を入れる(`--check` で抜けを調べる) |
| `nova_rows.py` | アドレスバーの候補の行の規則に、Nova の行の構造に当たるセレクターを足す(`nova_classic.py` の `nova_rows()` を使う。2 回目以降は何も足さない) |
| `samepattern.py` | 修正で変えた行の名前を、ほかに使っているモジュールの一覧(既定で有効なものに印)。同じ書き方・同じ原因の洗い出しに使う。宣言だけを変えた行はそのルールのセレクターも、消したファイルは旧版の名前も拾う。`--all` で省略せずに全モジュールを出す |
| `onlyin.py` / `triage.py` | 設定ごとの比較にだけ出る項目の抽出、メモの仕分けの検証 |
| `syntaxcheck.js` | 変えたファイルのルール数を Chromium で比べる（`@import` は数えない。追加したファイルは一覧に出すだけ） |
| `visual/shoot.py` / `visual/compare.py` / `visual/scene.py` / `visual/styleprobe.py` | 実機の撮影と比較、操作の撮影、計算済みスタイルの比較 |
| `visual/menu_sweep.py` | アプリメニューの全画面で、`appbutton_popup_icons` のアイコンで文字の位置がずれる項目の一覧(状態によってだけ出る項目も表示させる) |
| `visual/scene.py suite` / `suite-diff`、`visual/scenes/` | 版ごとに回す決まった測定(`scenes/suite.json`)を、オプションの組み合わせごとに 1 回の起動で行い、2 つの結果の違う値だけを出す |
| `visual/scene.py optcheck`、`visual/scenes/optcheck.js`、`visual/themes/` | 既定で無効のオプションを 1 本ずつ有効にし、4 つのテーマと新旧のサイドバーで、読めない文字、パネルと明るさの違う入力欄、大きさの違うツールバーのボタンを、前の版と比べずに出す |
| `visual/runchain.py` | 長い実行の手順を、セッションから切り離した別のプロセスで順に流す。手順ごとの全出力、終わった手順、1 分ごとの生存の印を残し、始め直すと終わっていない手順から続ける |
| `visual/selector_check.js` | Firefox が読めないセレクターと未知のメディア特性、Shadow DOM の外から中を指すセレクターの一覧(`scene.py run --js` で実行) |
| `undefvarcheck.py` | フォールバックのない `var()` で、Firefox も CCSS も定義しない名前の一覧 |
| `deadcheck.py` | Firefox のソースのどこにもないセレクター・変数の棚卸し(`--markup` で Firefox の CSS にだけ残る名前、`CustomizableUI.sys.mjs` の移行の処理にだけ残る名前、誰も読まない変数も。`--kind` でクラスとしては使われていない名前の `.クラス`) |
| `colorized_pair_check.py` | アイコンのモジュールにあって、対の `_colorized` のモジュールに色のない id の一覧 |
| `dark_media_default_theme.py` | ダークの配色のメディアクエリの中で `:root[lwtheme]` を条件にした規則を、既定のテーマのダーク表示にも当たる形に書き換える(`--check` で残りを数える) |
| `sidebar_switcher_icons.py` | `sidebar_header_icons.css` の、新しいサイドバーのパネルの一覧の規則を、Firefox のツリーのパネルの並び(`toolsNameMap`)から生成する(`--check` で古いかを確かめる) |
| `prune_dead.py` | 一覧の名前の規則を消す(`--decl` で変数の宣言の行も) |
| `oldvars.py` | 前の版の Firefox にだけあった変数名(改名の古い名前)の一覧 |
| `migrate_menuitem_icon.py` / `menuicon_content.py` / `rename_vars.py` / `compat_vars.py` / `pinned_tabs_container.py` / `searchbar_new.py` / `trust_panel.py` / `media_feature_rewrite.py` / `lwtheme_selector_rewrite.py` | 一括書き換え（`migrate_menuitem_icon.py` の出力は相対 URL が効かないため、続けて `menuicon_content.py` で置き換える） |
