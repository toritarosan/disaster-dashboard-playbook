# 災害支援情報ダッシュボードの作り方と終わらせ方

大きな災害のあと、市町村ごとの支援情報を1枚のWebページにまとめ、終えるまでの手順書です。

2026年の令和8年熊本地震で、次の2つを約5か月運用した経験をまとめました。どちらも生成AI（Claude Code）が公式情報を集め、GitHub Pagesで公開した非公式のページです。

- [宇城市版](https://toritarosan.github.io/uki-shien-dashboard/)（[リポジトリ](https://github.com/toritarosan/uki-shien-dashboard)）
- [八代市版](https://toritarosan.github.io/yatsushiro-shien-dashboard/)（[リポジトリ](https://github.com/toritarosan/yatsushiro-shien-dashboard)）

## いちばん大事な教訓

**被害の数字だけを毎日追っても、住民の役には立ちません。**

どちらの市でも毎日「変化なし」と記録していましたが、終了時に制度のページを読み直すと、申込みが終わった修理制度、2か月以上延びていた医療費の免除、変わっていた電話番号などが古いまま載っていました。詳しくは [`failures.md`](failures.md) の1番にあります。

## どこから読むか

| やりたいこと | 読むもの |
|---|---|
| いま災害が起きて、すぐ始めたい | [`playbook.md`](playbook.md) の「1. 最初の日」と [`templates/`](templates/) |
| 毎日の更新を自動にしたい | [`playbook.md`](playbook.md) の「2. 毎日と毎週」と [`templates/patrol-prompt.md`](templates/patrol-prompt.md) |
| 運用中で、間違いを減らしたい | [`failures.md`](failures.md) |
| そろそろ終わりにしたい | [`playbook.md`](playbook.md) の「4. 終わらせ方」 |

## ひな形

- [`templates/index.html`](templates/index.html) — 期限の残り日数を自動で表示する、1ファイルのページ
- [`templates/verify.py`](templates/verify.py) — 公開前の検査。**確認から7日を過ぎた項目があると止まります**
- [`templates/patrol-prompt.md`](templates/patrol-prompt.md) — AIに渡す巡回の指示文

ひな形は、2市の運用の反省を入れて新しく書いたものです。実際の災害ではまだ使っていません。

## 使うときの注意

- 非公式のページだとはっきり書き、行動の前に公式情報を確認するよう案内してください。
- 命に関わる避難情報は、自分のページで伝えようとせず、公式ページへ直接案内してください。
- AIは間違えます。公開した内容の責任は、公開した人にあります。

## ライセンス

文章は [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja)、`templates/` の中のファイルは [MIT](LICENSE) です。文章を使うときは「永鳥太郎『災害支援情報ダッシュボードの作り方と終わらせ方』」と、このリポジトリのURLを書いてください。
