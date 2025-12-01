# 株価解析・自動売買プログラム

Python で実装した株価の解析と自動売買プログラムです。テクニカル分析、バックテスト、自動売買シミュレーションの機能を提供します。

## 特徴

- **株価データ取得**: Yahoo Finance API を使用してリアルタイムおよび過去の株価データを取得
- **テクニカル分析**: 移動平均線、RSI、MACD、ボリンジャーバンドなど主要な指標を計算
- **トレーディング戦略**: 複数の売買戦略を実装（移動平均クロス、RSI、MACD、複合戦略）
- **バックテスト**: 過去データで戦略のパフォーマンスを評価
- **自動売買エンジン**: シグナルに基づいた自動売買シミュレーション
- **パフォーマンス評価**: シャープレシオ、最大ドローダウンなどの指標を計算
- **可視化**: ポートフォリオ価値、ドローダウン、リターン分布のグラフ生成

## 必要要件

- Python 3.8 以上
- pip

## インストール

```bash
# リポジトリをクローン
git clone <repository-url>
cd chart-analysis

# 依存パッケージをインストール
pip install -r requirements.txt
```

## 使い方

### 1. 株価分析

特定の銘柄のテクニカル分析を実行します。

```bash
# 米国株（Apple）の分析
python main.py analyze AAPL --period 1y

# 日本株（トヨタ自動車）の分析
python main.py analyze 7203.T --period 6mo

# データを保存
python main.py analyze AAPL --period 1y --save
```

### 2. バックテスト

過去データで戦略のパフォーマンスを評価します。

```bash
# 複合戦略でバックテスト
python main.py backtest AAPL --strategy composite --period 2y

# レポートを生成
python main.py backtest AAPL --strategy composite --report

# 移動平均クロス戦略
python main.py backtest 7203.T --strategy ma_cross --capital 1000000

# RSI戦略
python main.py backtest AAPL --strategy rsi --period 1y
```

**利用可能な戦略:**
- `ma_cross`: 移動平均線クロス戦略
- `rsi`: RSI戦略（売られすぎ/買われすぎ）
- `macd`: MACD戦略
- `bollinger`: ボリンジャーバンド戦略
- `composite`: 複合戦略（複数の指標を組み合わせ）

### 3. 自動売買エンジン

シミュレーション環境で自動売買を実行します。

```bash
# 複合戦略で自動売買
python main.py trade AAPL --strategy composite --capital 1000000

# パラメータをカスタマイズ
python main.py trade AAPL \
  --strategy composite \
  --capital 1000000 \
  --position-size 0.3 \
  --stop-loss 0.05 \
  --take-profit 0.1 \
  --save
```

### 4. リアルタイムモニタリング

株価をリアルタイムで監視します。

```bash
# 60秒ごとに価格を更新
python main.py monitor AAPL --interval 60

# Ctrl+C で終了
```

## プロジェクト構成

```
chart-analysis/
├── main.py                 # メインエントリーポイント
├── requirements.txt        # 依存パッケージ
├── config/
│   └── config.yaml        # 設定ファイル
├── src/
│   ├── data_fetcher.py    # 株価データ取得
│   ├── technical_analysis.py  # テクニカル分析
│   ├── strategy.py        # トレーディング戦略
│   ├── trading_engine.py  # 自動売買エンジン
│   └── backtester.py      # バックテスト機能
├── data/                  # データ保存ディレクトリ
└── logs/                  # ログ・レポート出力
```

## モジュール説明

### data_fetcher.py
Yahoo Finance API を使用して株価データを取得します。

```python
from data_fetcher import DataFetcher

fetcher = DataFetcher()
data = fetcher.fetch_stock_data("AAPL", period="1y", interval="1d")
```

### technical_analysis.py
テクニカル指標を計算します。

```python
from technical_analysis import TechnicalAnalyzer

analyzer = TechnicalAnalyzer(data)
analyzer.add_all_indicators()
summary = analyzer.get_analysis_summary()
```

### strategy.py
売買戦略を実装します。

```python
from strategy import StrategyFactory

strategy = StrategyFactory.create_strategy('composite', data)
signals = strategy.generate_signals()
```

### trading_engine.py
自動売買をシミュレートします。

```python
from trading_engine import TradingEngine

engine = TradingEngine(initial_capital=1000000)
results = engine.run_backtest(signals, "AAPL")
```

### backtester.py
戦略のパフォーマンスを評価します。

```python
from backtester import Backtester

backtester = Backtester(initial_capital=1000000)
results = backtester.run_backtest(data, signals['Signal'])
backtester.print_summary(results)
backtester.create_report(results)
```

## 設定

`config/config.yaml` で各種パラメータを設定できます：

- データ取得設定（期間、間隔）
- トレーディング設定（初期資金、ポジションサイズ、ストップロス）
- テクニカル指標のパラメータ
- 戦略設定
- バックテスト設定

## 評価指標

バックテストでは以下の指標を計算します：

- **総リターン**: トータルの損益率
- **年率リターン**: 年換算のリターン率
- **シャープレシオ**: リスク調整後リターン
- **最大ドローダウン**: 最大の下落率
- **勝率**: 利益を出した取引の割合
- **プロフィットファクター**: 総利益 / 総損失

## 注意事項

⚠️ **重要**: このプログラムは教育・研究目的のシミュレーションツールです。

- 実際の資金を投入する前に十分なバックテストを実施してください
- 過去のパフォーマンスは将来の結果を保証するものではありません
- 実際の取引では手数料、スリッページ、流動性などの要因を考慮する必要があります
- 投資判断は自己責任で行ってください

## ライセンス

MIT License

## 貢献

プルリクエストやイシューの報告を歓迎します。

## サポートされている銘柄

### 米国株
- Apple (AAPL)
- Microsoft (MSFT)
- Google (GOOGL)
- Amazon (AMZN)
- Tesla (TSLA)
など、Yahoo Finance で利用可能なすべての米国株

### 日本株
銘柄コードの後に `.T` を付けます：
- トヨタ自動車 (7203.T)
- ソニー (6758.T)
- ソフトバンクグループ (9984.T)
- 任天堂 (7974.T)
- キーエンス (6861.T)

### その他
- 仮想通貨（例: BTC-USD, ETH-USD）
- 為替（例: EURUSD=X）
- 指数（例: ^GSPC, ^DJI）

## トラブルシューティング

### データが取得できない

```python
# シンボルが正しいか確認
# 日本株の場合は .T を付ける
python main.py analyze 7203.T
```

### モジュールが見つからない

```bash
# 依存パッケージを再インストール
pip install -r requirements.txt --upgrade
```

## 今後の機能追加予定

- [ ] 実際の取引所 API との統合
- [ ] 機械学習を使った予測モデル
- [ ] Webダッシュボード
- [ ] リアルタイムアラート機能
- [ ] ポートフォリオ最適化
- [ ] マルチアセット対応

## 参考資料

- [Yahoo Finance API](https://finance.yahoo.com/)
- [TA-Lib](https://github.com/mrjbq7/ta-lib)
- [Pandas](https://pandas.pydata.org/)
- [Matplotlib](https://matplotlib.org/)
