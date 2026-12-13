<!-- 手順書の章。毎回読む核は ../agent-procedure.ja.md -->

## 5. 作業手順

### 5.1 静的チェックを実行する

```bash
tools/check-step.sh .work/trees/N .work/trees/N+1 current .work/out/firefox-N+1 analysis/pref-ledger.tsv
```

終了コードが 0 で、`wrote …` が表示され、出力先に `check-step.done` があることを確認します。実行開始時には `check-step.started` が作られ、前回の完了マーカーと、その回の出力先にある前回結果が取り除かれます。修正前後の結果を保存するには、別の出力先で実行します。各段の所要時間は出力先の `timing.txt` に出ます。`cssdiff.txt` と設定を解決した Firefox のツリーは、ツリーとツールが同じなら `.work/cache/` から再利用されます(`CCSS_NO_CACHE=1` で作り直す)。完走した実行は、その回で使わなかったキャッシュ(前の版のツリーや古いツールの組み合わせ)を消します。

| 調べること | 見る出力やツール |
| --- | --- |
| 正式版と Nightly の既定値の変化、JavaScript が隠す要素 | `prefdiff.py`、`jshiddencheck.py` |
| 識別子・属性・CSS 変数の定義や使用箇所、非表示・レイアウトの変化 | `release-checks.txt` |
| Firefox から参照する変数の値の変化 | `release-vardiff.txt`。特に `borrowed` の解決済みの値 |
| Firefox の CSS ルール、宣言の順序、読み込み順序の変化 | `cssdiff.txt`(索引は `cssdiff_index.py`) |
| 台帳の状態と設定ごとの影響 | `prefledger.txt`、`pref/<設定名>/`。有効同士、無効同士、無効 → 有効の差を確認 |
| CustomCSSforFx の画像や CSS への参照切れ | `refcheck.txt`。コメントで無効になっている選択肢も対象 |
| Firefox の画像や CSS(`chrome://`、`resource://`)への参照切れ | `python3 -I tools/visual/chromeurls.py --fx <N+1>-en`。N+1 の Firefox で各アドレスを開き、開けないものを出す。コメントの中も対象 |

#### Nova 無効の見た目と設定の確認

版ごとに最初に、N+1 のソースと Firefox で次を確かめ、作業メモに書きます。

- Nova 無効の CSS が残っているか:`browser/themes/shared/urlbar/view-proton.css` があり、`browser/themes` と `toolkit/themes` に `-moz-pref("browser.nova.enabled")` の分岐があること。`nova_classic.py` は、どちらもない木では止まる。
- `browser.nova.enabled` を `false` にできるか:N+1 の Firefox で `false` にして、Nova 無効の見た目になること(設定がロックされていないこと)。

なくなっていたときは、次のとおりにします。

- Nova 無効の CSS がない:`nova_classic.py` には、それが残っている最後の版の木を渡し、その版の値を使い続ける。N+1 で Nova の側に増えた規則は、`--report` の一覧と `cssdiff.txt` で見て、`nova_classic_appearance_extra.css` で扱う。
- 設定がロックされている:確認用の Firefox だけで、AutoConfig の `unlockPref("browser.nova.enabled")` でロックを外して Nova 無効と比べる。Nova 無効の見た目が Firefox から消えたときは、下の基準の記録と比べる。ロックを外した Firefox はソースを読む助けにだけ使い、撮影・`styleprobe.py`・`nova_scenes.js` には使わない。撮影は Nova の既定(Nova 有効)だけで、Nova 無効(B の Nova 無効)の撮影・記録は取らない。

#### Nova 無効の基準(Firefox 156)

「Nova 以前の見た目」の基準は、Nova が正式版で既定で無効だった最後の版、Firefox 156.0.1 の既定の見た目(`firefox-156-2026-12-08` を入れたもの)に固定します。新しい版の Nova 無効の見た目は、Firefox が変えることがあるので、基準にしません。

