"""
バックテストモジュール
トレーディング戦略のパフォーマンスを評価
"""
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from typing import Dict, List, Tuple
from datetime import datetime


class BacktestMetrics:
    """バックテスト評価指標"""

    @staticmethod
    def calculate_returns(portfolio_values: pd.Series) -> pd.Series:
        """
        リターンを計算

        Args:
            portfolio_values: ポートフォリオ価値の時系列

        Returns:
            リターンの時系列
        """
        return portfolio_values.pct_change()

    @staticmethod
    def calculate_cumulative_returns(returns: pd.Series) -> pd.Series:
        """
        累積リターンを計算

        Args:
            returns: リターンの時系列

        Returns:
            累積リターンの時系列
        """
        return (1 + returns).cumprod() - 1

    @staticmethod
    def calculate_sharpe_ratio(
        returns: pd.Series,
        risk_free_rate: float = 0.02,
        periods_per_year: int = 252
    ) -> float:
        """
        シャープレシオを計算

        Args:
            returns: リターンの時系列
            risk_free_rate: リスクフリーレート（年率）
            periods_per_year: 年間取引日数

        Returns:
            シャープレシオ
        """
        excess_returns = returns - (risk_free_rate / periods_per_year)
        if excess_returns.std() == 0:
            return 0.0
        return np.sqrt(periods_per_year) * (excess_returns.mean() / excess_returns.std())

    @staticmethod
    def calculate_max_drawdown(portfolio_values: pd.Series) -> Tuple[float, datetime, datetime]:
        """
        最大ドローダウンを計算

        Args:
            portfolio_values: ポートフォリオ価値の時系列

        Returns:
            (最大ドローダウン率, 開始日, 終了日)
        """
        cumulative = portfolio_values
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max

        max_dd = drawdown.min()
        end_date = drawdown.idxmin()
        start_date = cumulative[:end_date].idxmax()

        return max_dd, start_date, end_date

    @staticmethod
    def calculate_win_rate(trades: List[Dict]) -> float:
        """
        勝率を計算

        Args:
            trades: 取引履歴

        Returns:
            勝率（%）
        """
        if not trades:
            return 0.0

        winning_trades = sum(1 for trade in trades if trade.get('profit', 0) > 0)
        return (winning_trades / len(trades)) * 100

    @staticmethod
    def calculate_profit_factor(trades: List[Dict]) -> float:
        """
        プロフィットファクターを計算

        Args:
            trades: 取引履歴

        Returns:
            プロフィットファクター
        """
        if not trades:
            return 0.0

        gross_profit = sum(trade.get('profit', 0) for trade in trades if trade.get('profit', 0) > 0)
        gross_loss = abs(sum(trade.get('profit', 0) for trade in trades if trade.get('profit', 0) < 0))

        if gross_loss == 0:
            return float('inf') if gross_profit > 0 else 0.0

        return gross_profit / gross_loss


class BacktestVisualizer:
    """バックテスト結果の可視化"""

    @staticmethod
    def plot_portfolio_value(
        portfolio_values: pd.Series,
        benchmark: pd.Series = None,
        title: str = "Portfolio Value Over Time"
    ):
        """
        ポートフォリオ価値の推移をプロット

        Args:
            portfolio_values: ポートフォリオ価値の時系列
            benchmark: ベンチマーク（買い持ち戦略など）
            title: グラフタイトル
        """
        plt.figure(figsize=(12, 6))
        plt.plot(portfolio_values.index, portfolio_values.values, label='Strategy', linewidth=2)

        if benchmark is not None:
            plt.plot(benchmark.index, benchmark.values, label='Buy & Hold', linewidth=2, alpha=0.7)

        plt.xlabel('Date')
        plt.ylabel('Portfolio Value')
        plt.title(title)
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        return plt

    @staticmethod
    def plot_drawdown(
        portfolio_values: pd.Series,
        title: str = "Drawdown Over Time"
    ):
        """
        ドローダウンをプロット

        Args:
            portfolio_values: ポートフォリオ価値の時系列
            title: グラフタイトル
        """
        running_max = portfolio_values.expanding().max()
        drawdown = (portfolio_values - running_max) / running_max * 100

        plt.figure(figsize=(12, 4))
        plt.fill_between(drawdown.index, drawdown.values, 0, alpha=0.3, color='red')
        plt.plot(drawdown.index, drawdown.values, color='red', linewidth=1)
        plt.xlabel('Date')
        plt.ylabel('Drawdown (%)')
        plt.title(title)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        return plt

    @staticmethod
    def plot_returns_distribution(
        returns: pd.Series,
        title: str = "Returns Distribution"
    ):
        """
        リターンの分布をプロット

        Args:
            returns: リターンの時系列
            title: グラフタイトル
        """
        plt.figure(figsize=(10, 6))
        plt.hist(returns.dropna() * 100, bins=50, alpha=0.7, edgecolor='black')
        plt.xlabel('Returns (%)')
        plt.ylabel('Frequency')
        plt.title(title)
        plt.axvline(returns.mean() * 100, color='red', linestyle='--', label=f'Mean: {returns.mean()*100:.2f}%')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.tight_layout()
        return plt


