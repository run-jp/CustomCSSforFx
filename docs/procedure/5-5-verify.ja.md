<!-- 手順書の章。毎回読む核は ../agent-procedure.ja.md -->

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

#### 状態によってだけ出る項目

- 撮影用のプロファイルは、`%APPDATA%\Mozilla\Firefox\profiles.ini` に版ごとの名前で登録してから使います。登録していないプロファイルでは、普通の起動で出る項目(アプリメニューやアカウントのパネルのプロファイルの項目など)が出ません。一つのプロファイルを複数の版で使いません(新しい版で使ったプロファイルは古い版で開けず、`vislib.py` は起動しないで止まります)。登録したものは作業フォルダーに記録し、消せるようにします。
- アプリメニューの全画面を `visual/menu_sweep.py` で、修正後のコミットについて英語版と日本語版の両方で調べ、`out of line: 0` を確かめます。隠れている項目もすべて表示させ、`appbutton_popup_icons` の有無で文字の位置を比べるツールです。アカウントのパネルの項目は、テスト用のアカウントでサインインしたプロファイルで調べます。
- アイコンを足したら `python3 -I tools/colorized_pair_check.py` を実行し、アイコンのモジュールにあって `_colorized` のモジュールにない id を確かめます。一覧に残すのは、色を付けない理由がある id(パネルの入れ物など)だけです。
- 撮影用の設定(`tools/visual/user.js`)で止めている画面(通知の帯、更新のお知らせなど)は、その画面に当たる規則を変えたとき、または版の差分がその画面に及ぶときに、表示させて CustomCSSforFx のある・なしで比べます。
