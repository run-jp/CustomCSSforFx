# AI向け手順書 — Firefox のバージョン更新への対応

## 1. アウトライン

- **目的**　CustomCSSforFx を新しい Firefox に対応させる。
- **作業単位**　メジャーバージョンを一つずつ進める。対応済みを N、今回の対応先を N+1 とする。
- **作業の流れ**　影響を調べ、必要に応じて CSS を修正し、実機で確認して結果を記録する。
- **保守対象**　`current/` の全モジュール。リリース `firefox-<N>-<日付>` は Firefox N だけを対象とする。ほかの版に当てたときの崩れは対象外で、前の版でだけ使われていた要素・変数・属性に向けた規則は残さない（その版の Firefox に設定で切り替えられる形で残っている旧 UI の規則は残す）。
- **確認の前提**　Firefox の既定設定で使えることを基準とする。旧 UI に戻す設定変更は、影響の切り分けに使う。

## 2. 確認方法

| 手段 | 判断に使う範囲 |
| --- | --- |
| 静的チェックとソースの確認 | 影響を受けそうなファイル、識別子、設定を絞り込む。各候補を調べて対応を決める |
| Windows 11 実機の Firefox | 実際に適用されたスタイルと画面を確認し、影響と修正の効果を判定する |
| 実行結果と比較範囲の確認 | 終了コード、完了マーカー、撮影予定と比較件数を照合し、結果を採用できるか判断する |

