import yfinance as yf
import pandas as pd
from datetime import datetime

class MarketDataCollector:
    \"\"\"
    Coleta dados de mercado em tempo real para day trade.
    Ativos: WDON26 (Minidólar), WINQ26 (Mini-índice), etc.
    \"\"\"

    def __init__(self, ticker: str, interval: str = "5m"):
        self.ticker = ticker
        self.interval = interval

    def get_ohlcv(self, period: str = "1d") -> pd.DataFrame:
        \"\"\"Retorna dados OHLCV (Open, High, Low, Close, Volume)\"\"\"
        df = yf.download(
            self.ticker,
            period=period,
            interval=self.interval,
            progress=False
        )
        return df

    def get_current_price(self) -> dict:
        ticker = yf.Ticker(self.ticker)
        info = ticker.fast_info
        return {
            "ticker": self.ticker,
            "price": info.last_price,
            "timestamp": datetime.now().isoformat()
        }
