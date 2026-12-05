# 手順書:Firefox の1バージョンずつの追従(第2版)

2026-10-25(第2版)/ 2026-12-03(work ブランチの構成に合わせて改訂)

引き継ぎ文書(2026-10-12)の「段階的な追従の手順」を、143〜158 の試行と事後検証(本家 Discussion Aris-t2/CustomCSSforFx#795、Issues、Reddit、pref 依存の見直し)で見つかった穴をふさぐ形で書き直したもの。141〜158 のやり直しはこの手順で行った。以後の段もこの手順書だけを見て進める。

## 0. リポジトリの構成

`work` ブランチは `master` から分かれたブランチで、CSS 一式に加えて次を持つ。`master` は CSS とライセンス・README だけを持つ。

| 場所 | 中身 |
| --- | --- |
| `current/` ほか | CSS 本体(`master` と同じ) |
| `docs/agent-procedure.ja.md` | この手順書 |
| `tools/` | チェック用・一括書き換え用のスクリプト |
| `notes/pref-ledger.tsv` | pref の台帳 |
| `notes/firefox-NNN.ja.md`、`notes/raw/firefox-NNN/` | 段ごとのメモと `check-step.sh` の生データ |
| `.work/`(git 管理外) | Firefox のソース(`.work/trees/<版>/`)と `check-step.sh` の出力(`.work/out/firefox-NNN/`) |

CSS の修正は `work` でコミットし、`master` に cherry-pick する(3.7)。コマンドはすべてリポジトリの最上位で実行する。

## 1. 原則

1. **1 段 = Firefox N → N+1。** その段で起きた変更を、その段のパッチで直す。
2. **既定の設定のまま使う人を基準にする。** 「about:config で旧い値に戻せば動く」は、直ったことにしない。
3. **新しい UI は、既定で有効になる前から追う。** Firefox は新しい UI を pref の裏に入れ、Nightly → 正式版の順に既定を切り替え、数版後に旧 UI のコードを消す(Nova、新検索バー、信頼パネル、新設定画面、サイドバー新方式)。この pref を「台帳」(`pref-ledger.tsv`)に載せて、毎段その状態を確認する。
4. **パッチは足す形で書く。** 新 UI 向けのルールは新 UI にしかない要素を対象にするので、旧 UI のときは何にも当たらない。旧と新で同じ部品なら `:is(旧, 新)` で両方に当てる。旧 UI 向けのルールは、旧 UI のコードが消えた段で片付ける。
   - CCSS 側で `@media -moz-pref()` を使って新旧を分けることはできる。2026-12-04、Firefox 150.0.3 の userChrome.css で、`-moz-pref("…")` と `not -moz-pref("…")` が起動時の値どおりに効き、起動中に pref を切り替えても追従することを確かめた(独自の pref と `sidebar.revamp` で)。使うのは、新旧で同じ要素の値だけを変えたいとき(Nova の寸法など)に限り、要素で分けられるときは今までどおり足す形で書く。userContent.css ではまだ確かめていない。
5. **master に入れるのは CSS の修正だけ。** 解析メモ・生データ・ツールは `work` ブランチにだけ置く。CSS の修正コミットには CSS 以外のファイルを混ぜない(そのまま `master` に cherry-pick できるように)。
6. **対象は `current/` 以下の全モジュール。** Firefox 60〜127 向けの `legacy/` と、128〜139 向けの版別ファイル(`*_fx128-*.css`)は 2026-12-04 に消した。古い版向けのファイルや案内は足さない。

### 1.1 静的なツールと実機の役割

2026-12-05 までに、静的なツールを外部のレビューで十数回直したが、どの修正も master の CSS に要る変更を変えなかった(143〜150 を、レビュー前と後のツールで比べ直して確かめた)。静的なツールは、ブラウザのカスケード・入れ子・条件分岐を Python で真似ているので、作った例ならいくらでも穴が見つかる。そこで役割を次のように分ける。

| 役割 | 担うもの |
| --- | --- |
| 調べる所を絞る | 静的なツール(`check-step.sh` の出力。`cssdiff.py`・`propdiff.py`・`prefdiff.py`・`prefscope.py`・`vardiff.py` など)。変わったファイル・消えた識別子・pref の候補を出す。条件が決まらないものは「未解決」「要確認」として残す |
| 互換性を判定する | 実機の Firefox。計算済みスタイルの比較(3.5.3 の `styleprobe.py`)と画面の比較(3.5.1・3.5.2)。Firefox 自身がカスケード・入れ子・`-moz-pref()`・OS の違いを解決するので、真似る必要がない |
| 結果を保証する | 失敗の伝わり方(`check-step.done`・終了コード)、撮影の成否(`case.json`・`planned.json`)、出力の取り違え防止、参照チェック(`refcheck.py`)。ここは自動化の結果を信頼する前提なので、引き続き厳密に直す |

静的なツールを直すのは、次のどちらかのときだけにする。

1. 実際の Firefox の版のソースで、見落としや誤りが起きたとき(その段のメモに書き、4 節に穴として足す)。
2. 上の「結果を保証する」部分に穴があるとき。

作った例でしか起きない近似の限界は、付録の「静的なツールの既知の限界」に書いて終わりにする。外部のレビューを頼むときは、この基準(「実際の版の差分で、追従作業を誤らせるか」)を添える。

## 2. 準備

1. **起点**:次の段 N → N+1 は、`master` の最新のタグ `firefox-N-<日付>` から始める(`git tag -l 'firefox-N-*' | sort | tail -1`)。台帳は `notes/pref-ledger.tsv` をそのまま引き継ぐ。
   - 始める前に `git diff master work -- current` が空であることを見る。空でなければ、`master` にだけあるコミットを `work` に cherry-pick してから始める(149 の段で、146・147 の修正 2 本が `work` に入っていなかった)。`check-step.sh` も最初にこれを確かめ、`master` にだけある CSS のコミット(同じ中身が `work` にあるものは除く)があればエラーで止まる。
   - やり直しのパッチなど、前に書いたパッチを今の master に当てるときは、その後で作ったルールに古い書き方が残っていないかを `grep` で見る(149 の段で、143 の `menuicon_content` が作ったルールに `[checked=true]` が残っていた)。
   - 最初の起点は、本家 master の最新(v4.7.5 の後の README 更新のみ、`14e12f0`)に README の非公式 fork 表記を足したもの。Firefox 141 向けの修正は v4.7.5 に入っているので、最初の段は **140 → 141**(v4.7.5 が 141 の変更を拾い切れているかを確かめる段)だった。
2. **Firefox のソース**:`tools/fetch-trees.sh .work N N+1`。`browser/`・`toolkit/` の UI 系ファイル(css/js/mjs/xhtml/inc/html/xml、テスト除外)と `sparse-checkout.txt` の範囲を、版ごとに `.work/trees/<版>/` に書き出す。1 版約 3,300〜4,900 ファイル(158 で約 4,900)。2 版で十数秒。Nightly の様子を見たいときも、取得するのは正式版のタグ(`FIREFOX_<版>_0_RELEASE`)だけ。Nightly の既定は firefox.js の `#ifdef NIGHTLY_BUILD` 分岐から読む。
3. **台帳の初期化**(最初の一度だけ。済んでいる):起点の版(140)の CSS で `-moz-pref()` に使われている pref のうち、正式版でまだ無効の UI 切り替えを台帳に載せた(3.2 の末尾)。以後は段ごとに `prefledger.py` の候補から追記する。
   - 書式は `<pref>\t<メモ>`。メモには「何が何に置き換わるか」と、載せた段を書く。
4. **Windows の VM で回すとき**:Git Bash から `tools/*.sh` を使う。`python3` は Microsoft Store の案内に化けるので、Windows 版 Python(3.13)を `python3` の名前で呼べるようにする(`~/bin/python3` に `set -o pipefail` と `python.exe -X utf8 "$@" | tr -d '\r'` の 2 行を書く。UTF-8 と LF で出力させ、Linux で回したときと同じ出力にするため。`set -o pipefail` が無いと、`tr` が Python の終了コードを隠し、ツールが失敗しても成功に見える)。2026-12-04 の 143 の段で、やり直しのときの生データと同じ出力になることを確かめた。

## 3. 1 段の手順(N → N+1)

### 3.1 機械チェックを回す

```
tools/check-step.sh .work/trees/N .work/trees/N+1 current .work/out/firefox-N+1 notes/pref-ledger.tsv
```

終了コードが 0 で、最後に `wrote …` が出たときだけ、出力を使う。渡したツリーが `fetch-trees.sh` の出力でない、どこかのツールが失敗した、といったときは `error:` を出して 0 以外で止まる(2026-12-04 のレビューで、存在しないツリーを渡しても空の仕分け表を作って 0 で終わることが分かって直した)。始めに前回の `check-step.done` と、前回このスクリプトが書いた出力(`pref/` を含む。`on-master/` などの下のフォルダーは残す)を消し、全工程が成功したときだけ、最後に `check-step.done` を書く。始めた時点で `check-step.started` も書くので、`triage.py` は早い段階で止まった回し直しも見つけて止まる。`triage.py` は、渡した出力先と回し直しの出力のどれかにこれが無いと、仕分けを確かめずに止まる(途中で止まった出力が「0 items」で通ることがあったため)。

中でやること:

| 順 | ツール | 見るもの |
| --- | --- | --- |
| 1 | `prefdiff.py` | firefox.js の既定値の変化(正式版、Nightly 先行を分けて) |
| 2 | `jshiddencheck.py --prefs` | 既定が変わった pref を読む JS が隠す要素(例:157 の `#sidebar-header`) |
| 3 | `pref_resolve.py --release` + `check.sh` | 正式版の既定に解決した 2 版の比較(下表の全チェック) |
| 4 | `vardiff.py` | CCSS が使う・上書きする CSS 変数の値の変化。Firefox の中の `var()` をたどって解決した値でも比べる。CCSS が読むだけの変数(borrowed、CCSS の見た目がそのまま変わる)を先に、CCSS も値を入れる変数(overridden)を後に出す |
| 4b | `cssdiff.py` | Firefox の CSS の変化(入れ子を展開し、書式の違いを除いたもの)。ルールの順序だけが変わって、同じファイル・条件・セレクター・プロパティで勝つ値が変わったものは `~` で出す。`@media all`(`pref_resolve.py` が真と決まった条件に書く)は条件なしとして扱う。`@import` と `@layer` の並びが変わったファイルは、前後の並びを出す(カスケード全体は計算しない)。スタイルルールの中の `@media` などに直接書いた宣言(`#nav-bar { @media ... { display: block } }`)は、外側のセレクターの宣言として、その条件付きで数える(2026-12-05 のレビューまでは落としていた。`hiddencheck.py`・`propdiff.py` も同じ)。宣言と入れ子のルールはソースの順に読むので、宣言を入れ子の `@media` の前から後ろへ移して勝つ値が変わったものも `~` で出る(同じレビューで、ルールの宣言を先にまとめて読んでいて出なかったことが分かって直した)。3.3 で読む |
| 5 | `prefledger.py` | 台帳の pref の段階(下記)と、台帳に載せる候補 |
| 6 | `check-pref.sh`(段階が nightly-on / release-flip の pref ごと) | その pref を有効にした同士、無効にした同士、無効 → 有効の比較 |
| 7 | `prefscope.py` | 台帳の pref が切り替える部分と、そこに当たっている CCSS のファイル |

`check.sh` の中身(どれも「CCSS が使っている識別子・変数」に絞って出す):

| チェック | 拾うもの | 試行で見つかった例 |
| --- | --- | --- |
| `uidiff.py` | 識別子が完全に消えた | 153 `#sidebar-main` |
| `kindcheck.py` | id → class など種類の変化(単語は残る) | 143 `#urlbar-background` |
| `vardefcheck.py` | 参照される変数の定義が消えた | 143 in-content 変数 |
| `varusecheck.py` | CCSS が上書きする変数を Firefox が読まなくなった | 149 サイドバー幅、151 パネル余白 |
| `attrcheck.py` | `setAttribute(x,"true")` → `toggleAttribute(x)` で値が空に | 143・146・149・155 |
| `hiddencheck.py` | Firefox 自身の CSS が `display: none` にした | 149 旧 `#searchbar` |
| `propdiff.py` | position・overflow・display・contain・box-sizing の変化(ルールの順序だけが変わって勝つ値が変わったものも `~` で出す。勝つ値は、ファイル・`@media` などの条件・セレクター・プロパティごとに比べる。2026-12-05 のレビューで、`#nav-bar` の `display: flex` と `display: block` のルールを入れ替えても何も出ないことが分かって足した) | 157 `.urlbarView-row`(Aris-t2/CustomCSSforFx#797) |
| `refcheck.py` | CCSS の `@import`・`url()` が、無いファイルを指している(Firefox の変化ではなく CCSS 自身の誤り) | 本家から引き継いだ 4 行(2026-12-04 に外部のレビューで見つかった) |

台帳の pref の段階(`prefledger.py`):

| 段階 | 意味 | この段でやること |
| --- | --- | --- |
| absent / off | まだ無い、どこでも無効 | 何もしない(Nightly で有効になるのを待つ) |
| **nightly-on** | Nightly だけ既定で有効 | **新 UI 向けのルールを足す形で書く**(`pref/<名前>/on-checks.txt`、`off-to-on-checks.txt`、`prefscope.txt`) |
| **release-flip** | この段で正式版の既定が有効に | 足したルールで足りているかを確かめる。漏れがあればここで直す |
| release-on | すでに既定で有効 | 3 の正式版の比較に含まれる。追加の作業なし |
| **old-gone** | UI のファイルがどれも pref に触れなくなった | 旧 UI だけに当たるルールを片付ける(`prefscope.py` の off 側) |
| **unresolved** | 正式版・Nightly のどちらでも既定値が読めない(`firefox.js` に行が無い、解釈できない `#if`、真偽でない値)のに、UI のファイルがまだ pref に触れている(CSS に分岐があってもなくても) | 手で `firefox.js` と `prefscope.txt` を読んで段階を決める。`triage.py` が `ledger:unresolved` として仕分けに入れる。2026-12-05 のレビューで、既定値が読めないだけの pref を old-gone と出していた(手順では旧 UI のルールを消す合図になる)ことが分かって分けた。次の日のレビューで、CSS に分岐があると off になっていたのも直した |

### 3.2 台帳を更新する

`.work/out/firefox-N+1/prefledger.txt` の「candidates」を一つずつ見て、UI を切り替えるものを台帳に足す。判断は `prefscope.py <tree> <CCSS> <pref>` の出力(関係するファイルと CCSS のファイル)を見て行う。足したら `check-step.sh` を回し直す。

- 載せる:要素の表示・非表示や、新しい部品への置き換えを切り替えるもの(例:`sidebar.revamp`、`browser.search.widget.new`)。
- 載せない:通信・テレメトリ・AI 機能の中身など、CCSS が触る UI に関係しないもの。迷ったら載せる(毎段 1 行増えるだけ)。
- 利用者が設定画面で選ぶ UI(縦タブの `sidebar.verticalTabs` など)は、既定値が切り替わるものではないので台帳に載せない。そのモジュールの対象になる UI として、毎段の正式版の比較で `prefscope.py` を併せて見る。
- 起点(140)の台帳:`sidebar.revamp`、`sidebar.revamp.round-content-area`、`browser.profiles.enabled`、`browser.privatebrowsing.felt-privacy-v1`、`security.certerrors.felt-privacy-v1`、`browser.theme.native-theme`。140 の CSS で `-moz-pref()` に使われていて、正式版でまだ無効のもの。

### 3.3 差分を読む

機械チェックでは見つからない変更があるので、主要ファイルの差分は毎段読む。例:143 のメニューアイコンの描き方、141 のピン留めタブの親要素の変更(識別子はどれも残るので出ない)、141 のタイトルバーボタンの描き方。

- CSS は `cssdiff.txt`(`cssdiff.py` の出力)で読む。141 のように全体が整形し直された段でも、中身の変化だけが残る。
- マークアップ(xhtml/inc)は生の差分で読む。要素の親子関係が変わっていないかを見る。

- `browser/themes/shared/` の `browser-shared.css`、`toolbarbuttons.css`、`tabbrowser/tabs.css`、`urlbar*.css`、`sidebar.css`、`menu*.css`、`panels.css`
- `toolkit/themes/shared/` の `menu.css`、`popup.css`、`global-shared.css`、`design-system/` のトークン
- `browser/base/content/navigator-toolbox.inc.xhtml`、`browser.xhtml` 系
- 台帳の pref が nightly-on / release-flip の段は、`prefscope.txt` が挙げるファイル

### 3.4 パッチを書く

三種類に分けて、それぞれ別のコミットにする。

1. **正式版の崩れ**(3.1 の 3・4 で出たもの)
2. **新 UI 向けの追加**(段階が nightly-on / release-flip の pref)
   - 新 UI にしかない要素を対象にする。旧と同じ部品なら `:is(旧, 新)`。
   - Shadow DOM の内側は userChrome.css から届かない。`::part()` があれば使い、無ければ「届かない」とメモに書く。
3. **旧 UI の片付け**(段階が old-gone の pref)

書き方の決まり:

- 変数の改名は、旧名を消さずに新名を足す(`var(--新, var(--旧))`)か、両方に値を入れる。旧名がまだ別の場所で読まれていることがある(152 → 156 の `--panel-background`)。
- 値のない属性は `[attr]`、`[attr="true"]` は使わない。
- 書き換えは手作業ではなくスクリプトで行い、スクリプトは `tools/` に残す(`migrate_menuitem_icon.py`、`rename_vars.py` など)。スクリプトの追加は CSS の修正とは別のコミットにする。

### 3.5 確かめる

1. 直した CCSS で `check-step.sh` を回し直し、直した項目が消えていることを見る。残った項目は、理由をメモに書く。
2. 構文の確認:`node tools/syntaxcheck.js . firefox-N-<日付> HEAD`(前の段のタグ)。変えたファイルを Chromium で読み込み、ルール数が減っていないことを見る。
3. 画面の比較(Windows の VM で Firefox を動かせるとき):3.5.1 の手順で、決まった設定の組み合わせごとに同じ画面を撮って比べる。操作中だけの見た目や、pref を切り替えたときの画面は 3.5.2 の `scene.py` で撮る。
4. 計算済みスタイルの比較(Windows の VM):3.5.3 の `styleprobe.py` で、CCSS が使う id・クラスの要素の有無・表示・レイアウトの値を、N と N+1 で比べる。

#### 3.5.1 画面の比較(`tools/visual/`)

決まった設定の組み合わせ(ケース)ごとに、Firefox を新しいプロファイルで起動し、決まった画面を撮る。撮った 2 組を 1 画素ずつ比べ、違う所を赤で示した HTML の報告を作る。Python 3 と Pillow で動く(`python -m pip install pillow`。Pillow の利用条件は MIT 系の MIT-CMU で、使うだけなら制約は無い)。PowerShell は使わない。

前提(VM `C:\ClaudeCodeWork`):

- Firefox を版ごとに `C:\ClaudeCodeWork\fx<版>\` に入れておく(自動更新は `distribution\policies.json` で止め、ブックマークツールバーに 90 個のブックマークを入れる)。
- 英語版(en-US)も版ごとに `C:\ClaudeCodeWork\fx<版>-en\` に入れ、確認はこちらを主にする(利用者の多くは英語版。表示名で要素を選ぶルールや、文字の長さで収まりが変わる所は、日本語版では確かめられない)。ツールには `--fx <版>-en` と渡す(`shoot.py` の出力は `fx<版>-en-<ラベル>`)。日本語版は、文字の収まりを見たいケースに絞って使う。2026-12-05 に 149・150 の英語版を入れ、`styleprobe.py` の全ケースと画面の比較で、149→150 の変化が日本語版と同じであることを確かめた。
- 画面の解像度・拡大率・Windows の配色は撮るたびに変えない。違う条件で撮った組どうしは比べない。
- 撮っている間は VM の画面を触らない(実際のマウス操作で右クリックメニューを開き、画面をそのまま撮るため)。
- コマンドはリポジトリの最上位で、Git Bash からでも PowerShell からでも呼べる(`python3` は 0 節 4 の置き換え。PowerShell からは `python`)。

撮る(1 回 = 1 つの Firefox の版 × 1 つの CCSS のリビジョン。15 ケースで約 6 分):

```
python3 -I tools/visual/shoot.py --fx 142 --rev master
python3 -I tools/visual/shoot.py --fx 142 --rev 14e12f0 --label upstream
```

結果は `C:\ClaudeCodeWork\visual\fx<版>-<ラベル>\<ケース>\<画面>.png` と、使った設定・版・その回に書いた画像の一覧を書いた `case.json`。`--cases default,menus` で一部だけ撮れる。

出力先は 1 回ごとに分ける。中身のある出力先は使わずに止まる(`--label` を変えるか、消してよければ `--replace`)。前の回の画像が残っていると、今回撮れなかった画面を前の画像で「同じ」と比べてしまうため(2026-12-04 のレビューの指摘)。`shoot.py` は、最後の試行の終了コード・タイムアウト・`case.json` を合わせて成否を決める。`shoot_case.py` は `case.json` を一時ファイルに書いてから名前を変える。`shoot.py` は始めに撮る予定のケースを `planned.json` に書き、`compare.py` は予定にあってフォルダーの無いケースを撮影失敗にする(`--cases` で絞ったケースは予定に入らないので「片方のみ」のまま)。読めない `case.json` と、項目の型が違う `case.json`(`vislib.read_case` で確かめる)は、`shoot.py` も `compare.py` もそのケースの失敗として扱い、ほかのケースは続ける。`case.json` を書いたあとに 0 以外で終わった回は失敗とし、その `case.json` を `case.json.rejected` に変えて `compare.py` が比べないようにする(2026-12-05 のレビューの指摘)。撮れなかったケース(`case.json` が無い、失敗した画面がある)は 1 回撮り直し、それでも撮れなければ最後に一覧を出して終了コード 1 で終わる。`compare.py` はそのケースを比べず「撮影失敗」と表に出し、終了コード 1 で終わる。撮り直してから比べる。比べる撮影先が無いときと、両方にある画面が一つも無い(比べた画像が 0 組の)ときも、0 以外で終わる。`--replace` で消すのは、`shoot.py` 自身が作った出力先(`.shoot-run` がある)だけ。`shoot_case.py` は何も消さず、中身のある `--out-dir` は断る。メニューを開く画面(アプリメニューとその中の画面、ページ・タブのコンテキストメニュー、メニューバー、ブックマークのメニュー・フォルダー)は、メニューが開いた(`state` が `open`)のを確かめてから撮り(アプリメニューの中の画面は、そのサブビューに切り替わって表示されたことまで確かめる)、開かなければその画面を失敗にする。閉じる処理とブックマークの片付けは、失敗したときも行う(2026-12-05 のレビューで、メニューが開かないまま撮った画像が成功として通ることが分かって直した)。撮り直しのときは、`shoot.py` が今回の回のケースのフォルダーを空にしてから呼ぶ。

比べる:

```
python3 -I tools/visual/compare.py --a 'C:\ClaudeCodeWork\visual\fx142-upstream' --b 'C:\ClaudeCodeWork\visual\fx142-master' --out 'C:\ClaudeCodeWork\report\visual-fx142-upstream-vs-master'
```

比べ方は二通り。

| 比べるもの | A | B | 見ること |
| --- | --- | --- | --- |
| この段の CCSS の修正 | 同じ Firefox、前のタグ(最初の段は本家 `14e12f0`) | 同じ Firefox、この段の `HEAD` | 直した所だけが変わり、ほかの画面は「同じ」であること |
| Firefox の変化 | 前の版の Firefox、前のタグ | 新しい版の Firefox、この段の `HEAD` | 変わった所が、Firefox 自身の変化か CCSS の崩れか |

Firefox の版をまたぐ比べ方では、Firefox 自身の変化(文言、アイコン、余白)もすべて出る。数字ではなく画像で判断する。崩れを見つけたら 3.4 に戻り、メモの「実機で確認してほしいこと」は、ここで確かめたものを「確認済み」に移す。

ケース(`tools/visual/cases.py`):

| ケース | 設定 | 選んだ理由 |
| --- | --- | --- |
| `default` | 同梱の `userChrome.css` のまま | 多くの人はここから数行だけ変えて使う |
| `dark` | 同上 + 内蔵のダークテーマ | 色の変数が別の分岐になる |
| `alpenglow` | 同上 + Alpenglow(画像付きのテーマ) | `:-moz-lwtheme` 向けのルールが多い |
| `bare` | 設定をすべて無効 | CCSS の土台(変数と共通ルール)だけの変化を切り分ける |
| `tabs-photon` | Firefox 風タブ(`default_tabs_photon`)、閉じるボタンはホバー時だけ | タブの外観のファイルは崩れやすい |
| `tabs-compact` | Firefox のタブを小さく(高さ・余白・タブ線) | Firefox の寸法を写しているので、Firefox が寸法を変えるとずれる |
| `tabs-below` | タブをナビゲーションツールバーの下に | よく使われる配置。ツールバーの並びに依存する |
| `tabs-multirow` | タブを複数段に(タブ 30 個) | 要望の多い設定で、タブバーの内部に手を入れている |
| `menus` | メニューバーを表示、コンパクトなメニュー、右クリックメニューの別の形 | メニューは多くのファイルが手を入れている |
| `buttons` | ボタンを Firefox の平らな形に、アイコンの下に文字、戻る・進むをつなげる、別のアイコン | ツールバーボタンのファイル |
| `urlbar` | アドレスバーの色・角丸、候補の 2 行表示と区切り線 | Firefox がよく作り直す部分(候補の行の構造) |
| `sidebar-bars` | サイドバー、検索バーを上に、ブックマークツールバーを下に、複数段 | 内容領域の配置を変えるファイル |
| `winclassic` | ボタンを Windows クラシック風に、Firefox 4.5 ごろのアイコン | ツールバーのボタンをすべて描き直す。実際に使われている設定から |
| `transparent` | 半透明の配色(`color_variables_transparent`)、上部ツールバーとタブに色 | 色の変数が UI の大部分に届く。実際に使われている設定から |
| `my-local-setup` | 実際に使われている設定の組み合わせ(同梱の設定だけ。末尾の独自 CSS は除く)、メニューバーを表示 | 実際に使われている組み合わせを 1 つは必ず確かめる |

利用者の数の統計は無いので、選び方は「同梱の既定」「本家の Issue や r/FirefoxCSS でよく話題になる設定」「Firefox の変化で崩れやすいファイル」の三つを基準にした。崩れが見つかったのにどのケースにも入っていなかった設定は、ケースに足す。

画面(ケースごとに全部撮る):

| 画面 | 中身 |
| --- | --- |
| `toolbox` | ウィンドウ上部(タブ・ツールバー・ブックマークツールバー)だけ |
| `window` | ウィンドウ全体 |
| `appmenu` | ≡ メニューを開いたところ |
| `urlbar` | アドレスバーに「visual」と入れ、候補の 2 行目を選んだところ(履歴は撮るたびに同じものを入れる) |
| `pagecontext` / `tabcontext` | ページとタブの右クリックメニュー |
| `menubar` | メニューバーを出し、「表示」メニューを開いたところ |
| `bmmenu` | メニューバーを出し、「ブックマーク」メニューを開いたところ(メニューのアイコン。`default`・`menus`・`winclassic`・`my-local-setup` だけ。Firefox 143 で、ほかの画面に写らないメニューのアイコンが消えていたので足した) |
| `appmenu-bookmarks` / `appmenu-history` / `appmenu-moretools` | ≡ メニューの「ブックマーク」「履歴」「その他のツール」を開いたところ(`bmmenu` と同じ 4 ケース。`appmenusub` で指定。`my-local-setup` は ≡ ボタンを隠しているので開かない) |
| `bmfolder-toolbar` / `bmmenu-toolbarsub` | ブックマークツールバーの先頭にフォルダー(中にフォルダー・項目・区切り)を作り、そのドロップダウンと、「ブックマーク」メニュー →「ブックマークツールバー」を開いたところ。撮った後にフォルダーは消す(同じ 4 ケース。`bmfolders` で指定。146 の段で、フォルダーのアイコンを確かめるために足した) |
| `sidebar` | ブックマークのサイドバーと検索バーを開いたところ |
| `about-preferences` / `about-addons` | 設定画面とアドオンマネージャー(`default`・`dark`・`alpenglow` だけ。`userContent.css` の確認) |

撮る条件をそろえるためにしていること:

- ケースごとに新しいプロファイルを作る(`tools/visual/user.js`。Firefox の UI の pref は既定のまま)。1 回目の起動で履歴とブックマークの並びを入れて終了し、2 回目の起動で撮る(同じ起動の中で撮ると、ブックマークツールバーが描きかけのことがあった)。
- ブックマークツールバーは、2 回の起動のどちらでも数が変わらなくなるまで待ってから名前順に並べ直す(`policies.json` のブックマークは入る順が毎回違い、最後の 1 個は 2 回目の起動で入る)。
- テーマは起動の前に `extensions.activeThemeID` で選ぶ(起動中に切り替えると、ブックマークツールバーが描き直されないことがあった)。
- ウィンドウは 1300×760、タブは 5 個(先頭 2 個をピン留め、3 個目を選択)。アイコンが動く about:robots・about:credits・about:rights は開かない。
- アニメーションと機能紹介の吹き出しを止め、Marionette が付けるアドレスバーの縞模様を外す。
- 撮る前にマウスを画面の隅へ動かし、キャレットの出ない所にフォーカスを移す。

同じ Firefox と同じリビジョンで 2 回撮って比べると、`about-addons` で文字の描き方が数千画素ぶん揺れることがある(Firefox 142 で確認。原因は未特定)。ほかの画面は「同じ」になる。手順やツールを変えたら、この「同じものを 2 回撮って比べる」を一度やり、揺れが増えていないことを確かめる。

ツールの中身:`shoot.py`(ケースごとに別のプロセスで `shoot_case.py` を呼ぶ。Marionette が止まっても全体は止まらない)、`shoot_case.py`(1 ケース)、`compare.py`(比較と報告)、`vislib.py`(Marionette の接続、画面の取り込み、実際のマウス・キー操作、CCSS の配置と `@import` の切り替え)、`cases.py`(ケース)。画面を足すときは `shoot_case.py` の `SCENES` に足し、`compare.py` の `scene_order` に並びを足す。

2026-12-04 に PowerShell 版から書き直した。同じ Firefox 150・同じリビジョンで両方の版で 15 ケースを撮り、`compare.py` で比べた。右クリックメニューを除く全画面が一致した(許容差 24。違いはウィンドウ下端の数画素で、色の差 1)。右クリックメニューは 1 画素ずれていた。右クリックする位置を、PowerShell の `[int]` と同じ偶数丸め(`round()`)にそろえて撮り直し、一致した。比較の報告(`compare.py`)は PowerShell 版と同じ画像・同じ数字を出し、`scene.py` のタブ列・タブのドラッグ・ページ内検索バーは画素単位で一致した。

#### 3.5.2 操作のシーン(`tools/visual/scene.py`)

15 ケースの固定の撮影では写らないもの(ドラッグ中、新しい UI の pref を切り替えたとき、ページ内検索バーなど)は、`scene.py` のコマンドで個別に撮る。142・147 の段のタブのドラッグ、148 の新しい UI は、これで見つけた。どれも Firefox を `C:\ClaudeCodeWork\profiles\fx<版>` のプロファイルで起動し直し(タブ 5 個、先頭 2 個をピン留め)、`--rev` の CCSS を `--enable` / `--disable` の設定で入れ、Marionette で操作してから画面を撮る。

```
python3 -I tools/visual/scene.py tabdrag --fx 150 --rev master --name drag-150
python3 -I tools/visual/scene.py newui --fx 150 --rev master --name newui-on --new-ui
python3 -I tools/visual/scene.py compose --out 'C:\ClaudeCodeWork\shots\drag.png' '149|C:\ClaudeCodeWork\shots\drag-149.png' '150|C:\ClaudeCodeWork\shots\drag-150.png|0,0,900,34|2'
```

| コマンド | 撮るもの |
| --- | --- |
| `tabdrag` | タブを実際のマウス操作でドラッグしている途中(`[dragtarget]`)。`--multi` で 2 つ選んだタブのドラッグ(重ね表示、`multiselectStacking`) |
| `tabs` | ピン留めタブ・通常タブを選んだときのタブ列 |
| `theme` | 組み込みテーマ(`--theme` にアドオンの ID)に切り替えたツールバー。プロファイルはそのテーマのままになるので、撮った後に `--theme default-theme@mozilla.org` で戻す(戻さないと、後の撮影がそのテーマで写る) |
| `hdrtheme` | ヘッダー画像のあるテーマ(`tools/visual/hdrtheme/` を一時的なアドオンとして入れる。`:root[lwtheme-image]`) |
| `newui` | 新検索バー・信頼パネル・新サイドバーの pref をまとめて true(`--new-ui`)/ false にし(Nimbus を止める)、HTTPS・HTTP のページとサイドバーを撮る。HTTP のページは `http://plain.test:8765/` を使うので、別に `python -m http.server 8765` などを動かしておく |
| `urlbarmenu` | URL バー候補の行と「…」ボタン(`--strip-old` で旧クラス名を外す) |
| `findbar` | ページ内検索バー |
| `addons` | about:addons のテーマ一覧 |
| `run` | 任意の chrome の JS(`--js`)を実行してから、指定した範囲を撮る(新しいシーンを試すとき) |
| `compose` | 撮った画像を、ラベルを付けて縦に並べた 1 枚にする(`ラベル\|パス[\|x,y,幅,高さ][\|倍率]`) |

- Firefox の版は `--fx` で渡す(省くと環境変数 `CCSS_FX`)。各コマンドの引数は `scene.py <コマンド> -h` で見られる。
- **撮った画像・プロファイル・比較の報告は、リポジトリに入れない。** 画像は `C:\ClaudeCodeWork\shots`(`CCSS_SHOTS` で変更可。作業フォルダーは `CCSS_WORK`)に書く。出力先がリポジトリの中を指すと、`scene.py`・`shoot.py`・`shoot_case.py`・`compare.py` がエラーで止まる。`.gitignore` も `current/` 以外の画像を無視する(例外は `tools/visual/hdrtheme/header.png`。撮影に使う試験用テーマの画像)。
- 撮ったものは、段のメモに、何をどの版・どのリビジョンで撮ったかと結果を文章で書く(画像はメモに入れない)。
- 崩れを見つけたシーンは、15 ケースに入れられるものなら `cases.py` に足す。操作が要るものは `scene.py` にコマンドとして足す。
- ツールは Python で書く(PowerShell のスクリプトは足さない)。Windows の操作は `ctypes` で `user32` を呼び、画面の取り込みと画像の処理は Pillow を使う。

### 3.6 記録する

`notes/firefox-NNN.ja.md` を次の形で書く。

1. 結論(重さ、パッチの本数、主な内容)
2. 台帳の表(各 pref の段階)
3. 見つかった変更と対応(パッチで直した / 直さない理由)
4. 実機で確認してほしいこと(Windows の VM で Firefox を動かせるときは、ここに挙げた項目はすべて VM で確かめてから報告し、結果を「確認済み」として書く。利用者に確認を頼むのは、VM では確かめられないものだけ。2026-12-04 からの決まり)
5. 誤検出だったもの
6. 機械チェックの仕分け(`## 機械チェックの仕分け`):`check-step.sh` が書く `triage-template.md` の表を貼り、全項目の「扱い」を `パッチ` / `誤検出` / `影響なし` / `実機で確認` / `判断が要る` のどれかで埋め、メモに理由を一言書く。`python3 -I tools/triage.py .work/out/firefox-NNN [.work/out/firefox-NNN-on-master …] notes/firefox-NNN.ja.md` が 0 で終わる(埋めていない項目が無い)ことを確かめてからコミットする。直した CSS で回し直した出力も、同じ表で仕分ける。`triage.py` は出力先の下にある回し直しの出力(`on-master/` など、`release-checks.txt` のあるフォルダー)も一緒に読み、別の場所に置いた回し直しは出力先をもう一つ渡す。同じ項目でも、検出した節が違えば別の行にする(出どころが `checks:hidden` と `checks:layout` のように節の種類で分かれる。2026-12-05 のレビューで、149 の `#searchbar` が「新たに隠れた」と「レイアウトの宣言」の両方に出ていたのに 1 行で通ることが分かって分けた)。回し直しでだけ出た項目に行が無ければ 0 で終わらない(2026-12-04 のレビューで、150 の `on-master/` にだけ出た `--border-color-interactive` が表に無いまま通ることが分かって直した)。150 の段で、`release-vardiff.txt` に出ていた `--input-border-color` を読み飛ばした(やり直しのときと合わせて 2 回)ことから足した。

生データ(`.work/out/firefox-NNN/` の中身)は `notes/raw/firefox-NNN/` に写してコミットする。台帳を更新したら `notes/pref-ledger.tsv` も同じコミットに入れる。

### 3.7 master に入れる

`work` での 1 段ぶんのコミットは、次の順に分ける。

1. CSS の修正(3.4 の三種類ごと。`current/` の中だけを変える)。メッセージは `FxNNN: …`。
2. `tools/` の追加・変更(あれば)
3. `notes/`(メモ、生データ、台帳)

そのあと:

```
git switch master
git cherry-pick <1 の CSS コミット>...
git tag -a firefox-N+1-$(date -u +%F) -m "Firefox N+1"   # 修正が 0 本の段もタグは打つ
git switch work
git merge --no-edit master                # 中身は同じなので衝突しない
git diff master work -- current    # 空であること
```

`work` を `master` に丸ごとマージしない(`docs/`・`tools/`・`notes/` が master に入ってしまう)。push とタグの push は、頼まれたときだけ行う。

### 3.8 タグとリリースの名前

- タグは `firefox-<版>-<日付>`(例:`firefox-141-2026-12-03`)。版は対応させた Firefox のメジャー版、日付はタグを打った日(UTC、`YYYY-MM-DD`)。本家の `v4.x` の番号は続けない。
- 同じ版を後から直し直したときは、元のタグを動かさず、新しい日付で別のタグを打つ。
- リリースは GitHub Releases に、このタグで作る。zip はリポジトリに置かず、GitHub が自動で付けるソースの zip を使う。リリース名はタグと同じにし、本文は英語で短く(対応する Firefox の版、主な修正、非公式 fork であることと無保証であること)。
- 本家の Issue・Discussion は、リリース本文・コミットメッセージ・メモのどこでも `Aris-t2/CustomCSSforFx#NNN` と書く。`#NNN` だけだと、GitHub がこの fork の(無効にしてある)Issue へのリンクにしてしまう。
- リリースの作成と公開は、頼まれたときだけ行う。

#### 3.5.3 計算済みスタイルの比較(`tools/visual/styleprobe.py`)

CCSS が使う `#id`・`.class` ごとに、実機の Firefox のブラウザウィンドウで、要素の数と、先頭 3 つの要素のタグ・表示されているか(`checkVisibility()`)・レイアウトに関わる計算済みの値(`display`・`position`・`visibility`・`overflow`・`flex-direction`・`order`・`z-index`・`contain`・`grid-template-*` など)・大きさを記録する。2 つの記録を比べ、消えた・増えた・表示されなくなった・表示されるようになった・値が変わった要素を出す。

```
python3 -I tools/visual/styleprobe.py probe --fx 150 --rev master --out C:/ClaudeCodeWork/visual/probe/fx150-bare.json
python3 -I tools/visual/styleprobe.py probe --fx 150 --rev master --ccss --case tabs-below --out C:/ClaudeCodeWork/visual/probe/fx150-tabs-below.json
python3 -I tools/visual/styleprobe.py compare <N の json> <N+1 の json> [--sizes]
```

- CCSS なし(`--ccss` を付けない)の N と N+1 を比べると、CCSS が当てている要素に Firefox 側で起きた変化が分かる。`--ccss --case <ケース>` で、3.5.1 のケースと同じ選択肢・テーマを入れた状態を比べる。
- `--sizes` を付けると大きさの変化も出す(タイトルやウィンドウの幅でも変わるので、読むときに選ぶ)。
- 出力はリポジトリの外に置く。
- 見られるのは、起動直後のブラウザウィンドウだけ。閉じたポップアップ・パネルの要素は、DOM にはあるが表示されていない(両方で visible が false)。パネルを開いたときに作られる要素と about: ページは見ていない。そこは 3.5.1・3.5.2 の画面の比較で見る。
- ブックマークツールバーの中身と、あふれたときに出る `#PlacesChevron` が落ち着くのを待ってから記録する。それでも `#PlacesChevron`(と `#PlacesToolbarItems` の幅)は、記録した時点しだいで表示・非表示が入れ替わることがある(149→150 の 15 ケースで、両方向に 2 回)。この 2 つだけが変わったときは、撮り直して確かめる。
- 149→150 で試した結果(2026-12-05):CCSS なしでも、3.5.1 の全ケース(`--ccss --case`、大きさも含む)でも、出たのは `#navigator-toolbox` の `position` が `relative` から `static` に変わったことだけだった(上の `#PlacesChevron` を除く)。150 の段で `cssdiff.txt` から読み取って画面の比較で確かめた「ツールバーの背景(`.browser-toolbox-background`)が `body` に移った」変化と同じもの。

## 4. 機械チェックで今も見えないもの

- **firefox.js 以外で既定値が決まる pref**:`StaticPrefList.yaml` などは取得していない。`prefscope.py` で、その pref を読むファイルを見る。
- **Nimbus での段階的な有効化**:一部の利用者だけ、既定と違う状態になる。台帳の pref を nightly-on の段から追えば、多くは前もって対応できる。148 では、`firefox.js` の既定が false のままの `sidebar.revamp` が、ロールアウト `upgraded-sidebar-rollout-without-messaging-145-156` で新しいプロファイルでも true になった(台帳の段階は nightly-on のまま)。3.5.1 の撮影用プロファイルもロールアウトを受けるので、版をまたぐ比較では、ロールアウトの有無も Firefox 側の変化として出る。どの状態だったかは `about:config` の `sidebar.nimbus` などで確かめ、pref を固定して比べたいときは `nimbus.rollouts.enabled` を false にする。
- **見た目の値の変化**:`vardiff.py` は変数の値だけを見る。高さや余白が合っているかは実機でしか分からない。VM が使えるときは 3.5.1 の画面の比較で見る(撮るのはケースに入れた設定の組み合わせと画面だけ)。
- **操作中だけの見た目**:タブのドラッグ中の `[dragtarget]` のように、操作している間だけ付く属性で配置が変わると、静止した画面では分からない(142 の `default_tabs_photon*.css`。ドラッグ中のタブが `position: absolute` になって高さが縮む)。`propdiff.py` でこの種の属性の `position` や `z-index` が変わったら、実機で操作して確かめる項目に入れる。
- **`visibility: visible` の強制**:`visibility` は子が自分で `visible` にすると、親が `hidden` でも見える。Firefox が親要素を `visibility: hidden` で隠すようになると、CCSS が子に `visibility: visible !important` を付けている所だけが透けて見える。147 で複数タブのドラッグの重ね表示(`browser.tabs.dragDrop.multiselectStacking`)が有効になり、下に隠れたタブの × ボタンが `tab_close_always_visible.css` で見えていた(147 の段で修正。`inherit` にした)。Firefox の CSS に `visibility: hidden` が増えたら、その要素の子に CCSS が `visibility: visible` を付けていないかを `git grep` で探す。表示を強制したいだけなら `visible` ではなく `inherit` にする。
- **JS が動的に付ける属性・id**:`attrcheck.py`、`jshiddencheck.py` で拾えるのは決まった書き方だけ。
- **誤検出**:クラスは Firefox の CSS 側しか見ていないので、マークアップに残っているクラスを「消えた」と出すことがある。
- **pref ごとに JS が作る要素を変える場合**:`if (nova) { … } else { … }` のように、pref で作る要素そのものが変わると、on 側の比較では「CSS から消えた」とだけ出る。マークアップや JS に名前が残っていても、その pref のときに作られているとは限らない(155 の `.urlbarView-userContext-*`。Nova では作られない)。「消えた」と出たら、作っている JS を開いて分岐を確かめる。
- **文書ごとの識別子の有無**:「識別子が丸ごと消えた」は全ファイルを合わせて見るので、別の about: ページに同じ名前が残っていると出ない(153 の about:addons の `#categories`。about:preferences には残っている)。`propdiff.py` でレイアウトの宣言が消えたことから気づくことが多いので、about: ページの大きな変化はここを見る。
- **Firefox の値を写したパッチ**:155 の `findbar_on_top.css` は、Firefox の `.browserContainer` のグリッドの定義を写している。以後の段で `content-area.css` の `grid-template-*` が変わったら、パッチも合わせる。
- **要素の種類(タグ名)の入れ替え**:143 でメニューのアイコンが `<image>` から `<img class="menu-icon">` に替わり、`popup_compact_menus.css` の `:is(#context-back, …) image` が当たらなくなった(145 の段で修正)。チェックは `#id` と `.class` を見ていて、タグ名だけで指すセレクタ(`image`、`label`、`hbox` など)は拾わない。Firefox のマークアップでタグ名が替わったら、`git grep` でそのタグ名を使う CCSS のセレクタを探す。
- **擬似要素で描く飾り**:142 で、折りたたんだタブグループの名前の下の線が `.tab-group-label-container::after` で描かれるようになり、`.tab-group-line` を隠す `default_tabs_no_tab_line.css` では消えなかった(145 の段で修正)。CCSS が隠している飾りと同じ見た目のものが、別の要素の `::before` / `::after` に増えていないかは、実機で見る。
- **CCSS が借りている Firefox の変数の値の変化**:`urlbar_background_old_colors.css` は、昔の URL バーの枠の色として `--toolbar-field-border-color: var(--input-border-color)` と Firefox の変数を借りていた。150 で `--input-border-color` の値が別のトークン(明るい灰色)に変わり、枠の色が変わった。`vardiff.py` には出るが、識別子は消えていないので他のチェックには出ない(150 の段で、実機の画面の比較で気づいた)。今の `vardiff.py` は、こういう変数を `## borrowed` の節の先頭に、解決した値(実際の色)つきで出す。`release-vardiff.txt` の項目のうち、CCSS が自分の変数や Firefox の変数に `var(--…)` で代入しているものは、値が変わっても見た目を保ちたいのかを確かめ、保ちたいなら前の値を直接書く。
- **表示名で要素を選ぶルール**:`[label="Bookmarks Toolbar"]` のように、表示名(言語ごとに違う)で要素を選ぶルールは、日本語版では当たらない。英語版で確かめる。`bookmark_icons_colorized.css` の `#editBMPanel_folderMenuList[label=…] .menulist-icon` は、2026-12-05 に英語版 150 で確かめたところ、`.menulist-icon` がメニューリストのシャドウ DOM の中(`image[part=icon]`)に移っていて、どの言語でも当たっていなかった。
- **カスタムプロパティに入れた相対 url()**:`--foo: url("../../image/x.png")` の相対パスは、`var(--foo)` を使う側のシート(Firefox 自身の CSS、`chrome://global/…`)を基準に解決される。CSS の文法としては正しく、機械チェックでも Chromium の構文チェックでも分からない。143 の `--menuitem-icon` で、アイコンが逆に消えた(`menuicon_content.py` で `content` に置き換えた)。CCSS の画像を指す値は、変数ではなく、使う要素に直接書く。

## 5. 事後検証

一通り終えたら、外部の報告と突き合わせて、見落としがないかを確かめる。

- 本家の Discussions(Aris-t2/CustomCSSforFx#795 など)、Issues(141 以降の不具合報告、open と closed の両方)
- r/FirefoxCSS などの報告
- 見落としがあれば、原因を手順の穴として、この手順書に足す。

## 付録:ツール一覧

| ツール | 用途 |
| --- | --- |
| `fetch-trees.sh` | Firefox のソースを版ごとに取得 |
| `check-step.sh` | 1 段ぶんをまとめて実行 |
| `check-release.sh` | 正式版の既定に解決して比較 |
| `check-pref.sh` | 台帳の pref 一つを有効・無効にして比較 |
| `check.sh` | 2 つのツリーの比較(識別子・変数・属性・非表示・レイアウト) |
| `prefdiff.py` / `prefdiff_parse.py` | firefox.js の既定値の変化。`#if` の条件は、正式版(`NIGHTLY_BUILD`・`EARLY_BETA_OR_EARLIER` が無い)と Nightly で評価する(否定・`&&`・`||` も)。プラットフォームや機能の記号(`XP_WIN`・`MOZ_WIDGET_GTK`・`MOZ_DEV_EDITION` など)は、その pref の分岐に出てくるものの真・偽の組み合わせをすべて試し、どの組み合わせでも同じ値になるときだけ既定値とする。値が分かれる pref(例:`#ifdef XP_WIN` で true、それ以外で false)は既定値を決めず、未解決として扱う(`prefdiff.py` は `(unresolved)`、`prefledger.py` は unresolved と出し、`pref_resolve.py --release` は解決しない。2026-12-05 のレビューまでは、後に書かれた分岐の値になっていた。142〜145 の `browser.theme.native-theme` は GTK だけ true で、それまでは false と読んでいた)。解釈できない条件の下の行は、その条件を読む必要があった版で「効くかもしれない」と扱い、その pref は未解決になる。ただし、後ろに必ず効く行(`#if` の外の `pref(...)` など)があれば、その値で決まる(2026-12-05 のレビューまでは、後ろの行があっても未解決のままだった)。もう片方の版で、その条件を読まずに決まった値は残す(先の分岐で決まった版は、後ろの解釈できない `#elif` を読まない)。`prefdiff.py` の Nightly の欄は、正式版の状態(値か未解決か)が変わらなかった pref だけを出す(2026-12-04 のレビューまでは、`NIGHTLY_BUILD` が条件に出てくるだけで Nightly 向けと見なし、`#if !defined(NIGHTLY_BUILD)` を逆に読んでいた) |
| `prefledger.py` | 台帳の pref の段階と候補 |
| `prefscope.py` | pref が切り替える部分と、当たっている CCSS。`@media` の条件は `mediaq.py` で pref を真・偽にして評価し(入れ子の `@media` は外側の条件と「かつ」でつないで評価する。セレクターは、宣言がある場所に外側のスタイルルールを引き継いで決め(CSS の入れ子。`#nav-bar { @media -moz-pref(...) { display: block } }` は on 側の `#nav-bar`)、宣言のないルールは数えない。`:is()`・`:where()`・`:not()`・`:has()` などの引数のセレクターも数える)、on だけ・off だけ・どちらでも(ほかの条件しだい)に分ける。ほかの条件にも左右されるブロックは、その条件を一覧に出す(旧 UI のルールを片付ける前に読む)。2026-12-05 のレビューで、`not ((prefers-contrast) or -moz-pref(...))` を on 側に入れていたことが分かって直した |
| `pref_resolve.py` / `mediaq.py` | CSS の `-moz-pref()` 分岐を解決したツリーを作る。`-moz-pref()` の名前は `mediaq.pref_names` で拾う(括弧の中の空白・一重引用符も認める。`prefledger.py`・`prefscope.py` も同じ)。出力先を先に消すので、入力と同じ・入力を含む・入力の中にある出力先は(実パスで比べて)断る。条件のうち pref の部分だけを値に置き換えて簡単にし、ほかの条件(`-moz-platform` など)は残す(`mediaq.py`。2026-12-04 までは pref だけで `@media` のブロック全体を残すか消すかを決めていて、`-moz-pref("sidebar.revamp") or (not (-moz-platform: linux))` のように別の条件で効くブロックまで消していた) |
| `jshiddencheck.py` | JS が隠す要素 |
| `hiddencheck.py` / `propdiff.py` | Firefox 自身の CSS による非表示、レイアウトの変化 |
| `uidiff.py` / `kindcheck.py` / `vardefcheck.py` / `varusecheck.py` / `attrcheck.py` / `vardiff.py` | 識別子・変数・属性のチェック |
| `cssdiff.py` | 書式の違いを除いた CSS の差分 |
| `refcheck.py` | CCSS の `@import`・`url()` のうち、指すファイルが無いもの(コメントで無効にした選択肢も見る。`check-step.sh` が `refcheck.txt` に書き、`triage.py` が `refs` として仕分けに入れる) |
| `triage.py` | 機械チェックの全項目に、メモで扱いを決めたかを確かめる(`--template` で表のひな形) |
| `onlyin.py` | 台帳の pref ごとの比較(on→on・off→off・off→on)にだけ出る項目を `pref/<名前>/only-{on,off,off-to-on}.txt` に抜き出す。項目は、行頭か 2 スペース字下げの行(セレクター・変数)と、その下の 3 スペース以上字下げした行のまとまりで比べ、正式版の比較に同じまとまりが無ければまとまりごと出す(2026-12-05 のレビューで、正式版にも同じセレクターがあると増えた詳細行だけが残り、`triage.py` が拾えないことが分かって直した。off→off もこのとき足した)。変数の差分 `pref/<名前>/{on,off,off-to-on}-vardiff.txt` は、`triage.py` が `release-vardiff.txt` と違う項目を `pref:<名前>:<on|off|off-to-on>-vardiff` として拾う。JS が隠す要素 `pref/<名前>/jshidden.txt` も、正式版の `jshidden.txt` に無い行を `pref:<名前>:jshidden` として拾う。2026-12-05 のレビューで、Nightly で有効な pref が隠すボタンが仕分け表に入らないことが分かって足した) |
| `syntaxcheck.js` | 変えたファイルのルール数を Chromium で比べる |
| `visual/shoot.py` / `visual/compare.py` | 設定の組み合わせごとに Firefox の画面を撮り、2 組を比べる(3.5.1。Windows の VM で使う。Pillow が要る) |
| `visual/styleprobe.py` | CCSS が使う id・クラスの要素の有無・表示・計算済みのレイアウトの値を実機で記録し、2 つを比べる(3.5.3。Windows の VM で使う) |
| `visual/scene.py` | 操作中・pref を切り替えたときの画面を個別に撮る(3.5.2。Windows の VM で使う。Pillow が要る) |
| `migrate_menuitem_icon.py` / `rename_vars.py` / `pinned_tabs_container.py` | 一括書き換え(`migrate_menuitem_icon.py` の出力は相対 url() で効かないので、続けて `menuicon_content.py` で置き換える) |
| `menuicon_content.py` | `--menuitem-icon` の宣言を `.menu-icon` の `content` のルールに置き換える(143) |
| `deadcheck.py` | CCSS のセレクタ・変数のうち、Firefox のソースのどこにも無いもの(棚卸し用) |
| `checklib.sh` | `check-*.sh` と `check.sh` が読み込む共通部分。途中のコマンドが失敗したら止めて 0 以外で終わる(`set -eo pipefail`)。渡されたツリーと CCSS のフォルダーを先に確かめる |

## 付録:静的なツールの既知の限界

1.1 のとおり、ここに書いたものは、実際の版で追従作業を誤らせることが分かるまで直さない。判定は実機(3.5.3、3.5.1)で行う。

- **カスケードの計算**:`cssdiff.py`・`propdiff.py` の「勝つ値」は、同じファイル・同じ条件・同じセレクター文字列の中で、後のものと `!important` だけで決める。詳細度、ファイルをまたいだ順序、`@layer` の優先順位、`:is()`・`:where()` の重み、`@scope` は計算しない(`@layer` と `@import` は並びの変化だけを出す)。
- **条件の評価**:`@supports`・`@container`・`-moz-platform` などの条件は、文字列のまま文脈として扱い、真偽は決めない。`-moz-pref()` だけを `pref_resolve.py` で解決する。
- **firefox.js の読み取り**:`#if` の条件で使える書き方は `defined`・`!`・`&&`・`||`・括弧・数字だけ。プラットフォームや機能で値が分かれる pref と、解釈できない条件の下の pref は未解決にする(後ろに必ず効く行があれば、その値で決める)。分岐に出てくる記号が 10 個を超える pref も未解決にする。`StaticPrefList.yaml` など、firefox.js 以外で決まる既定値は読まない。
- **JS**:`jshiddencheck.py`・`attrcheck.py` は決まった書き方だけを拾う。
- **変数の値**:`vardiff.py` は値の文字列を解決して比べるだけで、色として同じかどうかは見ない。

