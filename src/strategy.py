"""
トレーディング戦略モジュール
さまざまな売買戦略を実装
"""
import pandas as pd
from typing import Tuple, Optional
from technical_analysis import TechnicalAnalyzer


class TradingStrategy:
    """トレーディング戦略の基底クラス"""

    def __init__(self, data: pd.DataFrame):
        """
        Args:
            data: 株価データ
        """
        self.data = data.copy()
        self.analyzer = TechnicalAnalyzer(self.data)

    def generate_signals(self) -> pd.DataFrame:
        """
        売買シグナルを生成（サブクラスで実装）

        Returns:
            シグナル付きDataFrame
        """
        raise NotImplementedError


class MovingAverageCrossStrategy(TradingStrategy):
    """移動平均線クロス戦略"""

    def __init__(
        self,
        data: pd.DataFrame,
        short_period: int = 20,
        long_period: int = 50
    ):
        """
        Args:
            data: 株価データ
            short_period: 短期移動平均期間
            long_period: 長期移動平均期間
        """
        super().__init__(data)
        self.short_period = short_period
        self.long_period = long_period

    def generate_signals(self) -> pd.DataFrame:
        """
        移動平均線のゴールデンクロス/デッドクロスでシグナル生成

        Returns:
            シグナル付きDataFrame
        """
        self.analyzer.add_sma(self.short_period)
        self.analyzer.add_sma(self.long_period)
        self.data = self.analyzer.data

        self.data['Signal'] = 0
        self.data['Position'] = 0

        # ゴールデンクロス（買い）、デッドクロス（売り）
        self.data.loc[
            self.data[f'SMA_{self.short_period}'] > self.data[f'SMA_{self.long_period}'],
            'Signal'
        ] = 1
        self.data.loc[
            self.data[f'SMA_{self.short_period}'] < self.data[f'SMA_{self.long_period}'],
            'Signal'
        ] = -1

        # ポジション変化を検出
        self.data['Position'] = self.data['Signal'].diff()

        return self.data


class RSIStrategy(TradingStrategy):
    """RSI戦略"""

    def __init__(
        self,
        data: pd.DataFrame,
        period: int = 14,
        oversold: int = 30,
        overbought: int = 70
    ):
        """
        Args:
            data: 株価データ
            period: RSI期間
            oversold: 売られすぎ閾値
            overbought: 買われすぎ閾値
        """
        super().__init__(data)
        self.period = period
        self.oversold = oversold
        self.overbought = overbought

    def generate_signals(self) -> pd.DataFrame:
        """
        RSIの売られすぎ/買われすぎでシグナル生成

        Returns:
            シグナル付きDataFrame
        """
        self.analyzer.add_rsi(self.period)
        self.data = self.analyzer.data

        self.data['Signal'] = 0
        self.data['Position'] = 0

        # RSIが売られすぎ（買い）、買われすぎ（売り）
        self.data.loc[self.data[f'RSI_{self.period}'] < self.oversold, 'Signal'] = 1
        self.data.loc[self.data[f'RSI_{self.period}'] > self.overbought, 'Signal'] = -1

        # ポジション変化を検出
        self.data['Position'] = self.data['Signal'].diff()

        return self.data


class MACDStrategy(TradingStrategy):
    """MACD戦略"""

    def __init__(
        self,
        data: pd.DataFrame,
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9
    ):
        """
        Args:
            data: 株価データ
            fast_period: 短期EMA期間
            slow_period: 長期EMA期間
            signal_period: シグナル線期間
        """
        super().__init__(data)
        self.fast_period = fast_period
        self.slow_period = slow_period
        self.signal_period = signal_period

    def generate_signals(self) -> pd.DataFrame:
        """
        MACDのクロスオーバーでシグナル生成

        Returns:
            シグナル付きDataFrame
        """
        self.analyzer.add_macd(
            self.fast_period,
            self.slow_period,
            self.signal_period
        )
        self.data = self.analyzer.data

        self.data['Signal'] = 0
        self.data['Position'] = 0

        # MACDがシグナル線を上回る（買い）、下回る（売り）
        self.data.loc[self.data['MACD'] > self.data['MACD_Signal'], 'Signal'] = 1
        self.data.loc[self.data['MACD'] < self.data['MACD_Signal'], 'Signal'] = -1

        # ポジション変化を検出
        self.data['Position'] = self.data['Signal'].diff()

        return self.data


