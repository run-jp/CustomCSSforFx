<!-- 手順書の章。毎回読む核は ../agent-procedure.ja.md -->

### 5.4 CSS を修正する

修正は **正式版で崩れた箇所**、**新 UI 向けの追加**、**不要になった旧 UI の整理**に分け、種類ごとに CSS のコミットを作ります。

- 新 UI 固有の要素を対象にする。新旧で同じ部品を扱うなら `:is(旧, 新)` を使える。同じ要素の値だけを切り替える場合は `@media -moz-pref()` を検討する。使用先のスタイルシートで実動作を確かめる。
- Shadow DOM の内部の要素にも、ユーザースタイルシートのルールは当たる。ただし、セレクターの全体が Shadow DOM の中で完結している場合に限る。外側の要素から内側を指す子孫セレクター（`#id .内部のクラス`）は当たらない。`::part()` と `:host()` は、`!important` を付けても無視される。内部の部品が外側の要素から継承する値（`color`、`list-style-image`、カスタムプロパティなど）は、外側に指定すれば届く。CustomCSSforFx の汎用的なルール（`button` など）が Shadow DOM の中の要素にも当たることがあるので、新しい部品の見た目が崩れたときはこれも疑う。どの方法でも届かないものは、リリースの前に報告する（3 章）。
- N+1 に要素や変数がない規則は消す。`python3 -I tools/deadcheck.py current .work/trees/N+1 --all --markup` を実行し、出た名前をすべて扱う(N のツリーでも実行して比べると、N+1 で増えた名前が分かる)。`--markup` は、Firefox の CSS にだけ残る id やクラス(どの要素にも当たらない)と、CCSS が入れても Firefox も CCSS も読まない変数も出す。実行時に組み立てる名前(`wrapper-<id>`、`category-<name>` など)はツリーで確かめて一覧から外し、`python3 -I tools/prune_dead.py <一覧> current` で消す。`deadcheck.py` は、Firefox の JS の識別子にだけ現れる名前(別ウィンドウの id など)と、属性値のセレクターの値を「ある」と数える。これらは実機の DOM で要素があるかを確かめる。続けて `--kind` で、名前はツリーにあってもクラスとしては使われていない(id、`part`、属性値などにだけある)`.クラス` のセレクターを出し、実機の DOM でそのクラスを持つ要素がないものは消すか今の名前に書き換える(id としては生きている名前は、`prune_dead.py` の一覧に `class <名前>` と書く)。`REVIEW` と出た変数の宣言は、行ごと消せるものを `--decl` で消し、残りを手で消す。
- 改名された変数の古い名前が、新しい名前と並んで残っていないかを `python3 -I tools/oldvars.py .work/trees/N+1 <140 から N までのツリー>` で調べる(CCSS が宣言して読むので、ほかのチェックに出ない)。0 件にする。
- 変数名の変更は新しい名前に書き換え、古い名前は残さない。多数の改名は `python3 -I tools/rename_vars.py <対応表> current` で一括して書き換える(対応表の例は `tools/maps/fx152-vars.txt`)。値のない属性は `[attr]` で指定する。
- Firefox が読めないセレクター(未知の疑似クラスなど)を一つでも含む規則は、規則ごと捨てられる。未知のメディア特性は真にも偽にもならず、`not` を付けても当たらない。こうして効いていない規則は、書き換えて再び効くようにする。対象の要素がもうないものと、効かせると崩れるものは消す。疑似クラスの `:-moz-lwtheme` / `:-moz-lwtheme-brighttext` は `python3 -I tools/lwtheme_selector_rewrite.py current`、メディア特性は `python3 -I tools/media_feature_rewrite.py current` で書き換える。`[lwtheme]`、`[lwtheme-brighttext]`、`[lwt-toolbar-field]` などテーマの属性は `:root` にだけ付く。前者のツールが `not on root` と出した行は、属性を `:root` に移す。
- テーマの属性(`[lwtheme]`、`[lwtheme-brighttext]`、`[lwtheme-image]`、`[lwt-*]`)を使う規則を足したら、`python3 -I tools/private_window_guard.py` を実行する。Nova 有効のプライベートウィンドウに Firefox が付ける専用のテーマ(`theme-effective-id="firefox-privatewindow@mozilla.org"`)では、これらの属性がないものとして当たるようになる。`--check` で 0 件にする。
- Nova 有効のときに Nova 無効の見た目へ戻すモジュールは、N+1 のツリーから作り直す。`python3 -I tools/nova_classic.py .work/trees/N+1 chrome current/css/generalui/nova_classic_appearance.css` と、`content` を指定して `nova_classic_appearance_content.css` を作る。生成したファイルは手で直さない。生成で戻せない差は `nova_classic_appearance_extra.css` に書く。`--report <ファイル>` の「Nova 無効に値がない」一覧は、Nova だけの新しい部品か、`extra` で扱うものかを仕分ける。同じレポートの「`::part()` を通すので書かない」一覧(利用者のスタイルは `::part()` を無視する)は、項目ごとに、Shadow DOM の中で完結するセレクターや内側に継承される変数で `extra` に書くか、届かないものとして報告するかを決める。
- アドレスバーの候補の行は、Nova の有無で構造が違う(Nova 無効は `.urlbarView-no-wrap`、Nova 有効は `.urlbarView-row-body` の中)。生成ファイルは Nova 無効の規則を Nova の構造にも書き、`extra` が Nova の箱を Nova 無効と同じに並べる。モジュールでは Nova 無効の構造だけを書き、`python3 -I tools/nova_rows.py <ファイル>` で Nova の構造のセレクターを足す。Nova 専用の規則は書かない。候補の行を変えたら、`python3 -I tools/visual/urlrows.py` で該当する構成を Nova 有効と無効、修正前のタグ(Nova 無効)で記録し、`--diff` で Nova 無効と有効、修正前と修正後を比べる。差は 0 件にする。
- 再び効くようにした規則は、同じ指定を `@media` で書き直したものが同じファイルにないか、詳細度や順序で別の規則を上書きしないかを確かめる。同じ指定が `@media` 側で効いていて、書き換えた規則がそれと食い違うときは、書き換えた規則を消す。
- 一括変更は既存のスクリプトを使う。追加したスクリプトは `tools/` に残し、CSS と別のコミットにする。
