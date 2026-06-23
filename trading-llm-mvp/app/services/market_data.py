import yfinance as yf
import pandas as pd
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


# Mapa de tickers amigáveis
TICKER_MAP = {
    "dolar":  "BRL=X",
    "ibov":   "^BVSP",
    "BRL=X":  "BRL=X",
    "^BVSP":  "^BVSP",
}

# Período mínimo necessário por intervalo para calcular indicadores
PERIOD_MAP = {
    "1m":  "1d",
    "5m":  "5d",
    "15m": "5d",
    "30m": "1mo",
    "1h":  "1mo",
}


class MarketDataService:
    """
    Responsável por coletar dados OHLCV e preço atual
    via yfinance para qualquer ativo suportado.
    """

    def __init__(self, ticker: str, interval: str = "5m"):
        # Resolve alias amigável para ticker real
        self.ticker   = TICKER_MAP.get(ticker, ticker)
        self.interval = interval
        self.period   = PERIOD_MAP.get(interval, "5d")

    def fetch_ohlcv(self) -> pd.DataFrame:
        """
        Baixa candles históricos suficientes para
        calcular todos os indicadores técnicos.
        Retorna DataFrame com colunas OHLCV.
        """
        logger.info(f"Buscando OHLCV: {self.ticker} | {self.interval} | {self.period}")

        df = yf.download(
            tickers=self.ticker,
            period=self.period,
            interval=self.interval,
            progress=False,
            auto_adjust=True
        )

        if df.empty:
            raise ValueError(f"Nenhum dado retornado para o ticker '{self.ticker}'.")

        # Garante que o index seja datetime
        df.index = pd.to_datetime(df.index)

        # Flatten de MultiIndex de colunas (quando retorna com nível extra)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        logger.info(f"OHLCV coletado: {len(df)} candles")
        return df

    def get_current_price(self) -> dict:
        """Retorna o preço atual e timestamp do ativo."""
        ticker_obj = yf.Ticker(self.ticker)

        try:
            price = ticker_obj.fast_info.last_price
        except Exception:
            # Fallback: usa o último fechamento disponível
            df = self.fetch_ohlcv()
            price = float(df["Close"].iloc[-1])

        return {
            "ticker":    self.ticker,
            "price":     round(float(price), 4),
            "timestamp": datetime.now().isoformat()
        }
