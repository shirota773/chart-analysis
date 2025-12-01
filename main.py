#!/usr/bin/env python3
"""
株価解析・自動売買プログラム
メインエントリーポイント
"""
import sys
import os
import argparse
from datetime import datetime

# srcディレクトリをパスに追加
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from data_fetcher import DataFetcher
from technical_analysis import TechnicalAnalyzer
from strategy import StrategyFactory
from trading_engine import TradingEngine
from backtester import Backtester


def analyze_stock(args):
    """株価を分析"""
    print(f"\n{'='*60}")
    print(f"株価分析: {args.symbol}")
    print(f"{'='*60}\n")

    # データ取得
    fetcher = DataFetcher()
    data = fetcher.fetch_stock_data(
        args.symbol,
        period=args.period,
        interval=args.interval
    )

    # テクニカル分析
    analyzer = TechnicalAnalyzer(data)
    analyzer.add_all_indicators()

    # 分析サマリーを表示
    summary = analyzer.get_analysis_summary()

    print("\n=== テクニカル分析結果 ===")
    print(f"日付:           {summary['date']}")
    print(f"終値:           {summary['close']:.2f}")
    print(f"トレンド:       {summary['trend']}")
    print(f"RSIシグナル:    {summary['rsi_signal']}")
    print(f"MACDシグナル:   {summary['macd_signal']}")
    print(f"\nRSI (14):       {summary['rsi_value']:.2f}")
    print(f"MACD:           {summary['macd']:.4f}")
    print(f"MACDシグナル:   {summary['macd_signal']:.4f}")
    print(f"SMA (20):       {summary['sma_20']:.2f}")
    print(f"SMA (50):       {summary['sma_50']:.2f}")
    print(f"BB 上限:        {summary['bb_high']:.2f}")
    print(f"BB 下限:        {summary['bb_low']:.2f}")

    # データ保存
    if args.save:
        filename = f"data/{args.symbol}_{datetime.now().strftime('%Y%m%d')}.csv"
        analyzer.data.to_csv(filename)
        print(f"\n✓ データを保存しました: {filename}")


def backtest_strategy(args):
    """戦略をバックテスト"""
    print(f"\n{'='*60}")
    print(f"バックテスト: {args.symbol} ({args.strategy})")
    print(f"{'='*60}\n")

    # データ取得
    fetcher = DataFetcher()
    data = fetcher.fetch_stock_data(
        args.symbol,
        period=args.period,
        interval=args.interval
    )

    # 戦略を生成
    strategy_params = {}
    if args.strategy == 'ma_cross':
        strategy_params = {'short_period': 20, 'long_period': 50}
    elif args.strategy == 'rsi':
        strategy_params = {'period': 14, 'oversold': 30, 'overbought': 70}

    strategy = StrategyFactory.create_strategy(
        args.strategy,
        data,
        **strategy_params
    )
    signals = strategy.generate_signals()

    # バックテスト実行
    backtester = Backtester(initial_capital=args.capital)
    results = backtester.run_backtest(
        signals,
        signals['Signal'],
        transaction_cost=args.commission
    )

    # 結果を表示
    backtester.print_summary(results)

    # レポート作成
    if args.report:
        report_dir = f"logs/{args.symbol}_{args.strategy}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        backtester.create_report(results, output_dir=report_dir)


def run_trading_engine(args):
    """自動売買エンジンを実行"""
    print(f"\n{'='*60}")
    print(f"自動売買エンジン: {args.symbol} ({args.strategy})")
    print(f"{'='*60}\n")

    # データ取得
    fetcher = DataFetcher()
    data = fetcher.fetch_stock_data(
        args.symbol,
        period=args.period,
        interval=args.interval
    )

    # 戦略を生成
    strategy = StrategyFactory.create_strategy(args.strategy, data)
    signals = strategy.generate_signals()

    # 自動売買エンジンを実行
    engine = TradingEngine(
        initial_capital=args.capital,
        max_position_size=args.position_size,
        stop_loss_pct=args.stop_loss,
        take_profit_pct=args.take_profit
    )

    results = engine.run_backtest(signals, args.symbol)

    # 結果を保存
    if args.save:
        filename = f"logs/{args.symbol}_trading_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        engine.save_results(filename)


