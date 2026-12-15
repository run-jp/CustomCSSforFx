<!-- 手順書の章。毎回読む核は ../agent-procedure.ja.md -->

#### 5.5.2 操作や設定を切り替えた状態の確認

`tools/visual/scene.py` では、タブのドラッグ（`tabdrag`、複数選択は `--multi`）、タブ列（`tabs`）、テーマ（`theme`、`hdrtheme`）、新 UI（`newui`）、アドレスバー候補のメニュー（`urlbarmenu`）、ページ内検索（`findbar`）、アドオン（`addons`）、スクリーンショットの画面（`screenshots`。範囲を選ぶ前、選んだ範囲の大きさとボタンの列、「ページ全体/表示範囲」のパネル、プレビュー）、ブックマークの編集パネル（`bmpanel`。Ctrl+D のパネルの画像と中身の余白、保存ボタンの色）、チェックボックスとラジオボタン（`checkboxes`。オフ・オン・中間・無効・キーボードのフォーカス・ポインタを載せた状態・押した状態を、設定画面と窓のそれぞれで HTML と XUL の両方について、Firefox 自身の描画で等倍と 6 倍に。暗い色は `--pref ui.systemUsesDarkTheme=1`）を撮影できます。`run` で撮影前に任意のブラウザ UI 用 JavaScript を実行でき、`compose` で撮影結果を並べられます。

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

実機確認を終えたら、記録（5.6）に進む前に [外部の報告と照合](7-external.ja.md) します。照合で見つかった対象の不具合は、5.4 に戻って修正し、この節の確認をやり直してから先に進みます。
