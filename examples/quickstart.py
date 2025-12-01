#!/usr/bin/env python3
"""
クイックスタートガイド
株価解析・自動売買プログラムの基本的な使い方
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_fetcher import DataFetcher
from technical_analysis import TechnicalAnalyzer
from strategy import StrategyFactory
from trading_engine import TradingEngine


def example_1_fetch_data():
    """例1: 株価データを取得"""
    print("\n" + "=" * 60)
    print("例1: 株価データ取得")
    print("=" * 60)

    fetcher = DataFetcher()

    # 米国株を取得
    print("\n[米国株] Apple (AAPL) のデータ取得")
    data = fetcher.fetch_stock_data("AAPL", period="1mo", interval="1d")
    print(f"取得件数: {len(data)} 件")
    print(data[['Open', 'High', 'Low', 'Close', 'Volume']].tail())

    # 日本株を取得
    print("\n[日本株] トヨタ自動車 (7203.T) のデータ取得")
    data = fetcher.fetch_stock_data("7203.T", period="1mo", interval="1d")
    print(f"取得件数: {len(data)} 件")
    print(data[['Open', 'High', 'Low', 'Close', 'Volume']].tail())


def example_2_technical_analysis():
    """例2: テクニカル分析"""
    print("\n" + "=" * 60)
    print("例2: テクニカル分析")
    print("=" * 60)

    fetcher = DataFetcher()
    data = fetcher.fetch_stock_data("AAPL", period="3mo")

    analyzer = TechnicalAnalyzer(data)
    analyzer.add_all_indicators()

    # 分析サマリー
    summary = analyzer.get_analysis_summary()

    print("\n=== 分析結果 ===")
    print(f"銘柄: AAPL")
    print(f"日付: {summary['date']}")
    print(f"終値: ${summary['close']:.2f}")
    print(f"\n【トレンド分析】")
    print(f"トレンド: {summary['trend']}")
    print(f"SMA(20): ${summary['sma_20']:.2f}")
    print(f"SMA(50): ${summary['sma_50']:.2f}")
    print(f"\n【モメンタム】")
    print(f"RSI(14): {summary['rsi_value']:.2f}")
    print(f"RSIシグナル: {summary['rsi_signal']}")
    print(f"\n【MACD】")
    print(f"MACD: {summary['macd']:.4f}")
    print(f"MACDシグナル: {summary['macd_signal']:.4f}")
    print(f"MACDシグナル: {summary['macd_signal']}")
    print(f"\n【ボリンジャーバンド】")
    print(f"上限: ${summary['bb_high']:.2f}")
    print(f"下限: ${summary['bb_low']:.2f}")


def example_3_trading_strategy():
    """例3: トレーディング戦略"""
    print("\n" + "=" * 60)
    print("例3: トレーディング戦略")
    print("=" * 60)

    fetcher = DataFetcher()
    data = fetcher.fetch_stock_data("AAPL", period="6mo")

    # 複合戦略を使用
    print("\n複合戦略でシグナル生成中...")
    strategy = StrategyFactory.create_strategy('composite', data)
    signals = strategy.generate_signals()

    # シグナルをカウント
    buy_signals = signals[signals['Position'] == 2]
    sell_signals = signals[signals['Position'] == -2]

    print(f"\n買いシグナル: {len(buy_signals)} 件")
    if len(buy_signals) > 0:
        print("最近の買いシグナル:")
        print(buy_signals[['Close', 'RSI_14', 'MACD']].tail(3))

    print(f"\n売りシグナル: {len(sell_signals)} 件")
    if len(sell_signals) > 0:
        print("最近の売りシグナル:")
        print(sell_signals[['Close', 'RSI_14', 'MACD']].tail(3))


def example_4_trading_engine():
    """例4: 自動売買エンジン"""
    print("\n" + "=" * 60)
    print("例4: 自動売買エンジン（バックテスト）")
    print("=" * 60)

    fetcher = DataFetcher()
    data = fetcher.fetch_stock_data("AAPL", period="1y")

    # 戦略を生成
    strategy = StrategyFactory.create_strategy('composite', data)
    signals = strategy.generate_signals()

    # 自動売買エンジンでバックテスト
    engine = TradingEngine(
        initial_capital=1000000,
        max_position_size=0.3,
        stop_loss_pct=0.05,
        take_profit_pct=0.1
    )

    print("\nバックテスト実行中...")
    results = engine.run_backtest(signals, "AAPL")

    # 詳細結果
    print(f"\n取引履歴: {len(engine.orders)} 件")
    if len(engine.orders) > 0:
        print("\n最近の取引:")
        for order in engine.orders[-5:]:
            print(f"  {order.timestamp}: {order.order_type.upper()} "
                  f"{order.quantity}株 @ ${order.executed_price:.2f}")


def main():
    """メイン関数"""
    print("=" * 60)
    print("株価解析・自動売買プログラム - クイックスタート")
    print("=" * 60)

    try:
        # 各例を実行
        example_1_fetch_data()
        example_2_technical_analysis()
        example_3_trading_strategy()
        example_4_trading_engine()

        print("\n" + "=" * 60)
        print("クイックスタート完了!")
        print("=" * 60)
        print("\n詳細は main.py を使用してください:")
        print("  python main.py analyze AAPL")
        print("  python main.py backtest AAPL --strategy composite --report")
        print("  python main.py trade AAPL --strategy composite")
        print("\n詳細: README.md を参照してください")

    except Exception as e:
        print(f"\nエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
