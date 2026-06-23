from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum


class IntervalEnum(str, Enum):
    one_min   = "1m"
    five_min  = "5m"
    fifteen   = "15m"
    thirty    = "30m"
    one_hour  = "1h"


class AnalysisRequest(BaseModel):
    ticker: str = Field(
        default="BRL=X",
        description="Ticker do ativo. Ex: BRL=X (Dólar), ^BVSP (Ibovespa)"
    )
    interval: IntervalEnum = Field(
        default=IntervalEnum.five_min,
        description="Intervalo do candle"
    )

    class Config:
        json_schema_extra = {
            "example": {
                "ticker": "BRL=X",
                "interval": "5m"
            }
        }


class MarketSnapshot(BaseModel):
    ticker: str
    current_price: float
    timestamp: str
    ema_9: float
    ema_21: float
    rsi: float
    macd: float
    macd_signal: float
    bb_upper: float
    bb_lower: float
    bb_mid: float
    support: list[float]
    resistance: list[float]
    trend: str  # "ALTA" | "BAIXA" | "LATERAL"


class AnalysisResponse(BaseModel):
    status: str
    market_snapshot: MarketSnapshot
    analysis: str
    disclaimer: str = (
        "⚠️ Esta análise é gerada por IA e NÃO constitui "
        "recomendação de investimento. Opere com responsabilidade."
    )
