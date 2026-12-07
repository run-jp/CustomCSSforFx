<!-- 手順書の章。毎回読む核は ../agent-procedure.ja.md -->

## 7. 外部の報告と照合する

作業の最初(調査のセッションで、A と B の撮影を待つ間)に、今回の Firefox バージョンで報告された表示崩れや動作の変化を調べ、崩れ探しの一覧に加えます。

- **GitHub** では、この fork（`run-jp/CustomCSSforFx`）の Discussions と、`Aris-t2/CustomCSSforFx` の Issues（未解決・クローズ済みの両方）と Discussions を確認します。対象バージョンや、変更のあったモジュール名・UI 部品名で探します。過去の照合例は `Aris-t2/CustomCSSforFx#795` です。
- **Reddit の `r/FirefoxCSS`** では、対象バージョンと `CustomCSSforFx` を組み合わせて検索します。関連する報告が見つかりにくい場合は、プロジェクト名を UI 部品名に置き換えます（例 `Firefox 150 tabs below`）。今回の修正や `current/` のモジュールに関係する投稿を読み、コメントにある再現条件や回避策も確認します。
  - Reddit は、内蔵のブラウザー、Claude in Chrome、curl のどれからも開けません。作業の最初に、依頼者に Windows 11 実機の Edge で `https://www.reddit.com/r/FirefoxCSS/search/?q=CustomCSSforFx&sort=new` を開いてもらい、画面を読み取りの許可で読みます。対象バージョンの公開から次のバージョンの公開までの投稿を選び、開く投稿とスクロールを依頼者に頼みます。関係のない投稿は題名だけで外します。
  - 投票、コメント、ログインはしません。撮影や測定で Firefox を動かす前に、Edge を最小化してもらいます。

関連する報告があれば、投稿の URL、対象バージョン、分かる範囲で設定と再現手順を作業メモに残します。Windows 11 実機で再現を試し、見落としていた不具合があれば修正します。再現しなかった場合や、条件がそろわず試せなかった場合も、その結果を記録します。繰り返し起きそうな見落としは、調べ方をこの手順書やツールに反映します。
