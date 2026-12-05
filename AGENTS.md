# CustomCSSforFx の作業ガイド

このリポジトリは [CustomCSSforFx](https://github.com/Aris-t2/CustomCSSforFx) の非公式な個人用 fork です。Firefox の更新に合わせて CSS を保守します。

作業を始める前に [Firefox 対応の AI 向け手順書](docs/agent-procedure.ja.md) を通読してください。実行コマンド、実機での確認範囲、作業の完了条件は手順書にまとめています。

## ブランチとファイル

| 場所 | 用途 |
| --- | --- |
| `work` | 解析、修正、検証、記録を行う作業ブランチ |
| `master` | 利用者向けの配布ブランチ。検証を終えた CSS の修正コミットだけを cherry-pick する |
| `current/` | 保守する CSS モジュール一式 |
| `tools/` | 解析、検証、一括書き換え用のスクリプト |
| `analysis/pref-ledger.tsv` | Firefox の UI を切り替える設定の台帳 |
| `analysis/` | バージョンごとの作業メモと静的チェックの生データ |
| `.work/` | Firefox のソースと解析時の出力。Git の管理外 |

## Firefox を更新するとき

1. 前回の対応タグを基準に、Firefox のメジャーバージョンを一つずつ進める。
2. 静的チェックとソースの差分を読み、影響を調べて必要な CSS を修正する。Firefox の既定設定を基準にする。
3. Windows 11 実機の Firefox で、同梱の既定構成、代表構成、影響を受ける構成や操作を確認する。
4. 静的チェックと実機確認の結果をメモに残す。手順書の [完了条件](docs/agent-procedure.ja.md#3-完了条件) をすべて満たしたら、CSS のコミットを `master` に cherry-pick し、対応タグを付ける。実機で必要な確認ができないときは、`work` で作業内容と未確認項目を記録し、`master` への反映とタグ付けを保留する。

## 作業上のルール

- CSS の修正は `current/` に限定し、CSS だけのコミットにまとめる。`work` 全体の `master` へのマージは禁止する。
- 新しい UI に対応するときは、その UI に当たるルールを追加する。旧 UI のルールを整理するのは、Firefox から旧 UI の実装が消えたことを確認してから。
- 値のない属性は `[attr]` で指定する。変数名が変わったら `var(--新しい名前, var(--古い名前))` などで互換性を保つ。
- 一括書き換えはスクリプトで行い、`tools/` に残す。スクリプトは Python または Bash で書く。Python ツールはリポジトリのルートから `python3 -I tools/ツール名.py` の形式で呼ぶ。
- 手順やツールの抜けに気づいたら、再現した条件を作業メモに残し、手順書またはツールに反映する。
- コミットメッセージは英語。やりとりと作業メモは日本語。

## 公開操作

- 対応タグ `firefox-<バージョン>-<日付>` は `master` に付ける。日付は UTC の `YYYY-MM-DD` を使う。
- push、タグの push、PR や GitHub 上のブランチの作成、リリースの作成・公開は、明示的な依頼がある場合に限る。
- `Aris-t2/CustomCSSforFx` には Issue、PR、コメントを投稿しない。同リポジトリの Issue や Discussion を参照するときは `Aris-t2/CustomCSSforFx#NNN` と書く。
