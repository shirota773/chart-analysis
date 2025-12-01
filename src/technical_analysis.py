"""
テクニカル分析モジュール
移動平均線、RSI、MACD、ボリンジャーバンドなどの指標を計算
"""
import pandas as pd
import numpy as np
from ta.trend import SMAIndicator, EMAIndicator, MACD
from ta.momentum import RSIIndicator, StochasticOscillator
from ta.volatility import BollingerBands, AverageTrueRange


class TechnicalAnalyzer:
    """テクニカル指標を計算するクラス"""

    def __init__(self, data: pd.DataFrame):
        """
        Args:
            data: 株価データ (Open, High, Low, Close, Volume)
        """
        self.data = data.copy()

    def add_sma(self, period: int = 20, column: str = 'Close') -> pd.DataFrame:
        """
        単純移動平均線（SMA）を追加

        Args:
            period: 期間
            column: 計算対象の列

        Returns:
            SMAを追加したDataFrame
        """
        indicator = SMAIndicator(close=self.data[column], window=period)
        self.data[f'SMA_{period}'] = indicator.sma_indicator()
        return self.data

    def add_ema(self, period: int = 20, column: str = 'Close') -> pd.DataFrame:
        """
        指数移動平均線（EMA）を追加

        Args:
            period: 期間
            column: 計算対象の列

        Returns:
            EMAを追加したDataFrame
        """
        indicator = EMAIndicator(close=self.data[column], window=period)
        self.data[f'EMA_{period}'] = indicator.ema_indicator()
        return self.data

    def add_macd(
        self,
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9
    ) -> pd.DataFrame:
        """
        MACD（移動平均収束拡散法）を追加

        Args:
            fast_period: 短期EMA期間
            slow_period: 長期EMA期間
            signal_period: シグナル線期間

        Returns:
            MACDを追加したDataFrame
        """
        indicator = MACD(
            close=self.data['Close'],
            window_fast=fast_period,
            window_slow=slow_period,
            window_sign=signal_period
        )
        self.data['MACD'] = indicator.macd()
        self.data['MACD_Signal'] = indicator.macd_signal()
        self.data['MACD_Diff'] = indicator.macd_diff()
        return self.data

    def add_rsi(self, period: int = 14) -> pd.DataFrame:
        """
        RSI（相対力指数）を追加

        Args:
            period: 期間

        Returns:
            RSIを追加したDataFrame
        """
        indicator = RSIIndicator(close=self.data['Close'], window=period)
        self.data[f'RSI_{period}'] = indicator.rsi()
        return self.data

    def add_bollinger_bands(self, period: int = 20, std_dev: int = 2) -> pd.DataFrame:
        """
        ボリンジャーバンドを追加

        Args:
            period: 期間
            std_dev: 標準偏差の倍数

        Returns:
            ボリンジャーバンドを追加したDataFrame
        """
        indicator = BollingerBands(
            close=self.data['Close'],
            window=period,
            window_dev=std_dev
        )
        self.data['BB_High'] = indicator.bollinger_hband()
        self.data['BB_Mid'] = indicator.bollinger_mavg()
        self.data['BB_Low'] = indicator.bollinger_lband()
        self.data['BB_Width'] = indicator.bollinger_wband()
        return self.data

    def add_stochastic(
        self,
        period: int = 14,
        smooth_period: int = 3
    ) -> pd.DataFrame:
        """
        ストキャスティクスを追加

        Args:
            period: 期間
            smooth_period: 平滑化期間

        Returns:
            ストキャスティクスを追加したDataFrame
        """
        indicator = StochasticOscillator(
            high=self.data['High'],
            low=self.data['Low'],
            close=self.data['Close'],
            window=period,
            smooth_window=smooth_period
        )
        self.data['Stoch_K'] = indicator.stoch()
        self.data['Stoch_D'] = indicator.stoch_signal()
        return self.data

    def add_atr(self, period: int = 14) -> pd.DataFrame:
        """
        ATR（平均真の範囲）を追加

        Args:
            period: 期間

        Returns:
            ATRを追加したDataFrame
        """
        indicator = AverageTrueRange(
            high=self.data['High'],
            low=self.data['Low'],
            close=self.data['Close'],
            window=period
        )
        self.data[f'ATR_{period}'] = indicator.average_true_range()
        return self.data

    def add_all_indicators(self) -> pd.DataFrame:
        """
        すべての主要指標を追加

        Returns:
            すべての指標を追加したDataFrame
        """
        self.add_sma(period=5)
        self.add_sma(period=20)
        self.add_sma(period=50)
        self.add_ema(period=12)
        self.add_ema(period=26)
        self.add_macd()
        self.add_rsi()
        self.add_bollinger_bands()
        self.add_stochastic()
        self.add_atr()
        return self.data

    def get_trend_signal(self) -> str:
        """
        トレンドシグナルを取得

        Returns:
            'bullish' (上昇), 'bearish' (下降), 'neutral' (中立)
        """
        if 'SMA_20' not in self.data.columns:
            self.add_sma(20)
        if 'SMA_50' not in self.data.columns:
            self.add_sma(50)

        latest = self.data.iloc[-1]
        close_price = latest['Close']
        sma_20 = latest['SMA_20']
        sma_50 = latest['SMA_50']

        if close_price > sma_20 > sma_50:
            return 'bullish'
        elif close_price < sma_20 < sma_50:
            return 'bearish'
        else:
            return 'neutral'

    def get_rsi_signal(self, oversold: int = 30, overbought: int = 70) -> str:
        """
        RSIシグナルを取得

        Args:
            oversold: 売られすぎ閾値
            overbought: 買われすぎ閾値

        Returns:
            'oversold' (売られすぎ), 'overbought' (買われすぎ), 'neutral' (中立)
        """
        if 'RSI_14' not in self.data.columns:
            self.add_rsi()

        latest_rsi = self.data['RSI_14'].iloc[-1]

        if latest_rsi < oversold:
            return 'oversold'
        elif latest_rsi > overbought:
            return 'overbought'
        else:
            return 'neutral'

    def get_macd_signal(self) -> str:
        """
        MACDシグナルを取得

        Returns:
            'bullish' (買いシグナル), 'bearish' (売りシグナル), 'neutral' (中立)
        """
        if 'MACD' not in self.data.columns:
            self.add_macd()

        latest = self.data.iloc[-1]
        previous = self.data.iloc[-2]

        macd_current = latest['MACD']
        signal_current = latest['MACD_Signal']
        macd_previous = previous['MACD']
        signal_previous = previous['MACD_Signal']

        # ゴールデンクロス
        if macd_previous < signal_previous and macd_current > signal_current:
            return 'bullish'
        # デッドクロス
        elif macd_previous > signal_previous and macd_current < signal_current:
            return 'bearish'
        else:
            return 'neutral'

    def get_analysis_summary(self) -> dict:
        """
        分析サマリーを取得

        Returns:
            分析結果の辞書
        """
        self.add_all_indicators()

        latest = self.data.iloc[-1]

        summary = {
            'date': latest.name,
            'close': latest['Close'],
            'trend': self.get_trend_signal(),
            'rsi_signal': self.get_rsi_signal(),
            'macd_signal': self.get_macd_signal(),
            'rsi_value': latest['RSI_14'],
            'macd': latest['MACD'],
            'macd_signal': latest['MACD_Signal'],
            'sma_20': latest['SMA_20'],
            'sma_50': latest['SMA_50'],
            'bb_high': latest['BB_High'],
            'bb_low': latest['BB_Low'],
        }

        return summary


if __name__ == "__main__":
    # テスト実行
    from data_fetcher import DataFetcher

    fetcher = DataFetcher()
    data = fetcher.fetch_stock_data("AAPL", period="6mo")

    analyzer = TechnicalAnalyzer(data)
    analyzer.add_all_indicators()

    print("\n=== テクニカル分析結果 ===")
    summary = analyzer.get_analysis_summary()
    for key, value in summary.items():
        print(f"{key}: {value}")
