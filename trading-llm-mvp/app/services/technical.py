import pandas as pd
import numpy as np
from app.models.schemas import MarketSnapshot
import logging

logger = logging.getLogger(__name__)


class TechnicalAnalysisService:
    """
    Calcula os principais indicadores técnicos para day trade:
    EMA 9/21, RSI, MACD, Bandas de Bollinger, Suporte e Resistência.
    Também define a tendência predominante do momento.
    """

    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self._validate()

    def _validate(self):
        required = ["Open", "High", "Low", "Close", "Volume"]
        missing  = [c for c in required if c not in self.df.columns]
        if missing:
            raise ValueError(f"Colunas ausentes no DataFrame: {missing}")

    # ── Indicadores ──────────────────────────────────────────────────────

    def _add_ema(self):
        self.df["EMA_9"]  = self.df["Close"].ewm(span=9,  adjust=False).mean()
        self.df["EMA_21"] = self.df["Close"].ewm(span=21, adjust=False).mean()

    def _add_rsi(self, period: int = 14):
        delta = self.df["Close"].diff()
        gain  = delta.clip(lower=0).rolling(period).mean()
        loss  = (-delta.clip(upper=0)).rolling(period).mean()
        rs    = gain / loss.replace(0, np.nan)
        self.df["RSI"] = 100 - (100 / (1 + rs))

    def _add_macd(self):
        ema_12 = self.df["Close"].ewm(span=12, adjust=False).mean()
        ema_26 = self.df["Close"].ewm(span=26, adjust=False).mean()
        self.df["MACD"]        = ema_12 - ema_26
        self.df["MACD_Signal"] = self.df["MACD"].ewm(span=9, adjust=False).mean()

    def _add_bollinger(self, period: int = 20):
        sma = self.df["Close"].rolling(period).mean()
        std = self.df["Close"].rolling(period).std()
        self.df["BB_Upper"] = sma + (2 * std)
        self.df["BB_Lower"] = sma - (2 * std)
        self.df["BB_Mid"]   = sma

    # ── Suporte e Resistência ─────────────────────────────────────────────

    def _get_support_resistance(self, window: int = 10) -> dict:
        """
        Identifica os 3 níveis mais recentes de suporte (mínimas locais)
        e resistência (máximas locais) usando janela deslizante.
        """
        highs = self.df["High"]
        lows  = self.df["Low"]

        resistance_levels = []
        support_levels    = []

        for i in range(window, len(self.df) - window):
            if highs.iloc[i] == highs.iloc[i-window:i+window].max():
                resistance_levels.append(round(float(highs.iloc[i]), 4))
            if lows.iloc[i] == lows.iloc[i-window:i+window].min():
                support_levels.append(round(float(lows.iloc[i]), 4))

        # Retorna os 3 mais recentes de cada
        return {
            "resistance": list(dict.fromkeys(resistance_levels))[-3:],
            "support":    list(dict.fromkeys(support_levels))[-3:]
        }

    # ── Tendência ─────────────────────────────────────────────────────────

    def _define_trend(self, last: pd.Series) -> str:
        """
        Define tendência com base em:
        - Posição da EMA 9 vs EMA 21
        - RSI acima ou abaixo de 50
        - MACD vs Signal
        """
        signals = []

        # EMA crossover
        if last["EMA_9"] > last["EMA_21"]:
            signals.append(1)
        elif last["EMA_9"] < last["EMA_21"]:
            signals.append(-1)
        else:
            signals.append(0)

        # RSI
        if last["RSI"] > 55:
            signals.append(1)
        elif last["RSI"] < 45:
            signals.append(-1)
        else:
            signals.append(0)

        # MACD
        if last["MACD"] > last["MACD_Signal"]:
            signals.append(1)
        else:
            signals.append(-1)

        score = sum(signals)

        if score >= 2:
            return "ALTA"
        elif score <= -2:
            return "BAIXA"
        else:
            return "LATERAL"

    # ── Snapshot Final ────────────────────────────────────────────────────

    def get_snapshot(self, ticker: str, current_price: float, timestamp: str) -> MarketSnapshot:
        """
        Executa todos os indicadores e retorna o snapshot
        completo do mercado pronto para enviar ao LLM.
        """
        self._add_ema()
        self._add_rsi()
        self._add_macd()
        self._add_bollinger()

        sr   = self._get_support_resistance()
        last = self.df.iloc[-1]

        def safe(val) -> float:
            return round(float(val), 4) if pd.notna(val) else 0.0

        trend = self._define_trend(last)

        logger.info(f"Snapshot gerado | Tendência: {trend} | RSI: {safe(last['RSI'])}")

        return MarketSnapshot(
            ticker        = ticker,
            current_price = current_price,
            timestamp     = timestamp,
            ema_9         = safe(last["EMA_9"]),
            ema_21        = safe(last["EMA_21"]),
            rsi           = safe(last["RSI"]),
            macd          = safe(last["MACD"]),
            macd_signal   = safe(last["MACD_Signal"]),
            bb_upper      = safe(last["BB_Upper"]),
            bb_lower      = safe(last["BB_Lower"]),
            bb_mid        = safe(last["BB_Mid"]),
            support       = sr["support"],
            resistance    = sr["resistance"],
            trend         = trend
        )
