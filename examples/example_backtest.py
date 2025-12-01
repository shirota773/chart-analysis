#!/usr/bin/env python3
"""
バックテストのサンプルスクリプト
"""
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_fetcher import DataFetcher
from strategy import StrategyFactory
from backtester import Backtester


def main():
    """
    複数の戦略を比較するバックテスト
    """
    # データ取得
    print("=" * 70)
    print("株価データ取得中...")
    print("=" * 70)

    fetcher = DataFetcher()
    symbol = "AAPL"
    data = fetcher.fetch_stock_data(symbol, period="2y", interval="1d")

    # 戦略リスト
    strategies = ['ma_cross', 'rsi', 'macd', 'bollinger', 'composite']

    results_summary = []

    for strategy_name in strategies:
        print(f"\n{'=' * 70}")
        print(f"バックテスト実行: {strategy_name}")
        print(f"{'=' * 70}")

        # 戦略を生成
        strategy = StrategyFactory.create_strategy(strategy_name, data.copy())
        signals = strategy.generate_signals()

        # バックテスト実行
        backtester = Backtester(initial_capital=1000000)
        results = backtester.run_backtest(
            signals,
            signals['Signal'],
            transaction_cost=0.001
        )

        # 結果を表示
        backtester.print_summary(results)

        # サマリーに追加
        results_summary.append({
            'strategy': strategy_name,
            'total_return': results['total_return'],
            'sharpe_ratio': results['sharpe_ratio'],
            'max_drawdown': results['max_drawdown']
        })

    # 比較結果を表示
    print("\n" + "=" * 70)
    print("戦略比較サマリー")
    print("=" * 70)
    print(f"{'戦略':<15} {'総リターン':>12} {'シャープ':>10} {'最大DD':>10}")
    print("-" * 70)

    for result in results_summary:
        print(
            f"{result['strategy']:<15} "
            f"{result['total_return']:>11.2f}% "
            f"{result['sharpe_ratio']:>10.2f} "
            f"{result['max_drawdown']:>9.2f}%"
        )

    print("=" * 70)

    # 最良の戦略を特定
    best_return = max(results_summary, key=lambda x: x['total_return'])
    best_sharpe = max(results_summary, key=lambda x: x['sharpe_ratio'])

    print(f"\n最高リターン戦略: {best_return['strategy']} ({best_return['total_return']:.2f}%)")
    print(f"最高シャープレシオ戦略: {best_sharpe['strategy']} ({best_sharpe['sharpe_ratio']:.2f})")


if __name__ == "__main__":
    main()
