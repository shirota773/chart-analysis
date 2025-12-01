"""
自動売買エンジンモジュール
トレーディングシグナルに基づいて注文を実行
"""
import pandas as pd
from typing import Dict, List, Optional
from datetime import datetime
import json


class Order:
    """注文クラス"""

    def __init__(
        self,
        order_type: str,
        symbol: str,
        quantity: int,
        price: float,
        timestamp: datetime
    ):
        """
        Args:
            order_type: 'buy' or 'sell'
            symbol: 銘柄コード
            quantity: 数量
            price: 価格
            timestamp: タイムスタンプ
        """
        self.order_type = order_type
        self.symbol = symbol
        self.quantity = quantity
        self.price = price
        self.timestamp = timestamp
        self.status = 'pending'
        self.executed_price = None
        self.executed_time = None

    def execute(self, price: float, timestamp: datetime):
        """
        注文を執行

        Args:
            price: 執行価格
            timestamp: 執行時刻
        """
        self.executed_price = price
        self.executed_time = timestamp
        self.status = 'executed'

    def to_dict(self) -> dict:
        """辞書形式に変換"""
        return {
            'order_type': self.order_type,
            'symbol': self.symbol,
            'quantity': self.quantity,
            'price': self.price,
            'timestamp': str(self.timestamp),
            'status': self.status,
            'executed_price': self.executed_price,
            'executed_time': str(self.executed_time) if self.executed_time else None
        }


class Portfolio:
    """ポートフォリオクラス"""

    def __init__(self, initial_capital: float = 1000000):
        """
        Args:
            initial_capital: 初期資金
        """
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.positions = {}  # {symbol: quantity}
        self.history = []

    def buy(self, symbol: str, quantity: int, price: float, timestamp: datetime):
        """
        買い注文を実行

        Args:
            symbol: 銘柄コード
            quantity: 数量
            price: 価格
            timestamp: タイムスタンプ
        """
        cost = quantity * price
        if cost > self.cash:
            print(f"✗ 資金不足: 必要額 {cost:.2f}, 利用可能額 {self.cash:.2f}")
            return False

        self.cash -= cost
        self.positions[symbol] = self.positions.get(symbol, 0) + quantity

        self.history.append({
            'timestamp': timestamp,
            'action': 'buy',
            'symbol': symbol,
            'quantity': quantity,
            'price': price,
            'cost': cost,
            'cash': self.cash
        })

        print(f"✓ 買い注文執行: {symbol} x {quantity} @ {price:.2f} = {cost:.2f}")
        return True

    def sell(self, symbol: str, quantity: int, price: float, timestamp: datetime):
        """
        売り注文を実行

        Args:
            symbol: 銘柄コード
            quantity: 数量
            price: 価格
            timestamp: タイムスタンプ
        """
        if symbol not in self.positions or self.positions[symbol] < quantity:
            print(f"✗ 保有数量不足: {symbol}")
            return False

        proceeds = quantity * price
        self.cash += proceeds
        self.positions[symbol] -= quantity

        if self.positions[symbol] == 0:
            del self.positions[symbol]

        self.history.append({
            'timestamp': timestamp,
            'action': 'sell',
            'symbol': symbol,
            'quantity': quantity,
            'price': price,
            'proceeds': proceeds,
            'cash': self.cash
        })

        print(f"✓ 売り注文執行: {symbol} x {quantity} @ {price:.2f} = {proceeds:.2f}")
        return True

    def get_value(self, current_prices: Dict[str, float]) -> float:
        """
        ポートフォリオの総価値を計算

        Args:
            current_prices: 現在価格の辞書 {symbol: price}

        Returns:
            総価値
        """
        positions_value = sum(
            qty * current_prices.get(symbol, 0)
            for symbol, qty in self.positions.items()
        )
        return self.cash + positions_value

    def get_return(self, current_prices: Dict[str, float]) -> float:
        """
        リターン率を計算

        Args:
            current_prices: 現在価格の辞書

        Returns:
            リターン率（%）
        """
        current_value = self.get_value(current_prices)
        return ((current_value - self.initial_capital) / self.initial_capital) * 100

    def get_summary(self, current_prices: Dict[str, float]) -> dict:
        """
        ポートフォリオサマリーを取得

        Args:
            current_prices: 現在価格の辞書

        Returns:
            サマリー辞書
        """
        total_value = self.get_value(current_prices)
        return_pct = self.get_return(current_prices)

        return {
            'initial_capital': self.initial_capital,
            'cash': self.cash,
            'positions': self.positions.copy(),
            'total_value': total_value,
            'return_pct': return_pct,
            'profit_loss': total_value - self.initial_capital
        }