class Backtester:
    """バックテスター"""

    def __init__(self, initial_capital: float = 1000000):
        """
        Args:
            initial_capital: 初期資金
        """
        self.initial_capital = initial_capital
        self.metrics = BacktestMetrics()
        self.visualizer = BacktestVisualizer()

    def run_backtest(
        self,
        data: pd.DataFrame,
        signals: pd.Series,
        transaction_cost: float = 0.001
    ) -> Dict:
        """
        バックテストを実行

        Args:
            data: 株価データ
            signals: 売買シグナル (1: 買い, -1: 売り, 0: ホールド)
            transaction_cost: 取引コスト（手数料率）

        Returns:
            バックテスト結果の辞書
        """
        # ポートフォリオ価値を計算
        positions = signals.diff()
        returns = data['Close'].pct_change()

        # 取引コストを考慮
        strategy_returns = positions.shift(1) * returns - abs(positions) * transaction_cost

        # ポートフォリオ価値
        portfolio_values = self.initial_capital * (1 + strategy_returns).cumprod()

        # ベンチマーク（買い持ち戦略）
        buy_hold_returns = returns.fillna(0)
        buy_hold_values = self.initial_capital * (1 + buy_hold_returns).cumprod()

        # 評価指標を計算
        total_return = (portfolio_values.iloc[-1] - self.initial_capital) / self.initial_capital
        annual_return = (1 + total_return) ** (252 / len(data)) - 1

        sharpe_ratio = self.metrics.calculate_sharpe_ratio(strategy_returns.dropna())
        max_dd, dd_start, dd_end = self.metrics.calculate_max_drawdown(portfolio_values)

        # 結果をまとめる
        results = {
            'initial_capital': self.initial_capital,
            'final_value': portfolio_values.iloc[-1],
            'total_return': total_return * 100,
            'annual_return': annual_return * 100,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_dd * 100,
            'max_drawdown_start': dd_start,
            'max_drawdown_end': dd_end,
            'portfolio_values': portfolio_values,
            'buy_hold_values': buy_hold_values,
            'returns': strategy_returns
        }

        return results

    def print_summary(self, results: Dict):
        """
        バックテスト結果を表示

        Args:
            results: バックテスト結果
        """
        print("\n" + "=" * 50)
        print("BACKTEST RESULTS")
        print("=" * 50)
        print(f"初期資金:          ¥{results['initial_capital']:,.0f}")
        print(f"最終資産:          ¥{results['final_value']:,.0f}")
        print(f"総リターン:        {results['total_return']:.2f}%")
        print(f"年率リターン:      {results['annual_return']:.2f}%")
        print(f"シャープレシオ:    {results['sharpe_ratio']:.2f}")
        print(f"最大ドローダウン:  {results['max_drawdown']:.2f}%")
        print(f"  期間: {results['max_drawdown_start']} → {results['max_drawdown_end']}")
        print("=" * 50 + "\n")

    def create_report(
        self,
        results: Dict,
        output_dir: str = "logs"
    ):
        """
        レポートを作成

        Args:
            results: バックテスト結果
            output_dir: 出力ディレクトリ
        """
        import os
        os.makedirs(output_dir, exist_ok=True)

        # ポートフォリオ価値の推移
        plt1 = self.visualizer.plot_portfolio_value(
            results['portfolio_values'],
            results['buy_hold_values']
        )
        plt1.savefig(f"{output_dir}/portfolio_value.png", dpi=300, bbox_inches='tight')
        plt1.close()

        # ドローダウン
        plt2 = self.visualizer.plot_drawdown(results['portfolio_values'])
        plt2.savefig(f"{output_dir}/drawdown.png", dpi=300, bbox_inches='tight')
        plt2.close()

        # リターン分布
        plt3 = self.visualizer.plot_returns_distribution(results['returns'])
        plt3.savefig(f"{output_dir}/returns_distribution.png", dpi=300, bbox_inches='tight')
        plt3.close()

        print(f"✓ レポートを保存しました: {output_dir}/")


if __name__ == "__main__":
    # テスト実行
    from data_fetcher import DataFetcher
    from strategy import StrategyFactory

    fetcher = DataFetcher()
    data = fetcher.fetch_stock_data("AAPL", period="2y")

    strategy = StrategyFactory.create_strategy('composite', data)
    signals_data = strategy.generate_signals()

    backtester = Backtester(initial_capital=1000000)
    results = backtester.run_backtest(
        signals_data,
        signals_data['Signal'],
        transaction_cost=0.001
    )

    backtester.print_summary(results)
    backtester.create_report(results)