- 基準の記録は 3 か所に置く。文字のデータ(`styleprobe.py`、`nova_scenes.js`、`urlrows.py` の記録と `nova_classic.py` の出力)は `work` の `analysis/baseline/`、撮影の画像は画像だけのブランチ `baseline-images`、元の記録とソースの木は作業フォルダーの `baseline/`。作業フォルダーの記録は `baseline/nova-off-156/` に置く。中身は、156 のソースの木(`tree/156`)、撮影(`shots-en`、`shots-ja`)、`styleprobe.py` の記録(CustomCSSforFx あり `probe-ccss-off.json`、なし `probe-bare-off.json`)、`nova_scenes.js` の記録(横のタブ `nova-scenes-off-h.txt`、縦のタブ `nova-scenes-off-v.txt`)、`urlrows.py` の記録(`urlrows/`)。使った CustomCSSforFx のコミットは `ccss-rev.txt`。同じ形の Firefox 161.0.1 の Nova 無効の記録(`baseline/nova-off-161/`、`firefox-161-2026-12-11`)も残す。`baseline/` の記録と、156.0.1 と 161.0.1 の Firefox(`fx156`、`fx156-en`、`fx161`、`fx161-en`)は消さない。
- 版ごとに、N+1 の Nova 無効を基準と比べる。ソースは、`nova_classic.py` を基準の木と N+1 の木で同じように実行し、同じセレクターとプロパティで値が違う宣言を一覧にする。実機は、N+1 の Firefox で `styleprobe.py probe --pref browser.nova.enabled=false`(CustomCSSforFx ありとなし)、`nova_scenes.js`(`--pref browser.nova.enabled=false`、`--timeout 600`)を取り、基準の記録と `styleprobe.py compare --sizes`、`nova_scenes_compare.py` で比べる。Nova 無効の撮影(B の Nova 無効)も基準の撮影と比べる。`browser.nova.enabled` がロックされている版では、Nova 無効の代わりに Nova 有効(CustomCSSforFx あり)の記録と撮影を基準と比べる。ページの中身の違い(Firefox のページそのものの変化)と、156 にない新しい部品は除いて見る。
- `nova_scenes.js` は、オプションが値を決めていて差が隠れる部品を見るために、次の構成でも N+1 で取り、基準の `nova-scenes-off-bare-*.txt`、`nova-scenes-off-title.txt` と比べる:`scene.py run --disable-all`(オプションをすべて切る)で横のタブ、縦のタブ 2 通り、タイトルバーあり(`--pref browser.tabs.inTitlebar=0`)、コンパクト(`--pref browser.uidensity=1`)、既定のオプションでタイトルバーあり。差は `rect`・`width`・`height` を除いて変わった値ごとにまとめ、帯の端、高さ、余白から先に見る。
- `nova_scenes.js` の届かない文書は別のスクリプトで記録して比べる。設定のページと設定から開く小窓は `tools/visual/dialog_scan.js`(`scene.py run --js`)、PDF ビューアは `tools/visual/pdf_scan.js`(PDF を選んだタブで開いてから `scene.py run --content-js`)。基準の版の Firefox(`fx156-en` と `ccss-rev.txt` のコミット)と N+1 で取り、`nova_scenes_compare.py` で比べる。PDF ビューアは N+1 で `--pref pdfjs.enableNova=false` の記録も取り、基準との差のうちこの記録にもあるものは pdf.js 自体の変化として記録し、ないものを直す。`pdf_scan.js` はツールのボタン・小さな面・欄を一つずつ(`pdf-all`)と、焦点を当てた状態(`pdf-focus`)も記録する。
- ホバー・焦点・押した状態・無効の見た目、`::before` と `::after`、要素の並べ方は、`python3 -I tools/visual/beaten_scan.py --script control_scan.js --fx <版> --rev <コミット> --out <ファイル>` で取り、`tools/visual/control_compare.py <基準> <N+1>` で比べる。1 回で、ブラウザーの窓、別ウィンドウ(履歴、ブックマークの編集、ページの情報、ピクチャーインピクチャー、画面共有の表示、データの取り込みなど。`--only separate` でここだけ)、ブラウザーの画面の中に出るダイアログ(`--only inside`)、印刷(`--only print`)、about: のページ、設定から開く小窓(ほかの部品のものを含む)、`--pdf <PDF>` の PDF ビューア、プライベートウィンドウのページの全要素を見る。基準の版と N+1 で、明るい配色と暗い配色(`--dark`)、窓は縦のタブ(`--only window --vertical`)とオプションなし(`--only window --disable-all`)でも取る。「not compared」「FAILED」と出た部分は取り直す。縦のタブの実行のあとは、確認用プロファイルを `scene.py reset` で作り直す。プライベートウィンドウのページは画像でも基準と比べる。
- `nova_classic_*` の規則が Firefox のより詳細な規則に勝っている所は、`python3 -I tools/visual/beaten_scan.py --fx <N+1> --rev <コミット> --out <ファイル> --pdf <PDF>` で一覧にし、156 の値を意図して書いた行(`pxkeep.py`、`syscolors.py`、`extra`)のほかを直す。
- 別ウィンドウ(履歴、ページの情報、Firefox について など)とプライベートウィンドウの枠・文字・背景の色は `tools/visual/window_scan.js`(明るいテーマと暗いテーマ)、サイドバーの各パネル(ブックマーク、履歴、同期タブ、カスタマイズ、パスワード、拡張機能)の位置・大きさ・色は `tools/visual/sidebar_scan.js`(明るい配色と、`--pref ui.systemUsesDarkTheme=1` の暗い配色)、表示密度(標準・コンパクト・タッチ)ごとの大きさと無効なボタンの色・薄さは `tools/visual/state_scan.js`(横のタブ、折りたたんだ縦のタブ、展開した縦のタブの 3 通り)で取り、`python3 -I tools/visual/scan_compare.py <基準> <N+1>` で比べる。基準の記録は `window-scan-off.txt`、`state-scan-off-h.txt`、`-v.txt`、`-ve.txt`。比べる前に両方の版の確認用プロファイルを `scene.py reset` で作り直し、テーマと設定をそろえる。
- 場面で開かないパネルや隠れた部品は `tools/visual/document_scan.js`(`scene.py run --js`、`--timeout 600`。ウィンドウの全要素の計算済みスタイル、明るいテーマと暗いテーマ)で取り、`scan_compare.py` で基準の `document-scan-off-h.txt.gz`、`-v.txt.gz`(`--pref sidebar.verticalTabs=true --pref sidebar.revamp=true`)、`-compact.txt.gz`(`--pref browser.uidensity=1`)と比べる。オプションをすべて切った構成(`--disable-all` を足す)も、同じ 3 通りを `-none.txt.gz`、`-none-v.txt.gz`、`-none-compact.txt.gz` と比べる(既定のオプションが値を決める場所の差は、ここにしか出ない)。`nova_classic.py` の出力か `nova_classic_appearance_extra.css` を変えたときも取り直す。差は変わった値ごとに出るので、マークアップの変化と新しい部品のほかは、当たっている規則を `InspectorUtils.getMatchingCSSRules()` で調べて直す。
- 縦のタブの一覧があふれたときの端の影は、タブを 40 枚ほど足して `#tabbrowser-arrowscrollbox` の Shadow DOM の `spacer` と `scrollbox` の値を、横のタブと縦のタブで比べる。
- 基準から変わった値は、項目ごとに 156 の値に戻すかを依頼者に聞く。戻すものは、`nova_classic_appearance_extra.css` または該当するモジュールに 156 の値で書く。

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

