# AGENTS.md

このリポジトリは [CustomCSSforFx](https://github.com/Aris-t2/CustomCSSforFx) の非公式な個人用 fork で、本家の終了後も CSS を新しい Firefox に追随させ続けることが目的です。このファイルは、この `work` ブランチを渡された AI エージェント(Claude Code など)向けの説明です。

## ブランチ

- `master`:CSS 本体だけ。利用者が使うのはこちら。段ごとのタグ `firefox-<版>-<日付>`(例:`firefox-141-2026-12-03`)は master に打つ。タグ名は「その日に、その Firefox の版に対応させた状態」を表す。日付はタグを打った日(UTC、`YYYY-MM-DD`)。同じ版を直し直したら、新しい日付で別のタグを打つ。
- `work`(このブランチ):master から分かれたブランチ。CSS 一式に加えて、手順書・ツール・解析メモを持つ。作業はすべてここで行う。

`work` を `master` に丸ごとマージしてはいけません。master に入れるのは CSS の修正コミットだけで、cherry-pick で入れます(手順書 3.7)。

## 構成

| 場所 | 中身 |
| --- | --- |
| `current/` | 対象のモジュール。修正するのはここ |
| `docs/agent-procedure.ja.md` | 手順書。**作業の前に必ず全部読む** |
| `tools/` | チェック用・一括書き換え用のスクリプト(一覧は手順書の付録) |
| `notes/pref-ledger.tsv` | pref の台帳(段ごとに状態を確かめる、UI 切り替えの pref) |
| `notes/` | 段ごとのメモ `firefox-NNN.ja.md` と生データ `raw/firefox-NNN/` |
| `.work/`(git 管理外) | Firefox のソースと、チェックの出力 |

## よくある頼まれごと

**「Firefox N+1 に追随させて」**(1 段ぶん。直前のタグが `firefox-N-<日付>`)

1. `docs/agent-procedure.ja.md` を読む。
2. `tools/fetch-trees.sh .work N N+1`
3. `tools/check-step.sh .work/trees/N .work/trees/N+1 current .work/out/firefox-N+1 notes/pref-ledger.tsv`
4. 出力を読み、台帳を更新し(3.2)、差分を読み(3.3)、CSS を直す(3.4)。
5. 確かめて(3.5。互換性は実機の計算済みスタイルと画面の比較で判定する。1.1)、`notes/firefox-N+1.ja.md` を書き(3.6)、コミットを分けて master に cherry-pick し、タグ `firefox-N+1-<日付>` を打つ(3.7)。
6. 結論、パッチの一覧、判断が要るもの、実機で確かめてほしいことを報告する。

複数の版を頼まれたときも、1 段ずつこの順に進める。段を飛ばさない。

## 必要なもの

- `git`、`bash`、`python3`(標準ライブラリだけ)
- `node` と `playwright`(Chromium 込み):`tools/syntaxcheck.js` だけが使う。リポジトリには `node_modules/` を置かないので、グローバルに入れて `NODE_PATH` を通すか、`.work/` に入れる
- 画面の確認(Windows の VM、`tools/visual/`)だけは、Python に Pillow を入れる(`python -m pip install pillow`)
- ネットワーク:`fetch-trees.sh` が `github.com/mozilla-firefox/firefox` からタグを取得する。1 版約 3,300〜4,900 ファイル

コマンドはリポジトリの最上位で実行する。Python のツールは `python3 -I tools/<名前>.py …` で呼ぶ(`check-step.sh` などの中でもそうしている)。

## 決まりごと

- **push、タグの push、PR の作成、GitHub 上のブランチ作成は、はっきり頼まれたときだけ行う。** 頼まれていなければ、ローカルのコミットまでで止めて報告する。
- 本家(`Aris-t2/CustomCSSforFx`)には何も送らない(Issue・PR・コメントを含む)。
- 本家の Issue・Discussion は `Aris-t2/CustomCSSforFx#NNN` と書く。`#NNN` だけだと、GitHub がこの fork の Issue へのリンクにしてしまう(リリース本文・コミットメッセージで特に)。
- 基準は「既定の設定のまま使う人」。about:config で旧い値に戻せば動く、は直ったことにしない。
- 新しい UI 向けのルールは足す形で書き、旧 UI 向けのルールは旧 UI のコードが消えた段で片付ける。
- 値のない属性は `[attr]` で書き、`[attr="true"]` は使わない。変数の改名は `var(--新, var(--旧))` で旧名を残す。
- 一括の書き換えはスクリプトで行い、スクリプトは `tools/` に残す。ツールは Python(または bash)で書き、PowerShell のスクリプトは作らない。
- CSS の修正コミットに、CSS 以外のファイルを混ぜない。
- 実機(Firefox)での確認は、Windows の VM で Firefox を動かせるときは自分で行い、結果を「確認済み」としてメモに書く(手順書 3.5・3.6。2026-12-04 からの決まり)。VM が使えないときだけ、見た目の値(高さ・余白など)を変えるときは推測であることを書き、実機で確かめてほしい項目としてメモに残す。値を作り直す必要があって決められないものは、パッチにせず「判断が要るもの」として報告する。
- 手順の穴に気づいたら(見落としが後から見つかった、ツールが拾えなかったなど)、手順書の 4 節かツールを直す。
- やりとりとメモは日本語。コミットメッセージは英語。
