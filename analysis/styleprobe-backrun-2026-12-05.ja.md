# styleprobe の遡り実行(Firefox 140 → 150)

2026-12-05 / Windows 11 実機、en-US の Firefox 140〜150、default ケース

## 結論

- **作業メモに無い回帰が 1 つ見つかり、直した。** buttons ケース(`custom_backforward_connected_to_location_bar.css`)で、Fx148 から戻るボタンの丸が大きくなり、ナビゲーションツールバーが 83px から 89px に伸びていた。
- それ以外の差はすべて、各版の作業メモに記録済みか、見た目に影響しないものだった。

## やり方

1. 各版の Firefox で、その版の対応タグの CSS(own)と一つ前の版のタグの CSS(prev)を styleprobe で測った(140〜150 の own 11 本、141〜150 の prev 10 本、150 の master 1 本、計 22 本)。
2. 版をまたぐ比較(A→B:Firefox だけが変わる)と、同じ版での CSS の比較(B→C:CSS だけが変わる)を `compare.py` で行った。144 の段は CSS の変更が無いので B→C は無し。
3. 150 のタグと今の master を比べた。
4. 出た差を各版の作業メモと照らし、記録に無いものを撮影で確かめた。

## 記録済みだった差

| 版 | 差 | 記録 |
| --- | --- | --- |
| 141 | タイトルバーのボタン | `firefox-141.ja.md` |
| 143 | `#urlbar-background` | `firefox-143.ja.md` |
| 147 | `moz-urlbar`、移動ボタン | `firefox-147.ja.md` |
| 148 | 新しいサイドバー(Nimbus) | `firefox-148.ja.md` |

## 記録に無かったが影響しない差

- 150:`#navigator-toolbox` の `position` が relative から static になった。tabs-below、sidebar-bars の各ケースを撮影し、大きさや位置が変わらないことを確かめた。
- 148:画像の `overflow` が `clip` になった。tabs-photon、buttons の各ケースで大きさが変わらないことを確かめた。
- `.textbox-input` の差は about:addons の CSS でだけ使われる。
- 150 のタグ → master:消したオプションの識別子が無くなっただけ。

## 直した回帰:Sidebars ボタンの後の戻るボタン

- **原因**:Fx148 から、ナビゲーションツールバーの先頭に Sidebars ボタン(`#sidebar-button`)が既定で置かれる。`browser-shared.css` は先頭のボタンにだけツールバーの開始側の余白(`--toolbar-start-end-padding`)を付けるので、2 番目になった戻るボタンはこの余白を失う。このモジュールは戻るボタンのアイコンを `width: 100%` にしているため、余白が無くなった分だけ丸が広がり、高さも 47px から 53px に増えた。
- **直し**:`#sidebar-button:first-child + #back-button` に、先頭のときと同じ開始側の余白を付けた。Sidebars ボタンが無い構成や、別の場所にある構成には当たらない。
- **確認**(Fx150):ナビゲーションツールバー 83px、戻るボタンのアイコン 47px、余白 8px で、147 と同じ。default、buttons、urlbar、winclassic、my-local-setup の 5 ケースを直しの前後で撮り比べ、差は buttons だけだった。147 と直した後の 150 のツールバーの画像は同じ高さ(149px)で、残る差は Sidebars ボタンがあることによる。
- 次の対応タグに入れる(リリースは作らない)。