class BollingerBandsStrategy(TradingStrategy):
    """ボリンジャーバンド戦略"""

    def __init__(
        self,
        data: pd.DataFrame,
        period: int = 20,
        std_dev: int = 2
    ):
        """
        Args:
            data: 株価データ
            period: 期間
            std_dev: 標準偏差の倍数
        """
        super().__init__(data)
        self.period = period
        self.std_dev = std_dev

    def generate_signals(self) -> pd.DataFrame:
        """
        ボリンジャーバンドの上下限でシグナル生成

        Returns:
            シグナル付きDataFrame
        """
        self.analyzer.add_bollinger_bands(self.period, self.std_dev)
        self.data = self.analyzer.data

        self.data['Signal'] = 0
        self.data['Position'] = 0

        # 下限タッチ（買い）、上限タッチ（売り）
        self.data.loc[self.data['Close'] <= self.data['BB_Low'], 'Signal'] = 1
        self.data.loc[self.data['Close'] >= self.data['BB_High'], 'Signal'] = -1

        # ポジション変化を検出
        self.data['Position'] = self.data['Signal'].diff()

        return self.data


class CompositeStrategy(TradingStrategy):
    """複合戦略（複数の指標を組み合わせ）"""

    def __init__(self, data: pd.DataFrame):
        """
        Args:
            data: 株価データ
        """
        super().__init__(data)

    def generate_signals(self) -> pd.DataFrame:
        """
        複数の指標を組み合わせてシグナル生成

        Returns:
            シグナル付きDataFrame
        """
        # すべての指標を計算
        self.analyzer.add_all_indicators()
        self.data = self.analyzer.data

        self.data['Signal'] = 0
        self.data['Position'] = 0

        # 買いシグナルの条件
        buy_conditions = (
            (self.data['SMA_20'] > self.data['SMA_50']) &  # 上昇トレンド
            (self.data['RSI_14'] < 40) &  # 売られすぎ
            (self.data['MACD'] > self.data['MACD_Signal'])  # MACDゴールデンクロス
        )

        # 売りシグナルの条件
        sell_conditions = (
            (self.data['SMA_20'] < self.data['SMA_50']) &  # 下降トレンド
            (self.data['RSI_14'] > 60) &  # 買われすぎ
            (self.data['MACD'] < self.data['MACD_Signal'])  # MACDデッドクロス
        )

        self.data.loc[buy_conditions, 'Signal'] = 1
        self.data.loc[sell_conditions, 'Signal'] = -1

        # ポジション変化を検出
        self.data['Position'] = self.data['Signal'].diff()

        return self.data


class StrategyFactory:
    """戦略ファクトリー"""

    @staticmethod
    def create_strategy(
        strategy_name: str,
        data: pd.DataFrame,
        **kwargs
    ) -> TradingStrategy:
        """
        戦略を生成

        Args:
            strategy_name: 戦略名
            data: 株価データ
            **kwargs: 戦略固有のパラメータ

        Returns:
            TradingStrategyインスタンス
        """
        strategies = {
            'ma_cross': MovingAverageCrossStrategy,
            'rsi': RSIStrategy,
            'macd': MACDStrategy,
            'bollinger': BollingerBandsStrategy,
            'composite': CompositeStrategy,
        }

        if strategy_name not in strategies:
            raise ValueError(f"Unknown strategy: {strategy_name}")

        return strategies[strategy_name](data, **kwargs)


if __name__ == "__main__":
    # テスト実行
    from data_fetcher import DataFetcher

    fetcher = DataFetcher()
    data = fetcher.fetch_stock_data("AAPL", period="1y")

    print("\n=== 移動平均クロス戦略 ===")
    strategy = StrategyFactory.create_strategy('ma_cross', data)
    signals = strategy.generate_signals()
    buy_signals = signals[signals['Position'] == 2]
    sell_signals = signals[signals['Position'] == -2]
    print(f"買いシグナル: {len(buy_signals)} 件")
    print(f"売りシグナル: {len(sell_signals)} 件")

    print("\n=== 複合戦略 ===")
    strategy = StrategyFactory.create_strategy('composite', data)
    signals = strategy.generate_signals()
    buy_signals = signals[signals['Position'] == 2]
    sell_signals = signals[signals['Position'] == -2]
    print(f"買いシグナル: {len(buy_signals)} 件")
    print(f"売りシグナル: {len(sell_signals)} 件")