class TradingEngine:
    """自動売買エンジン"""

    def __init__(
        self,
        initial_capital: float = 1000000,
        max_position_size: float = 0.2,
        stop_loss_pct: float = 0.05,
        take_profit_pct: float = 0.1
    ):
        """
        Args:
            initial_capital: 初期資金
            max_position_size: 最大ポジションサイズ（総資金の割合）
            stop_loss_pct: ストップロス率
            take_profit_pct: 利益確定率
        """
        self.portfolio = Portfolio(initial_capital)
        self.max_position_size = max_position_size
        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct
        self.orders = []
        self.entry_prices = {}  # {symbol: entry_price}

    def calculate_position_size(
        self,
        symbol: str,
        price: float,
        total_value: float
    ) -> int:
        """
        ポジションサイズを計算

        Args:
            symbol: 銘柄コード
            price: 現在価格
            total_value: ポートフォリオ総価値

        Returns:
            購入数量
        """
        max_investment = total_value * self.max_position_size
        quantity = int(max_investment / price)
        return quantity

    def check_stop_loss(self, symbol: str, current_price: float) -> bool:
        """
        ストップロスチェック

        Args:
            symbol: 銘柄コード
            current_price: 現在価格

        Returns:
            ストップロスをトリガーするかどうか
        """
        if symbol not in self.entry_prices:
            return False

        entry_price = self.entry_prices[symbol]
        loss_pct = (current_price - entry_price) / entry_price

        return loss_pct <= -self.stop_loss_pct

    def check_take_profit(self, symbol: str, current_price: float) -> bool:
        """
        利益確定チェック

        Args:
            symbol: 銘柄コード
            current_price: 現在価格

        Returns:
            利益確定をトリガーするかどうか
        """
        if symbol not in self.entry_prices:
            return False

        entry_price = self.entry_prices[symbol]
        profit_pct = (current_price - entry_price) / entry_price

        return profit_pct >= self.take_profit_pct

    def execute_buy(
        self,
        symbol: str,
        price: float,
        timestamp: datetime,
        current_value: float
    ):
        """
        買い注文を実行

        Args:
            symbol: 銘柄コード
            price: 価格
            timestamp: タイムスタンプ
            current_value: ポートフォリオ総価値
        """
        quantity = self.calculate_position_size(symbol, price, current_value)

        if quantity > 0:
            order = Order('buy', symbol, quantity, price, timestamp)
            success = self.portfolio.buy(symbol, quantity, price, timestamp)

            if success:
                order.execute(price, timestamp)
                self.entry_prices[symbol] = price
                self.orders.append(order)

    def execute_sell(self, symbol: str, price: float, timestamp: datetime):
        """
        売り注文を実行

        Args:
            symbol: 銘柄コード
            price: 価格
            timestamp: タイムスタンプ
        """
        if symbol in self.portfolio.positions:
            quantity = self.portfolio.positions[symbol]
            order = Order('sell', symbol, quantity, price, timestamp)
            success = self.portfolio.sell(symbol, quantity, price, timestamp)

            if success:
                order.execute(price, timestamp)
                self.orders.append(order)
                if symbol in self.entry_prices:
                    del self.entry_prices[symbol]

    def run_backtest(self, data: pd.DataFrame, symbol: str) -> dict:
        """
        バックテストを実行

        Args:
            data: シグナル付き株価データ
            symbol: 銘柄コード

        Returns:
            バックテスト結果
        """
        print(f"\n=== バックテスト開始: {symbol} ===")

        for index, row in data.iterrows():
            current_price = row['Close']
            current_prices = {symbol: current_price}
            current_value = self.portfolio.get_value(current_prices)

            # ストップロス/利益確定チェック
            if symbol in self.portfolio.positions:
                if self.check_stop_loss(symbol, current_price):
                    print(f"⚠ ストップロストリガー @ {current_price:.2f}")
                    self.execute_sell(symbol, current_price, index)
                    continue
                elif self.check_take_profit(symbol, current_price):
                    print(f"✓ 利益確定トリガー @ {current_price:.2f}")
                    self.execute_sell(symbol, current_price, index)
                    continue

            # シグナルに基づく売買
            if 'Position' in row:
                if row['Position'] == 2:  # 買いシグナル
                    if symbol not in self.portfolio.positions:
                        self.execute_buy(symbol, current_price, index, current_value)
                elif row['Position'] == -2:  # 売りシグナル
                    if symbol in self.portfolio.positions:
                        self.execute_sell(symbol, current_price, index)

        # 最終結果
        final_prices = {symbol: data['Close'].iloc[-1]}
        summary = self.portfolio.get_summary(final_prices)

        print("\n=== バックテスト結果 ===")
        print(f"初期資金: ¥{summary['initial_capital']:,.0f}")
        print(f"最終資金: ¥{summary['cash']:,.0f}")
        print(f"総資産: ¥{summary['total_value']:,.0f}")
        print(f"損益: ¥{summary['profit_loss']:,.0f}")
        print(f"リターン: {summary['return_pct']:.2f}%")
        print(f"取引回数: {len(self.orders)} 回")

        return summary

    def save_results(self, filename: str):
        """
        結果をJSONファイルに保存

        Args:
            filename: 保存先ファイル名
        """
        results = {
            'portfolio_history': self.portfolio.history,
            'orders': [order.to_dict() for order in self.orders]
        }

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2, default=str)

        print(f"\n✓ 結果を保存しました: {filename}")


if __name__ == "__main__":
    # テスト実行
    from data_fetcher import DataFetcher
    from strategy import StrategyFactory

    fetcher = DataFetcher()
    data = fetcher.fetch_stock_data("AAPL", period="1y")

    strategy = StrategyFactory.create_strategy('composite', data)
    signals = strategy.generate_signals()

    engine = TradingEngine(
        initial_capital=1000000,
        max_position_size=0.3,
        stop_loss_pct=0.05,
        take_profit_pct=0.1
    )

    results = engine.run_backtest(signals, "AAPL")
