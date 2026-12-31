![4大クラウド 通信料金 比較](./_docs/thumbnail/repo.drawio.png)

# 4大クラウドの通信料金比較

AWS、Azure、GCP、OCIの通信料金を、同じ条件で試算するための単価データとプログラムです。Qiitaの記事で使った図とグラフも置いています。

- 試算編：[AWS・Azure・GCP・OCIの通信料金を構成別に試算してみた（Qiita）](https://qiita.com/tyskJ/items/ffefdc0da98c8eee96d0)
- 早見表編：[AWS・Azure・GCP・OCIの通信料金 早見表（Qiita）](https://qiita.com/tyskJ/items/f401864e7929f78beccf)

![マルチAZの業務システムの月額](./_docs/images/business.png)

## 中身

| ファイル | 内容 |
|---|---|
| `prices.csv` | 4社の単価、無料枠、出典のURL、確認日 |
| `_docs/scripts/calc.py` | 構成ごとの月額を計算する |
| `_docs/scripts/charts.py` | 計算結果からグラフを作る（`calc.py`から呼ばれる） |
| `_docs/images/` | グラフと構成図 |
| `_docs/thumbnail/` | サムネイル |

`.drawio.png`は、[draw.io](https://www.drawio.com/)で開くと編集できます。

## 使い方

コマンドは、このリポジトリの一番上のフォルダで実行します。

Python 3とmatplotlib、日本語フォント（ヒラギノ、Noto Sans CJK JP、游ゴシック、IPAexゴシックのどれか）が必要です。

```sh
python3 -m venv .venv
.venv/bin/pip install matplotlib
.venv/bin/python _docs/scripts/calc.py
```

月額と内訳が画面に表示され、`_docs/images/`のグラフが上書きされます。単価を変えるときは`prices.csv`を直してください。構成図とサムネイルは作り直されません。

金額だけ見たいときは、matplotlibなしで動きます。

```sh
PYTHONPATH=_docs/scripts python3 -c "import calc; calc.report()"
```

## 試算の条件

- 2026年12月時点の定価、米ドル、税抜
- 東京リージョン（Azureは東日本）。リージョン間は大阪（Azureは西日本）宛
- 1か月は730時間、1TBは1,024GBとし、GBとGiBは区別しない
- 契約割引と期間限定の無料枠は除き、常に使える無料枠は含める
- オンプレ接続＋DRのAzureのリージョン間は、グローバルVNet Peeringの料金（送信側と受信側で各0.09ドル）で計算
- GCPはPremium Tier
- GCPのCDN配信には、キャッシュに当たらなかった分のロードバランサー処理料（50TBで約31ドル）を含めていない
- OCIのCDNは公式情報で確認できなかったため、直接配信の料金で代用

料金は変わります。見積もりに使う前に、`prices.csv`にある出典で最新の値を確かめてください。

## ライセンス

[MIT License](./LICENSE)です。ただし、図に含まれる各社のロゴ、アイコン、サービス名は対象外で、権利はそれぞれの会社にあります。このリポジトリは、各社の公式のものでも、各社の承認を受けたものでもありません。
