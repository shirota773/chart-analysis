"""
株価データ取得モジュール
Yahoo Financeから株価データを取得
"""
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional


class DataFetcher:
    """株価データを取得するクラス"""

    def __init__(self):
        self.data = None

    def fetch_stock_data(
        self,
        symbol: str,
        period: str = "1y",
        interval: str = "1d",
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        """
        株価データを取得

        Args:
            symbol: 銘柄コード (例: "AAPL", "7203.T" for トヨタ)
            period: 期間 ("1d", "5d", "1mo", "3mo", "6mo", "1y", "2y", "5y", "10y", "ytd", "max")
            interval: 間隔 ("1m", "2m", "5m", "15m", "30m", "60m", "90m", "1h", "1d", "5d", "1wk", "1mo", "3mo")
            start_date: 開始日 (YYYY-MM-DD)
            end_date: 終了日 (YYYY-MM-DD)

        Returns:
            株価データのDataFrame
        """
        try:
            ticker = yf.Ticker(symbol)

            if start_date and end_date:
                self.data = ticker.history(start=start_date, end=end_date, interval=interval)
            else:
                self.data = ticker.history(period=period, interval=interval)

            if self.data.empty:
                raise ValueError(f"データが取得できませんでした: {symbol}")

            print(f"✓ {symbol} のデータを取得しました ({len(self.data)} 件)")
            return self.data

        except Exception as e:
            print(f"✗ データ取得エラー: {e}")
            raise

    def get_current_price(self, symbol: str) -> float:
        """
        現在の株価を取得

        Args:
            symbol: 銘柄コード

        Returns:
            現在の株価
        """
        try:
            ticker = yf.Ticker(symbol)
            data = ticker.history(period="1d", interval="1m")
            if data.empty:
                raise ValueError(f"価格データが取得できませんでした: {symbol}")
            return data['Close'].iloc[-1]
        except Exception as e:
            print(f"✗ 現在価格取得エラー: {e}")
            raise

    def get_stock_info(self, symbol: str) -> dict:
        """
        銘柄情報を取得

        Args:
            symbol: 銘柄コード

        Returns:
            銘柄情報の辞書
        """
        try:
            ticker = yf.Ticker(symbol)
            return ticker.info
        except Exception as e:
            print(f"✗ 銘柄情報取得エラー: {e}")
            raise

    def save_to_csv(self, filename: str):
        """
        データをCSVファイルに保存

        Args:
            filename: 保存先ファイル名
        """
        if self.data is not None:
            self.data.to_csv(filename)
            print(f"✓ データを保存しました: {filename}")
        else:
            print("✗ 保存するデータがありません")

    def load_from_csv(self, filename: str) -> pd.DataFrame:
        """
        CSVファイルからデータを読み込み

        Args:
            filename: 読み込むファイル名

        Returns:
            株価データのDataFrame
        """
        try:
            self.data = pd.read_csv(filename, index_col=0, parse_dates=True)
            print(f"✓ データを読み込みました: {filename}")
            return self.data
        except Exception as e:
            print(f"✗ データ読み込みエラー: {e}")
            raise


if __name__ == "__main__":
    # テスト実行
    fetcher = DataFetcher()

    # 日本株の例: トヨタ自動車
    print("\n=== トヨタ自動車 (7203.T) ===")
    data = fetcher.fetch_stock_data("7203.T", period="6mo", interval="1d")
    print(data.head())
    print(f"\n最新の終値: {data['Close'].iloc[-1]:.2f} 円")

    # 米国株の例: Apple
    print("\n=== Apple (AAPL) ===")
    data = fetcher.fetch_stock_data("AAPL", period="6mo", interval="1d")
    print(data.head())
    print(f"\n最新の終値: ${data['Close'].iloc[-1]:.2f}")
