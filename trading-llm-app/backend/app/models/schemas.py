from pydantic import BaseModel, Field
from typing import Optional
from enum import Enum
from datetime import datetime


# ── Passo 1 e 2 (mantidos) ────────────────────────────────────────────────────

class IntervalEnum(str, Enum):
    one_min  = "1m"
    five_min = "5m"
    fifteen  = "15m"
    thirty   = "30m"
    one_hour = "1h"

class AnalysisRequest(BaseModel):
    ticker:   str           = Field(default="BRL=X")
    interval: IntervalEnum  = Field(default=IntervalEnum.five_min)

class MarketSnapshot(BaseModel):
    ticker:        str
    current_price: float
    timestamp:     str
    ema_9:         float
    ema_21:        float
    rsi:           float
    macd:          float
    macd_signal:   float
    bb_upper:      float
    bb_lower:      float
    bb_mid:        float
    support:       list[float]
    resistance:    list[float]
    trend:         str

class AnalysisResponse(BaseModel):
    status:          str
    record_id:       Optional[int] = None   # ← ID para rastreamento
    market_snapshot: MarketSnapshot
    analysis:        str
    disclaimer: str = (
        "⚠️ Esta análise é gerada por IA e NÃO constitui "
        "recomendação de investimento. Opere com responsabilidade."
    )


# ── NOVO: Backtest ─────────────────────────────────────────────────────────────

class BacktestRequest(BaseModel):
    ticker:     str           = Field(default="BRL=X")
    interval:   IntervalEnum  = Field(default=IntervalEnum.five_min)
    start_date: str           = Field(
        default="2024-01-01",
        description="Data inicial YYYY-MM-DD"
    )
    end_date: str             = Field(
        default="2024-12-31",
        description="Data final YYYY-MM-DD"
    )
    initial_capital: float    = Field(default=10000.0)
    risk_per_trade:  float    = Field(
        default=1.0,
        description="% do capital arriscado por trade"
    )

class TradeResult(BaseModel):
    entry_date:   str
    exit_date:    str
    direction:    str    # "LONG" | "SHORT"
    entry_price:  float
    exit_price:   float
    stop_loss:    float
    target:       float
    result:       str    # "WIN" | "LOSS" | "NEUTRAL"
    pnl_pct:      float  # % de retorno
    pnl_value:    float  # valor em R$

class BacktestResponse(BaseModel):
    ticker:         str
    interval:       str
    start_date:     str
    end_date:       str
    initial_capital: float
    final_capital:  float
    total_trades:   int
    wins:           int
    losses:         int
    win_rate:       float
    avg_return:     float
    total_return:   float
    sharpe_ratio:   float
    max_drawdown:   float
    profit_factor:  float
    trades:         list[TradeResult]


# ── NOVO: Acurácia ─────────────────────────────────────────────────────────────

class AccuracyStats(BaseModel):
    ticker:          str
    total_evaluated: int
    wins:            int
    losses:          int
    neutrals:        int
    win_rate:        float
    trend_accuracy:  float   # % acertos na direção
    avg_confidence:  float   # confiança média das análises
    target_1_hit:    float   # % vezes que alvo 1 foi atingido
    target_2_hit:    float   # % vezes que alvo 2 foi atingido
    stop_hit:        float   # % vezes que stop foi atingido
