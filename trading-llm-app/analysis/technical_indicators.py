import pandas as pd
import numpy as np

class TechnicalAnalysis:
    \"\"\"
    Calcula os principais indicadores para day trade:
    - Médias Móveis (SMA, EMA)
    - RSI, MACD, Bandas de Bollinger
    - Suporte e Resistência
    - Volume Profile
    \"\"\"

    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()

    def add_ema(self, periods: list =) -> pd.DataFrame:
        \"\"\"Exponential Moving Average\"\"\"
        for p in periods:
            self.df[f"EMA_{p}"] = self.df["Close"].ewm(span=p).mean()
        return self.df

    def add_rsi(self, period: int = 14) -> pd.DataFrame:
        \"\"\"Relative Strength Index\"\"\"
        delta = self.df["Close"].diff()
        gain = delta.clip(lower=0).rolling(period).mean()
        loss = -delta.clip(upper=0).rolling(period).mean()
        rs = gain / loss
        self.df["RSI"] = 100 - (100 / (1 + rs))
        return self.df

    def add_macd(self) -> pd.DataFrame:
        \"\"\"MACD - Moving Average Convergence Divergence\"\"\"
        ema_12 = self.df["Close"].ewm(span=12).mean()
        ema_26 = self.df["Close"].ewm(span=26).mean()
        self.df["MACD"] = ema_12 - ema_26
        self.df["MACD_Signal"] = self.df["MACD"].ewm(span=9).mean()
        self.df["MACD_Hist"] = self.df["MACD"] - self.df["MACD_Signal"]
        return self.df

    def add_bollinger_bands(self, period: int = 20) -> pd.DataFrame:
        \"\"\"Bandas de Bollinger para identificar volatilidade\"\"\"
        sma = self.df["Close"].rolling(period).mean()
        std = self.df["Close"].rolling(period).std()
        self.df["BB_Upper"] = sma + (2 * std)
        self.df["BB_Lower"] = sma - (2 * std)
        self.df["BB_Mid"] = sma
        return self.df

    def get_support_resistance(self, window: int = 10) -> dict:
        \"\"\"Identifica zonas de suporte e resistência\"\"\"
        highs = self.df["High"].rolling(window, center=True).max()
        lows  = self.df["Low"].rolling(window, center=True).min()
        resistance = highs[highs == self.df["High"]].dropna().tail(3).tolist()
        support    = lows[lows == self.df["Low"]].dropna().tail(3).tolist()
        return {"resistance": resistance, "support": support}

    def get_full_analysis(self) -> pd.DataFrame:
        \"\"\"Aplica todos os indicadores de uma vez\"\"\"
        self.add_ema()
        self.add_rsi()
        self.add_macd()
        self.add_bollinger_bands()
        return self.df