def live_monitor(args):
    """リアルタイムモニタリング"""
    print(f"\n{'='*60}")
    print(f"リアルタイムモニタリング: {args.symbol}")
    print(f"{'='*60}\n")

    fetcher = DataFetcher()

    try:
        while True:
            # 現在価格を取得
            price = fetcher.get_current_price(args.symbol)
            print(f"\r{args.symbol}: ¥{price:.2f} | {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", end='')

            import time
            time.sleep(args.interval)

    except KeyboardInterrupt:
        print("\n\n✓ モニタリングを終了しました")


def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(
        description='株価解析・自動売買プログラム',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  # 株価分析
  python main.py analyze AAPL --period 1y

  # バックテスト
  python main.py backtest AAPL --strategy composite --report

  # 自動売買エンジン
  python main.py trade AAPL --strategy composite --capital 1000000

  # リアルタイムモニタリング
  python main.py monitor 7203.T --interval 60
        """
    )

    subparsers = parser.add_subparsers(dest='command', help='コマンド')

    # 分析コマンド
    analyze_parser = subparsers.add_parser('analyze', help='株価を分析')
    analyze_parser.add_argument('symbol', help='銘柄コード (例: AAPL, 7203.T)')
    analyze_parser.add_argument('--period', default='1y', help='期間 (デフォルト: 1y)')
    analyze_parser.add_argument('--interval', default='1d', help='間隔 (デフォルト: 1d)')
    analyze_parser.add_argument('--save', action='store_true', help='データを保存')

    # バックテストコマンド
    backtest_parser = subparsers.add_parser('backtest', help='戦略をバックテスト')
    backtest_parser.add_argument('symbol', help='銘柄コード')
    backtest_parser.add_argument('--strategy', default='composite',
                                 choices=['ma_cross', 'rsi', 'macd', 'bollinger', 'composite'],
                                 help='戦略 (デフォルト: composite)')
    backtest_parser.add_argument('--period', default='2y', help='期間 (デフォルト: 2y)')
    backtest_parser.add_argument('--interval', default='1d', help='間隔 (デフォルト: 1d)')
    backtest_parser.add_argument('--capital', type=float, default=1000000, help='初期資金')
    backtest_parser.add_argument('--commission', type=float, default=0.001, help='手数料率')
    backtest_parser.add_argument('--report', action='store_true', help='レポート作成')

    # 自動売買コマンド
    trade_parser = subparsers.add_parser('trade', help='自動売買エンジンを実行')
    trade_parser.add_argument('symbol', help='銘柄コード')
    trade_parser.add_argument('--strategy', default='composite',
                              choices=['ma_cross', 'rsi', 'macd', 'bollinger', 'composite'],
                              help='戦略 (デフォルト: composite)')
    trade_parser.add_argument('--period', default='1y', help='期間 (デフォルト: 1y)')
    trade_parser.add_argument('--interval', default='1d', help='間隔 (デフォルト: 1d)')
    trade_parser.add_argument('--capital', type=float, default=1000000, help='初期資金')
    trade_parser.add_argument('--position-size', type=float, default=0.2, help='最大ポジションサイズ')
    trade_parser.add_argument('--stop-loss', type=float, default=0.05, help='ストップロス率')
    trade_parser.add_argument('--take-profit', type=float, default=0.1, help='利益確定率')
    trade_parser.add_argument('--save', action='store_true', help='結果を保存')

    # モニタリングコマンド
    monitor_parser = subparsers.add_parser('monitor', help='リアルタイムモニタリング')
    monitor_parser.add_argument('symbol', help='銘柄コード')
    monitor_parser.add_argument('--interval', type=int, default=60, help='更新間隔（秒）')

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # コマンドを実行
    if args.command == 'analyze':
        analyze_stock(args)
    elif args.command == 'backtest':
        backtest_strategy(args)
    elif args.command == 'trade':
        run_trading_engine(args)
    elif args.command == 'monitor':
        live_monitor(args)


if __name__ == "__main__":
    main()
