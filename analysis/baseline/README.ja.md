# Nova 無効の基準の記録

「Nova 以前の見た目」の基準(手順書 5.1)の記録のうち、文字のデータです。撮影の画像はブランチ `baseline-images`、Firefox のソースの木と元の記録は作業フォルダーの `baseline/` にあります。

| フォルダー | Firefox | CustomCSSforFx | 設定 |
| --- | --- | --- | --- |
| `nova-off-156`(基準) | 156.0.1 | `firefox-156-2026-12-08`(`da5ca49`) | `browser.nova.enabled=false`(156 の正式版の既定) |
| `nova-off-161` | 161.0.1 | `firefox-161-2026-12-11`(`51061bb`) | `browser.nova.enabled=false` |

- `probe-ccss-off.json`、`probe-bare-off.json`:`styleprobe.py probe`(既定の構成。CustomCSSforFx ありとなし)。
- `nova-scenes-off-h.txt`、`nova-scenes-off-v.txt`、`nova-scenes-off-ve.txt`:`nova_scenes.js`(横のタブ、折りたたんだ縦のタブ、展開した縦のタブ)。
- `nova-scenes-off-bare-h.txt`、`-bare-v.txt`、`-bare-ve.txt`、`-bare-title.txt`、`-bare-compact.txt`:オプションをすべて切った構成(`--disable-all`)の `nova_scenes.js`(横のタブ、折りたたんだ縦のタブ、展開した縦のタブ、タイトルバーあり、コンパクト)。`nova-scenes-off-title.txt`:既定のオプションでタイトルバーあり。`nova-off-156` だけにある。
- `window-scan-off.txt`:`window_scan.js`(別ウィンドウとプライベートウィンドウ、明るいテーマと暗いテーマ)。
- `sidebar-scan-off-light.txt`、`sidebar-scan-off-dark.txt`:`sidebar_scan.js`(サイドバーの各パネルの見出しと中身の位置・大きさ・色。明るい配色と暗い配色)。
- `state-scan-off-h.txt`、`state-scan-off-v.txt`、`state-scan-off-ve.txt`:`state_scan.js`(表示密度ごとの大きさ、無効なボタン。横、折りたたんだ縦、展開した縦のタブ)。
- `document-scan-off-h.txt.gz`、`document-scan-off-v.txt.gz`、`document-scan-off-compact.txt.gz`、オプションをすべて切った(`--disable-all`)`document-scan-off-none.txt.gz`、`-none-v.txt.gz`、`-none-compact.txt.gz`:`document_scan.js`(閉じたパネルや隠れた部品も含む、ウィンドウの全要素の計算済みスタイル。明るいテーマと暗いテーマ。横のタブ、折りたたんだ縦のタブ、横のタブでコンパクト)。`nova-off-156` だけにある。
- `urlrows-off.json`:`urlrows.py --nova false`。
- `nova-classic-values/`:`nova_classic.py` を 156 と 161.0.1 のソースの木で実行した出力(`chrome`、`content`)と `--report`。
- 記録の中のプロフィールの場所(`file:///…/profiles/<名前>/`)は `file:///<profile>/` に置き換えてある。新しい記録と比べるときは、同じように置き換えてから比べる。
- ソースの木はリポジトリに入れない。156 は Firefox 156 のソース、161 は `FIREFOX_161_0_1_RELEASE`(`tools/fetch-trees.sh` で取り直せる)。