静的ツールを直すのは、実際の Firefox のソースで影響調査を誤る場合と、失敗の見落としなどで結果の信頼性が損なわれる場合です。作った例でだけ分かる近似の限界は [付録](#付録-静的チェックの限界) に記録します。外部に静的ツールのレビューを頼むときも、この基準を伝えます。

<a name="完了条件"></a>

## 3. 完了条件

バージョンごとに、次の条件がそろった時点で対応完了とします。CSS の修正が不要だった場合も同じです。

- 静的チェックを完走し、実行結果に出た全項目の扱いを決めて、メモの仕分けを検証した。CSS を変更した場合は、修正後のチェックと構文確認も完了した。
- Windows 11 実機の Firefox で、**同梱の既定構成、代表構成、影響を受ける構成・画面・操作**を確認した。既定構成と代表構成は毎回確認し、影響がある箇所は必要に応じて追加する。起動直後のブラウザウィンドウは画面と計算済みスタイルで確認し、そこで観測できない画面や操作は撮影または手動操作で補う。
- 検出した差分について、修正した、Firefox 側の意図された変化などで修正不要、のいずれかを説明できる。実機での確認範囲、差分の判断、未観測の範囲を記録した。対応可否に関わる未確認項目や判断待ちは解消した。
- [外部の報告](#7-外部の報告と照合する) と照合し、見つかった対象の不具合を修正・再確認した。照合の結果を記録した。
- その版の作業(遡り実行や外部の報告との照合を含む)で見つけた CustomCSSforFx の崩れは、記録だけで終わらせず、その版のリリースまでに直した。前の版で見つけて記録だけになっている崩れも同じ扱いにする。Firefox 側の制約(Shadow DOM の中など)で直せないものは、リリースの前に報告して判断を仰ぎ、判断の結果を作業メモに書いた。崩れに限らず、その版の作業で見つけた問題や不具合（何にも当たらない規則、確かめていない疑い、別の版で見るとした項目を含む）は、すべてその版で対応・修正し、次以上の版には持ち越さない。
- その版で直した崩れのそれぞれについて、同じ書き方や同じ原因(同じセレクターの型、同じ変数、同じ条件の抜け)のモジュールを `current/` の全モジュールから洗い出し、すべて実機で確かめた。未確認の疑いが一つでも残っていれば、リリースの OK を求めない。

**Windows 11 実機で必要な確認ができない場合は、`work` ブランチ で解析・修正と記録まで進めます。** 未確認の構成・操作と再開時の確認方法をメモに残し、`master` ブランチ への反映と対応タグの作成を保留します。寸法や余白の仮置きは明記します。画面で判断しなければ値を決められないものは、判断待ちとして報告します。次のバージョンの完了判定には、前のバージョンの対応完了が必要です。

### 3.1 バックログの報告と公開操作

- バックログを尋ねられたら、その場で手元の最新の状態をすべて出す。未確認の疑い、調べている途中のもの、「後で確かめる」としたものも必ず含める。
- 新しい疑いやバックログの項目を見つけたら、作業の途中でもすぐに報告する。報告をまとめて後に回さない。
- push、タグ、リリースの直前にバックログを見直す。OK をもらった後に新しい項目が見つかっていたら、実行せずに止めて報告し、判断を仰ぐ。

## 4. 準備

1. `work` ブランチ に切り替え、対象バージョンの直前の対応タグと台帳 `analysis/pref-ledger.tsv` を確認する。タグの例は `firefox-149-2026-12-04`。起点は `Aris-t2/CustomCSSforFx` の `14e12f0`。
2. `git diff master work -- current` で CSS の差を確認する。着手時に差がある場合は来歴を確認し、`master` ブランチ にだけ入っている CSS 修正を `work` ブランチ に cherry-pick する。中断からの再開時は、作業中の修正と区別する。過去のパッチを当て直す場合は、後から追加されたルールにも古い書き方が残っていないか調べる。
3. リポジトリのルートで `tools/fetch-trees.sh .work N N+1` を実行する。N と N+1 は実際のバージョン番号に置き換える。Firefox のソースは `.work/trees/<バージョン>/` に展開される。正式版タグを取得し、Nightly の既定設定は `firefox.js` のビルド条件から調べる。

静的チェックには Git、Bash、Python 3 が必要です。構文確認には Node.js、Playwright と Chromium も使います。Node.js の依存はリポジトリ直下に置かず、`.work/` またはグローバル環境に入れて `NODE_PATH` を設定します。Windows でシェルツールを使う場合は Git Bash から実行し、`python3` が Python 3 を起動し、UTF-8・LF で出力することを確かめます。出力をパイプで変換する構成では `pipefail` を有効にします。

## 5. 作業手順

### 5.1 静的チェックを実行する

```bash
tools/check-step.sh .work/trees/N .work/trees/N+1 current .work/out/firefox-N+1 analysis/pref-ledger.tsv
```

終了コードが 0 で、`wrote …` が表示され、出力先に `check-step.done` があることを確認します。実行開始時には `check-step.started` が作られ、前回の完了マーカーと、その回の出力先にある前回結果が取り除かれます。修正前後の結果を保存するには、別の出力先で実行します。

| 調べること | 見る出力やツール |
| --- | --- |
| 正式版と Nightly の既定値の変化、JavaScript が隠す要素 | `prefdiff.py`、`jshiddencheck.py` |
| 識別子・属性・CSS 変数の定義や使用箇所、非表示・レイアウトの変化 | `release-checks.txt` |
| Firefox から参照する変数の値の変化 | `release-vardiff.txt`。特に `borrowed` の解決済みの値 |
| Firefox の CSS ルール、宣言の順序、読み込み順序の変化 | `cssdiff.txt` |
| 台帳の状態と設定ごとの影響 | `prefledger.txt`、`pref/<設定名>/`。有効同士、無効同士、無効 → 有効の差を確認 |
| CustomCSSforFx の画像や CSS への参照切れ | `refcheck.txt`。コメントで無効になっている選択肢も対象 |

### 5.2 UI 設定の台帳を更新する

台帳で追うのは、Firefox の UI の切り替えに使われ、正式版の既定値が変わり得る設定（pref）です。新規候補は `prefledger.txt` の `candidates` から拾い、`python3 -I tools/prefscope.py .work/trees/N+1 current <設定名>` の結果で関係する UI とモジュールを確認します。台帳の書式は設定名、タブ、メモです。メモには切り替わる UI と登録時のバージョンを書きます。追記したら静的チェックを再実行します。

利用者が選ぶ UI（縦タブなど）は、その UI に対応するモジュールの検証条件として扱います。通信やテレメトリなど、対象 UI に関係しない設定は台帳への登録対象外です。

| 状態 | 確認すること |
| --- | --- |
| `absent` / `off` | 設定がないか、既定で無効。次のバージョンでも追跡する |
| `nightly-on` | Nightly の既定で有効。新 UI 向けのルールを準備する |
| `release-flip` | 今回の正式版で既定が有効になった。準備したルールで足りるか確認する |
| `release-on` | 以前から正式版で有効。正式版の比較で追う |
| `old-gone` | UI ファイルから設定の参照が消えた。`check-step.sh` はこの設定の比較を作らないので、`tools/check-pref.sh .work/trees/N .work/trees/N+1 current .work/out/firefox-N+1/manual-old-gone <設定名>` を個別に実行し（`check-step.sh` が作り直す `pref/` には出さない。生データと一緒に `analysis/raw/` に写し、作業メモから参照する）、無効側の出力（`off-checks.txt`、`off-vardiff.txt`）と実装を読んで、旧 UI 専用ルールを削除できるか判断する |
| `unresolved` | 既定値を決められない。実装、`firefox.js`、`prefscope.txt`、実機の設定を確かめる |

### 5.3 ソースの差分を読む

CSS は `cssdiff.txt`、マークアップはソースの差分を読みます。識別子が残っていても、親子関係、タグ名、擬似要素、JavaScript が生成する部品が変わることがあります。

- ブラウザの CSS は `browser/themes/shared/` のツールバー、タブ、アドレスバー、サイドバー、メニュー、パネルを確認する。
- 共通の CSS は `toolkit/themes/shared/` のメニュー、ポップアップ、共通ルール、デザインシステムの変数を確認する。
- マークアップは `navigator-toolbox.inc.xhtml` と `browser.xhtml` 周辺を確認する。新 UI が有効になるバージョンでは、`prefscope.txt` が挙げるファイルと該当する JavaScript の分岐も読む。

### 5.4 CSS を修正する

修正は **正式版で崩れた箇所**、**新 UI 向けの追加**、**不要になった旧 UI の整理**に分け、種類ごとに CSS のコミットを作ります。

- 新 UI 固有の要素を対象にする。新旧で同じ部品を扱うなら `:is(旧, 新)` を使える。同じ要素の値だけを切り替える場合は `@media -moz-pref()` を検討する。使用先のスタイルシートで実動作を確かめる。
- Shadow DOM の内部の要素にも、ユーザースタイルシートのルールは当たる。ただし、セレクターの全体が Shadow DOM の中で完結している場合に限る。外側の要素から内側を指す子孫セレクター（`#id .内部のクラス`）は当たらない。`::part()` と `:host()` は、`!important` を付けても無視される。内部の部品が外側の要素から継承する値（`color`、`list-style-image`、カスタムプロパティなど）は、外側に指定すれば届く。CustomCSSforFx の汎用的なルール（`button` など）が Shadow DOM の中の要素にも当たることがあるので、新しい部品の見た目が崩れたときはこれも疑う。どの方法でも届かないものは、リリースの前に報告する（3 章）。
- N+1 に要素や変数がない規則は消す。`python3 -I tools/deadcheck.py current .work/trees/N+1 --all --markup` を実行し、出た名前をすべて扱う(N のツリーでも実行して比べると、N+1 で増えた名前が分かる)。`--markup` は、Firefox の CSS にだけ残る id やクラス(どの要素にも当たらない)と、CCSS が入れても Firefox も CCSS も読まない変数も出す。実行時に組み立てる名前(`wrapper-<id>`、`category-<name>` など)はツリーで確かめて一覧から外し、`python3 -I tools/prune_dead.py <一覧> current` で消す。`REVIEW` と出た変数の宣言は、行ごと消せるものを `--decl` で消し、残りを手で消す。
- 改名された変数の古い名前が、新しい名前と並んで残っていないかを `python3 -I tools/oldvars.py .work/trees/N+1 <140 から N までのツリー>` で調べる(CCSS が宣言して読むので、ほかのチェックに出ない)。0 件にする。
- 変数名の変更は新しい名前に書き換え、古い名前は残さない。多数の改名は `python3 -I tools/rename_vars.py <対応表> current` で一括して書き換える(対応表の例は `tools/maps/fx152-vars.txt`)。値のない属性は `[attr]` で指定する。
- Firefox が読めないセレクター(未知の疑似クラスなど)を一つでも含む規則は、規則ごと捨てられる。未知のメディア特性は真にも偽にもならず、`not` を付けても当たらない。こうして効いていない規則は、書き換えて再び効くようにする。対象の要素がもうないものと、効かせると崩れるものは消す。疑似クラスの `:-moz-lwtheme` / `:-moz-lwtheme-brighttext` は `python3 -I tools/lwtheme_selector_rewrite.py current`、メディア特性は `python3 -I tools/media_feature_rewrite.py current` で書き換える。`[lwtheme]`、`[lwtheme-brighttext]`、`[lwt-toolbar-field]` などテーマの属性は `:root` にだけ付く。前者のツールが `not on root` と出した行は、属性を `:root` に移す。
- 再び効くようにした規則は、同じ指定を `@media` で書き直したものが同じファイルにないか、詳細度や順序で別の規則を上書きしないかを確かめる。同じ指定が `@media` 側で効いていて、書き換えた規則がそれと食い違うときは、書き換えた規則を消す。
- 一括変更は既存のスクリプトを使う。追加したスクリプトは `tools/` に残し、CSS と別のコミットにする。

### 5.5 検証する

修正後の CSS で静的チェックを再実行し、解消した項目と残る項目を確認します。CSS のコミットを作ったら、前回のタグと修正後のコミットを指定して `node tools/syntaxcheck.js . <前回のタグ> <修正後のコミット>` を実行します。Chromium で読み込んだルール数の減少は、意図した削除か構文上の問題かを確認します。比べるのは変更したファイルと、改名・複製したファイル（元の名前の版と比べる）だけで、削除したファイルは `REMOVED` として、新しく追加したファイルは `NEW` として一覧に出るだけです（比べる前の版がなく、Chromium は Firefox 専用のルールを読み飛ばすため）。追加したファイルは、Firefox で読み込まれることと、各ルールが対象の画面や計算済みスタイルに効いていることを実機で確かめます。`@import` は数えません（Chromium の `CSSStyleSheet.replaceSync()` が読み飛ばすため）。続けて、N+1 の Firefox で修正後のコミットを読み込み、`tools/visual/selector_check.js` を `scene.py run --js` で実行します(使い方はファイルの先頭)。Firefox が読めないセレクターと未知のメディア特性が一覧に出ます。0 件になるまで直します(5.4)。さらに `python3 -I tools/undefvarcheck.py <N+1 の Firefox のツリー> current` を実行し、フォールバックのない `var()` で、Firefox も CCSS も定義しない名前を 0 件にします。この参照は計算時に無効になり、色が継承値に変わるだけで、規則が消えたようには見えません。`userChrome.css` や `userContent.css` などの `@import` を追加・削除したり、コメントで有効・無効を切り替えたりしたときは、対象のモジュールの読み込みの有無と、画面や計算済みスタイルへの反映が意図どおりかを実機で確かめます。

実機の画面と計算済みスタイルは、同じ条件で次の組み合わせを作って比較します。

| 記録 | Firefox | CustomCSSforFx |
| --- | --- | --- |
| A | N | 前回の対応タグ |
| B | N+1 | A と同じ対応タグ |
| C | N+1 | 今回の修正を含むコミット |

- **A → B** で、Firefox の更新に伴う差分を確認し、直すべき崩れを特定する。
- **B → C** で、CSS の修正が対象の崩れを解消し、比較範囲に意図しない変化がないことを確かめる。CSS 修正がなければ B が最終構成になる。
- 同梱の `default` と、代表構成を少なくとも一つ（例は `dark`）選ぶ。変更の影響を受ける構成・部品・操作も含める。一つの代表構成で該当機能も確認できる場合は兼ねてよい。毎回必ず行うのは、画面の比較（5.5.1）を `default` と代表構成で、計算済みスタイルの比較（5.5.3）を `default` で、それぞれ A → B（修正があれば B → C も）。代表構成やほかのケースでの計算済みスタイルの比較は、静的チェックや画面の比較でそのケースのオプションに関わる変化が見つかったときに追加する。
- 各比較で OS、画面の解像度と拡大率、配色、テーマ、入力データをそろえる。Nimbus による段階的な有効化が関係する場合は、実際の設定値を記録する。設定を固定した切り分けは、既定設定での確認に追加する。Nimbus のロールアウトが正式版の既定の状態を変える設定(`sidebar.revamp` など)は、ロールアウトの状態(まっさらなプロフィールで起動して確かめる)で撮影と計算済みスタイルの比較を行い、その設定を使うオプションは設定を戻した状態でも確かめる。

#### 5.5.1 画面の比較

Windows 11 実機に Python 3.13 と Pillow（`python -m pip install pillow`）を用意します。環境変数 `CCSS_WORK` にリポジトリ外の作業フォルダーを指定します。比較する Firefox を `fx<バージョン>/firefox.exe` の構成でそこに配置し（英語版は `fx<バージョン>-en/`。下記）、自動更新の停止とブックマークツールバー用のテストデータ（ダミーの 90 件）は、`tools/visual/policies.json` を各バージョンの `distribution/policies.json` に写してそろえます。ツールは起動前に、この 2 つが同じかを確かめ、違えば止まります。撮影と計測の前には、90 件すべてがツールバーに並んだことも確かめ、そろわなければ失敗にします（ブックマークは 1 回目の起動では 89 件しか入らないため、どちらのツールも 1 回目の起動で取り込んでから、2 回目の起動で撮影・計測します）。実機確認ツールは起動中の Firefox を終了するため、作業中の Firefox は事前に閉じます。撮影中はマウスやキーボードを操作しません。

確認は英語版（en-US）を主にします。利用者の多くは英語版で、表示名で要素を選ぶルール（`[label="Bookmarks Toolbar"]` など）や文字の長さによる収まりは、日本語版では確かめられません。英語版は `fx<バージョン>-en/` に置き、ツールには `--fx <バージョン>-en` と渡します（`scene.py` の撮影用プロファイル `profiles/fx<バージョン>-en/` は、初回に `scene.py reset --fx <バージョン>-en` で用意します）。日本語版（`fx<バージョン>/`、ツールには `--fx <バージョン>`）でも、どの版も 15 ケースを撮り、前の版の日本語版と比べます（日本語の表示名や文字の長さで変わる崩れを見るため）。

以下は Git Bash の例です。先に `CCSS_WORK`、前回タグの `base_rev`、修正コミットの `fix_rev`（CSS 修正がなければ空のまま。A → B の比較だけを行う）を設定し、Firefox のバージョンとケースを対象に合わせます。

```bash
run="$CCSS_WORK/run-$(date -u +%Y%m%dT%H%M%SZ)"
cases=default,dark,tabs-below
( set -e
python3 -I tools/visual/shoot.py --fx 149-en --rev "$base_rev" --cases "$cases" --out "$run/capture-a"
python3 -I tools/visual/shoot.py --fx 150-en --rev "$base_rev" --cases "$cases" --out "$run/capture-b"
python3 -I tools/visual/compare.py --a "$run/capture-a" --b "$run/capture-b" --out "$run/report-ab"
if [ -n "$fix_rev" ]; then
python3 -I tools/visual/shoot.py --fx 150-en --rev "$fix_rev" --cases "$cases" --out "$run/capture-c"
python3 -I tools/visual/compare.py --a "$run/capture-b" --b "$run/capture-c" --out "$run/report-bc"
fi
)
```

実行ごとに新しいフォルダー（`run`）に出力し、`set -e` でどれかのコマンドが失敗したらそこで止めます。前回の撮影や比較結果を上書きせず、古い結果を比べることもありません。

各ケースの撮影は新しいプロファイルで行われます。撮影予定は `planned.json`、各ケースの撮影結果は `case.json` に入ります。比較レポートで、必要なケース・画面の撮影と比較ができたことを確認します。撮影の失敗や片側だけの画面があると `compare.py` は終了コード 1 で終わるので、必要な画面を撮り直し、終了コード 0 を確かめます。撮り直しでは、`shoot.py` の出力先を新しいフォルダーにするか、`shoot.py` が作成した出力先を置き換えてよいときだけ `--replace` を付けます。`compare.py` には `--replace` がないので、レポートは新しいフォルダーに作り直します。撮り直しに失敗したときは古い画像が残るので、`&&` でつなぎ、撮影が成功したときだけ比較します。

```bash
python3 -I tools/visual/shoot.py --fx 150-en --rev "$base_rev" --cases "$cases" --out "$run/capture-b" --replace &&
python3 -I tools/visual/compare.py --a "$run/capture-a" --b "$run/capture-b" --out "$run/report-ab-2"
```

画素の差は HTML レポートで確認し、画像を見て影響を判断します。同条件でも `about:addons` の文字描画が揺れる場合は、同じ構成でもう一度撮って切り分けます。

比較は変化しか示しません。N と N+1 の両方で同じように崩れている箇所は、どの比較にも出ません。修正後の C の画像は、比較の結果とは別に、`dark` ケースを含めて一通り目で見ます。

| ケースの目的 | `tools/visual/cases.py` のケース |
| --- | --- |
| 同梱の既定、組み込みテーマ、オプションを無効にした状態 | `default`、`dark`、`alpenglow`、`bare` |
| タブの外観、寸法、下置き、複数段 | `tabs-photon`、`tabs-compact`、`tabs-below`、`tabs-multirow` |
| メニュー、ツールバーボタン、アドレスバー、サイドバー | `menus`、`buttons`、`urlbar`、`sidebar-bars` |
| クラシック風、半透明、複数オプションの併用 | `winclassic`、`transparent`、`my-local-setup` |

ケースによって、アプリメニュー、右クリックメニュー、ブックマークのサブメニュー、アドレスバー候補、サイドバーなど、撮影される画面が異なります。設定とアドオン画面（`userContent.css`）は `default`、`dark`、`alpenglow` で撮影します。必要な画面がなければ下の個別撮影または手動確認で補います。撮影を追加するときは `shoot_case.py` の `SCENES` と `compare.py` の `scene_order` を参照します。撮影ツールを修正した場合は、同じ構成を 2 回撮り、比較の再現性を確認します。

#### 5.5.2 操作や設定を切り替えた状態の確認

`tools/visual/scene.py` では、タブのドラッグ（`tabdrag`、複数選択は `--multi`）、タブ列（`tabs`）、テーマ（`theme`、`hdrtheme`）、新 UI（`newui`）、アドレスバー候補のメニュー（`urlbarmenu`）、ページ内検索（`findbar`）、アドオン（`addons`）を撮影できます。`run` で撮影前に任意のブラウザ UI 用 JavaScript を実行でき、`compose` で撮影結果を並べられます。

```bash
python3 -I tools/visual/scene.py tabdrag --fx 150-en --rev "${fix_rev:-$base_rev}" --name drag-c
python3 -I tools/visual/scene.py newui --fx 150-en --rev "${fix_rev:-$base_rev}" --name newui-c --new-ui
```

必要に応じて `--enable` / `--disable` でオプションを切り替えます。`userChrome.css` で「only use one option at a time」とある組のオプションを有効にするときは、同じ組で既定で有効なものを `--disable` で外します。各コマンドの引数は `scene.py <コマンド> -h` で確認できます。`newui` は、HTTP の表示を確かめるテスト用サーバー（ポート 8765）を撮影の間だけ自分で立て、終わったら止めます。ポートが使用中なら失敗するので、手で立てたサーバーなどを止めてから実行します。`newui` は HTTPS のページ（既定は `https://www.mozilla.org/en-US/`。`--https-url` で変えられる。`https://` の URL だけを受け付ける。リダイレクトしないページを使う）とテスト用サーバーのページが読み込めたことを確かめてから撮影し、接続エラーなどで読み込めなければ失敗します。比べる撮影どうしでは同じページを使います。個別撮影ではバージョンごとの撮影用プロファイル（`profiles/fx<バージョン>/`）を使い回します。`newui` は実行前の `user.js` と `prefs.js` を退避し、終了時に（失敗したときも）その状態へ戻しますが、テーマやアドオン、`run` で変えた設定などは残るので、既定の状態から撮り直すときは `scene.py reset --fx <バージョン>` でプロファイルを作り直します（同梱の `tools/visual/user.js` だけを置き、一度起動してブックマークを取り込む）。個別撮影は起動のたびにブックマークを名前順に並べ、保存された件数とツールバーに並んだ件数がどちらも 90 件でなければ止まります。撮り直しには新しい `--name` を使い、比べるのは成功した実行の画像だけにします。`newui` は開始時に同じ名前の古い画像を消すので、失敗した実行の画像が前回の画像と混ざることはありません。

`--enable` / `--disable` は、`userChrome.css` と `userContent.css`（about: のページ、新しいタブページ）のどちらのオプションも切り替えます。実行ログの `enable <オプション> (<ファイル名>)` で、どちらのファイルを切り替えたかを確かめます。オプションを有効にした確認として記録するのは、このログが出た実行の結果だけです。about:addons の拡張機能の一覧を撮るときは、`run --js` で一時的な拡張機能（`AddonManager.installTemporaryAddon`、再起動で消える）を入れてから開きます。新しいタブページは撮影用の `user.js` で無効になっていて、Marionette も中身を読み込まない設定にします。撮るときは `scene.py run` に `--pref browser.newtabpage.enabled=true --pref browser.newtabpage.activity-stream.testing.shouldInitializeFeeds=true --pref remote.prefs.recommended=false` を付けます（`--pref` はその実行の間だけ `user.js` に足し、終わると `user.js` と `prefs.js` を元に戻します）。`remote.prefs.recommended=false` がないと Marionette が `shouldInitializeFeeds` を `false` に戻し、ページの中身（`#root`）が空のまま撮れます。撮った画像に検索欄とショートカットが写っていることを確かめてから比べます。

#### 5.5.3 計算済みスタイルの比較

`tools/visual/styleprobe.py` は、指定したリビジョンの CSS に出てくる ID とクラスを手がかりに、起動直後のブラウザウィンドウを調べます。識別子ごとに一致する要素数を記録し、DOM 順の先頭 3 要素について、タグ名、表示状態、レイアウトの計算済みスタイル、サイズを取得します。

```bash
run="$CCSS_WORK/run-$(date -u +%Y%m%dT%H%M%SZ)"; mkdir -p "$run"
( set -e
python3 -I tools/visual/styleprobe.py probe --fx 149-en --rev "$base_rev" --ccss --case default --out "$run/probe-a.json"
python3 -I tools/visual/styleprobe.py probe --fx 150-en --rev "$base_rev" --ccss --case default --out "$run/probe-b.json"
python3 -I tools/visual/styleprobe.py compare "$run/probe-a.json" "$run/probe-b.json"
if [ -n "$fix_rev" ]; then
python3 -I tools/visual/styleprobe.py probe --fx 150-en --rev "$fix_rev" --ccss --case default --out "$run/probe-c.json"
python3 -I tools/visual/styleprobe.py compare "$run/probe-b.json" "$run/probe-c.json"
fi
)
```

- `--ccss` は CustomCSSforFx を適用するオプション。`--case` は撮影ケースの CSS オプションとテーマを使う。タブ数やピン留め、メニューを開くといった操作は撮影ケースと異なる。Firefox 自体の変化を補足で確認する場合は、同じ `--rev` を指定し、`--ccss` と `--case` を省いて A と B の Firefox を比べる。計測対象の UI の設定値は各 Firefox の既定値を使い、撮影の再現性に関わる設定は `tools/visual/user.js` でそろえる。対象の設定がそこで上書きされる場合は、既定値での動作を個別に確認する。
- 比較結果では、比較できた識別子数・要素ペア数、片側にだけ記録された識別子、問い合わせに失敗した共有識別子、要素数の増減を先に読む。片側だけに記録された識別子は、CSS の識別子リストが変わった場合にも出る。比較できる識別子が 0 件の場合は終了コード 1 になる。`--out` に既にあるファイルは、`--replace` を付けない限り上書きを拒否する。上書きする場合も計測前に消すので、計測に失敗したときに古い結果を比べることはない。要素ペアが 0 件の場合は、スタイルの値を比較できていない。
- 先頭要素を順番で組にするため、要素が途中に挿入された場合は前後で別の要素を比べることがある。寸法を見るときは `--sizes` を使う。ブックマークツールバー（`#PlacesChevron`、`#PlacesToolbarItems`、`#PlacesToolbar`）の変化は、計測のたびに揺れることがあるので別の欄に出る。そこだけに出た場合は、再測定して安定性を確認する。
- 色や画像、メニューを開いてから生成される要素、`about:` ページなどは、対応する画面や操作で確認する。比較に入らなかった識別子で修正の判定が必要な場合も、対象画面で補う。

撮影、プロファイル、計算済みスタイルの JSON、比較レポートはリポジトリの外に置きます。`scene.py` の画像出力先は `CCSS_SHOTS` で指定でき、`CCSS_FX` は `--fx` を省略したときのバージョン指定に使えます。

実機確認を終えたら、記録（5.6）に進む前に [外部の報告と照合](#7-外部の報告と照合する) します。照合で見つかった対象の不具合は、5.4 に戻って修正し、この節の確認をやり直してから先に進みます。

#### 状態によってだけ出る項目

- 撮影用のプロファイルは、`%APPDATA%\Mozilla\Firefox\profiles.ini` に版ごとの名前で登録してから使います。登録していないプロファイルでは、普通の起動で出る項目(アプリメニューやアカウントのパネルのプロファイルの項目など)が出ません。一つのプロファイルを複数の版で使いません(新しい版で使ったプロファイルは古い版で開けず、`vislib.py` は起動しないで止まります)。登録したものは作業フォルダーに記録し、消せるようにします。
- アプリメニューの全画面を `visual/menu_sweep.py` で、修正後のコミットについて英語版と日本語版の両方で調べ、`out of line: 0` を確かめます。隠れている項目もすべて表示させ、`appbutton_popup_icons` の有無で文字の位置を比べるツールです。アカウントのパネルの項目は、テスト用のアカウントでサインインしたプロファイルで調べます。
- アイコンを足したら `python3 -I tools/colorized_pair_check.py` を実行し、アイコンのモジュールにあって `_colorized` のモジュールにない id を確かめます。一覧に残すのは、色を付けない理由がある id(パネルの入れ物など)だけです。
- 撮影用の設定(`tools/visual/user.js`)で止めている画面(通知の帯、更新のお知らせなど)は、その画面に当たる規則を変えたとき、または版の差分がその画面に及ぶときに、表示させて CustomCSSforFx のある・なしで比べます。

### 5.6 記録する

`analysis/firefox-NNN.ja.md` に次の内容を書きます。静的チェックの生データは `analysis/raw/firefox-NNN/` に写し（`check-step.done` も含め、出力をすべて写す。`triage.py` は完了マーカーと、仕分けに使う出力ファイルがそろっていないと再検証を拒否する。Firefox 141〜150 の生データは `triage.py` の対象外）、台帳を更新した場合は同じ記録用コミットに含めます。

1. **結論**。対応完了か保留か、主な修正と本数、判断が必要な項目。
2. **設定と影響**。台帳の状態と、修正した項目・修正不要と判断した項目の理由。
3. **実機確認**。Firefox の実バージョン、CSS のリビジョン、構成と操作、差分を確認した画面、計算済みスタイルの比較範囲と結果。確認できなかった項目には、理由と再開時に行う確認を書く。外部の報告との照合結果（7 章）もここに書く。
4. **機械チェックの仕分け**。`## 機械チェックの仕分け` 見出しに `triage-template.md` の表を置き、各項目の扱いを `パッチ`、`誤検出`、`影響なし`、`実機で確認`、`判断が要る` のいずれかにして理由を書く。同じ識別子が異なる検出元に出た場合は、検出元ごとに記録する。

```bash
python3 -I tools/triage.py .work/out/firefox-NNN analysis/firefox-NNN.ja.md
```

修正後の出力を別の場所に置いた場合は、メモの引数の前に出力先を追加します。出力先の直下のフォルダーにある再実行の出力（例 `on-master/`）は自動で対象になりますが、それより深い階層に置いた出力は拾われないので、引数で明示します。初回と修正後の全項目を仕分け、終了コードが 0 であることを確かめます。

### 5.7 master ブランチに反映する

`work` ブランチ で CSS、ツール・手順、メモ・生データ・台帳を別々にコミットします。CSS のコミットメッセージは英語で `FxNNN: …` の形式にします。

[完了条件](#3-完了条件) を満たしたら、`master` ブランチ に切り替えて CSS のコミットだけを順に cherry-pick します。タグを付ける前に、実機で最後に確認したリビジョンと `master` の `current/` が一致することを `git diff --exit-code <確認したリビジョン> master -- current` で確かめ、差分があればタグを付けずに原因を調べます。一致したら対応タグを付けます。CSS 修正がなかった場合もタグを付けます。その後は `work` ブランチ に戻り、`git merge --no-edit master` で取り込み、`git diff master work -- current` に差分がないことを確認します。

例えば Firefox 150 の対応タグは `master` ブランチ で `git tag -a "firefox-150-$(date -u +%F)" -m "Firefox 150"` として作成します。

### 5.8 タグと公開

- タグは `firefox-<バージョン>-<日付>` の形式。日付はタグを付ける日の UTC（`date -u +%F`）。同じバージョンを後日修正した場合は、その日の新しいタグを使い、以前のタグを動かさない。
- Firefox ESR（153 ESR）への追随と ESR 向けの修正は、Firefox 161 まで追いついてから始める。それまでは ESR の版の導入、起動、撮影、確認、ESR についての記録、ESR 用のブランチの作成をしない。153 のタグと修正は `master` に置く。ESR への追随を始めたあとで 153 ESR だけに要る修正が出たときに限り、153 の最後のタグから `153esr` ブランチを作ってそこに置く。
- タグを付ける前に、`python3 -I tools/fork_header.py <タグ名>` で `userChrome.css` と `userContent.css` のヘッダー（Firefox のバージョン、リリース名、元のプロジェクトへのクレジット、fork のリリースへのリンク）をそのリリースに合わせ、配布物に残る元のプロジェクトの URL を書き換えて、そのコミットにタグを付ける。ヘッダーはリリースのたびに更新する。配布物（`current/`）には元のプロジェクトの URL を残さない（クレジットは URL なしの名前で書く）。`release-zip.sh` は、ヘッダーがタグ名を示していないときや元のプロジェクトの URL が残っているときは ZIP を作らずに止まる。
- GitHub Releases は明示的な依頼がある場合に作成・公開する。タグと同じリリース名を使い、対応バージョン、主な修正、非公式 fork であること、無保証であることを英語で短く書く。配布には `tools/release-zip.sh <タグ>` で作ったインストール用 ZIP（`current/` の中身を ZIP の直下に置いたもの）をリリースに添付する。
- リリースノートの修正一覧は、153 の正式リリースまでは `Aris-t2/CustomCSSforFx` の v4.7.5(`14e12f0`)からの全修正を載せる。154 以降は、前のバージョンのリリースからの差分だけを書く。元のプロジェクトは「upstream」ではなく `Aris-t2/CustomCSSforFx` と書く。
- push、タグの push、PR や GitHub 上のブランチの作成も、明示的な依頼がある場合に限る。`Aris-t2/CustomCSSforFx` の Issue や Discussion を参照するときは `Aris-t2/CustomCSSforFx#NNN` と書く。

## 6. 見落としやすい変更

| 変更 | 調べ方 |
| --- | --- |
| `firefox.js` 以外の既定値、Nimbus による段階的な有効化 | 設定を読む実装と実機の状態を併せて確認する。条件を固定して調べる場合は `nimbus.rollouts.enabled` を無効にし、実機の既定状態とは別に記録する |
| JavaScript が生成する要素、親子関係やタグ名の変更 | 設定に応じて要素を作る分岐と生のマークアップ差分を読む。タグを使うセレクターは `git grep` で探す |
| 表示名で要素を選ぶルール（`[label="Bookmarks Toolbar"]` など） | 英語版で、対象の要素と表示名を実機で確かめる。言語に依存しない属性があれば、表示名より優先する |
| ページ固有の識別子の消失 | 同じ識別子が別の `about:` ページにある場合も、変更されたページのマークアップとレイアウトを個別に確認する |
| ドラッグ中などに付く属性や子要素のはみ出し | 実際に操作する。Firefox が親を `visibility: hidden` にする場合は、子の `visibility: visible` が親の指定を打ち消さないか確認する |
| アイコンや `::before` / `::after` への描画の移動 | 画面で確かめる。画像の相対 URL をカスタムプロパティに入れる場合は使用側のスタイルシートが基準になるため、画像を使うルールに直接書く |
| システム色(`-moz-Dialog` など)の値 | 静的チェックには出ない。画面の比較で色が変わったら、`scene.py run` で N と N+1 の計算済みの値を測る |
| 組み込みのダークテーマと `[lwtheme]` | 組み込みのダークテーマ（`firefox-compact-dark@mozilla.org`）と OS のダークモードでは、`:root` に `[lwtheme]` が付かない。`:root:not([lwtheme])` で明るい色を当てるモジュールは、ダークテーマでも当たる。`@media not (prefers-color-scheme: dark)` で囲んであるかを確かめ、`scene.py theme --theme firefox-compact-dark@mozilla.org` のあとに撮る |
| 軽量テーマ用の規則(`[lwtheme]`、`[lwtheme-brighttext]`、`--lwt-header-image`) | 色だけの暗いテーマと明るいテーマ、背景画像のあるテーマ(`theme_frame`)を作り、撮影用プロファイルに一時的なアドオンとして入れて撮る。`[lwtheme-brighttext]` はツールバーの文字が明るいときに付き、`-moz-content-prefers-color-scheme` はテーマによってはそれと一致しない。タブ、アドレスバー、ツールバーのボタン、メニュー、右クリックメニュー、ページ内検索バーを、修正の前後で計算済みの値と画面で比べる |
| 強制カラー | ページの中は `ui.useAccessibilityTheme=1` と `browser.display.document_color_use=2` で撮る。ブラウザーの枠は Windows のコントラスト テーマでしか再現できず、OS の設定を変えるので事前に許可を得る。適用前に `HKCU\Software\Microsoft\Windows\CurrentVersion\Themes` の `CurrentTheme` と、そのテーマ ファイルの写しを取る。コントラスト テーマを適用すると Windows は元のテーマ ファイルを書き換えるため、戻すときは写しを別名で適用し、元のファイルを写しで置き換えてから元のファイルを適用する。色、明暗、壁紙、`HighContrast` の `Flags` が元どおりかを確かめる。規則の当たり方だけを見るときは、Windows を変えずに、撮影用プロフィールで `ui.useAccessibilityTheme=1` と `ui.systemUsesDarkTheme=1`(または `0`)を指定し、ブラウザーの窓で `(forced-colors)` が真になったことを出力で確かめてから測る。この方法ではシステム色が通常の色のままになる。タブ、メニュー、アドレスバー、about:addons を修正の前後で撮り、文字が背景と区別できるかを見る |
| 色・余白・高さ・グリッドなど、Firefox の値を借りるか写している CSS | `release-vardiff.txt` と Firefox の CSS の差分を読み、意図した外観が保たれるかを画面で確かめる |

## 7. 外部の報告と照合する

実機確認のあと、今回の Firefox バージョンで報告された表示崩れや動作の変化を調べ、検証で見落とした箇所がないか確認します。

- **GitHub** では、この fork（`run-jp/CustomCSSforFx`）の Discussions と、`Aris-t2/CustomCSSforFx` の Issues（未解決・クローズ済みの両方）と Discussions を確認します。対象バージョンや、変更のあったモジュール名・UI 部品名で探します。過去の照合例は `Aris-t2/CustomCSSforFx#795` です。
- **Reddit の `r/FirefoxCSS`** では、対象バージョンと `CustomCSSforFx` を組み合わせて検索します。関連する報告が見つかりにくい場合は、プロジェクト名を UI 部品名に置き換えます（例 `Firefox 150 tabs below`）。今回の修正や `current/` のモジュールに関係する投稿を読み、コメントにある再現条件や回避策も確認します。
  - Reddit は curl や自動操作のブラウザーからの取得を拒むので、Windows 11 実機の Edge を一時プロファイル(`--user-data-dir` に新しい空のフォルダー)で開いて読みます。`r/FirefoxCSS` の中を `CustomCSSforFx` で検索し、対象バージョンの公開から次のバージョンの公開までの投稿を選びます。本文とコメントは画面の撮影とスクロールで読みます。
  - 投票、コメント、ログインはしません。CAPTCHA やブロックの画面が出たら、自分では解かずに止めて依頼者に頼みます。読み終えたら Edge を閉じ、一時プロファイルのフォルダーを消します。

関連する報告があれば、投稿の URL、対象バージョン、分かる範囲で設定と再現手順を作業メモに残します。Windows 11 実機で再現を試し、見落としていた不具合があれば修正します。再現しなかった場合や、条件がそろわず試せなかった場合も、その結果を記録します。繰り返し起きそうな見落としは、調べ方をこの手順書やツールに反映します。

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
| `check-step.sh` | 静的チェックをまとめて実行する（`check-release.sh`、`check-pref.sh`、`check.sh` を呼ぶ。共通部分は `checklib.sh`） |
| `release-zip.sh` | 対応タグからリリース用の zip を作る（ヘッダーと元のプロジェクトの URL を確かめる） |
| `fork_header.py` | リリースのヘッダーを書き、配布物の元のプロジェクトの URL を書き換える（`--check` で確かめるだけ） |
| `prefdiff.py` / `prefdiff_parse.py` | `firefox.js` の既定値の変化（正式版と Nightly） |
| `prefledger.py` / `prefscope.py` | 台帳の設定の状態と候補、設定が切り替える CSS と当たっているモジュール |
| `pref_resolve.py` / `mediaq.py` | CSS の `-moz-pref()` を設定値で解決したツリーを作る |
| `cssdiff.py` / `propdiff.py` / `hiddencheck.py` / `jshiddencheck.py` | Firefox の CSS の差分、レイアウト・非表示の変化、JavaScript が隠す要素 |
| `uidiff.py` / `kindcheck.py` / `vardefcheck.py` / `varusecheck.py` / `attrcheck.py` / `vardiff.py` | 識別子・変数・属性のチェック |
| `refcheck.py` | 画像や CSS への参照切れ |
| `onlyin.py` / `triage.py` | 設定ごとの比較にだけ出る項目の抽出、メモの仕分けの検証 |
| `syntaxcheck.js` | 変えたファイルのルール数を Chromium で比べる（`@import` は数えない。追加したファイルは一覧に出すだけ） |
| `visual/shoot.py` / `visual/compare.py` / `visual/scene.py` / `visual/styleprobe.py` | 実機の撮影と比較、操作の撮影、計算済みスタイルの比較 |
| `visual/menu_sweep.py` | アプリメニューの全画面で、`appbutton_popup_icons` のアイコンで文字の位置がずれる項目の一覧(状態によってだけ出る項目も表示させる) |
| `visual/selector_check.js` | Firefox が読めないセレクターと未知のメディア特性の一覧(`scene.py run --js` で実行) |
| `undefvarcheck.py` | フォールバックのない `var()` で、Firefox も CCSS も定義しない名前の一覧 |
| `deadcheck.py` | Firefox のソースのどこにもないセレクター・変数の棚卸し(`--markup` で Firefox の CSS にだけ残る名前、`CustomizableUI.sys.mjs` の移行の処理にだけ残る名前、誰も読まない変数も) |
| `colorized_pair_check.py` | アイコンのモジュールにあって、対の `_colorized` のモジュールに色のない id の一覧 |
| `prune_dead.py` | 一覧の名前の規則を消す(`--decl` で変数の宣言の行も) |
| `oldvars.py` | 前の版の Firefox にだけあった変数名(改名の古い名前)の一覧 |
| `migrate_menuitem_icon.py` / `menuicon_content.py` / `rename_vars.py` / `compat_vars.py` / `pinned_tabs_container.py` / `searchbar_new.py` / `trust_panel.py` / `media_feature_rewrite.py` / `lwtheme_selector_rewrite.py` | 一括書き換え（`migrate_menuitem_icon.py` の出力は相対 URL が効かないため、続けて `menuicon_content.py` で置き換える） |