CSS は `cssdiff.txt`、マークアップはソースの差分を読みます。`cssdiff.txt` は全体を読まず、先に `python3 -I tools/cssdiff_index.py <出力先>/cssdiff.txt current` の索引を読みます。CustomCSSforFx と同じ名前を含むファイルは、索引の行範囲を `sed -n` で読むか、ファイル名の一部を引数に足して共通の名前と使っているモジュールを出します。共通の名前を含まないファイルは、ファイル名と増減の数で、CustomCSSforFx が扱う UI に関係するかを判断し、関係するものだけを読みます。識別子が残っていても、親子関係、タグ名、擬似要素、JavaScript が生成する部品が変わることがあります。

- ブラウザの CSS は `browser/themes/shared/` のツールバー、タブ、アドレスバー、サイドバー、メニュー、パネルを確認する。
- 共通の CSS は `toolkit/themes/shared/` のメニュー、ポップアップ、共通ルール、デザインシステムの変数を確認する。
- マークアップは `navigator-toolbox.inc.xhtml` と `browser.xhtml` 周辺を確認する。新 UI が有効になるバージョンでは、`prefscope.txt` が挙げるファイルと該当する JavaScript の分岐も読む。
- `python3 -I tools/remtokens.py .work/trees/<前の版> .work/trees/<新しい版>` で、px の値が rem のトークン(`--space-*` など)に置き換わった宣言を出す。ブラウザーのウィンドウは文字が 12px なので、値が同じ名前のままでも 2px → 1.5px のように小さくなる。一覧の宣言はすべて、既定の構成で見える部品か、Nova 有効だけの規則か、Shadow DOM の中かを仕分け、見える部品は Firefox で 1 つ前の版と寸法を比べる。
- `python3 -I tools/tokendiff.py .work/trees/<前の版> .work/trees/<新しい版>` で、デザイントークン(`tokens-*.css` と、部品ごとのトークンのファイル `*.tokens.css`)の値が変わったものを出す。変わったトークンは、Nova 無効の規則が使うか(Nova だけの規則やスクリプトが Nova のときだけ使うものは見た目を変えない)も調べる。Nova の分岐の外で変わったトークンは Nova 無効でも見た目を変え、Nova のモジュールでは戻らない。一つずつ、どの部品のどの性質に使われるかを調べ、既定の構成で見えるものは Firefox で 1 つ前の版と色や寸法を比べる。
