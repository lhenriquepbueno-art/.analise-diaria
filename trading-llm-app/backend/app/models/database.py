"""
Banco de dados local SQLite para persistir:
- Análises geradas pelo LLM
- Resultados de backtest
- Score de acurácia das predições
"""
from sqlalchemy import (
    create_engine, Column, Integer, Float,
    String, DateTime, Boolean, Text, JSON
)
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from datetime import datetime

DATABASE_URL = "sqlite+aiosqlite:///data/trading.db"
SYNC_URL     = "sqlite:///data/trading.db"

# Engine síncrono para criação de tabelas
sync_engine = create_engine(SYNC_URL, echo=False)
SessionLocal = sessionmaker(bind=sync_engine)


class Base(DeclarativeBase):
    pass


class AnalysisRecord(Base):
    """
    Armazena cada análise gerada pelo LLM com os
    dados de mercado, predição e resultado real.
    """
    __tablename__ = "analysis_records"

    id               = Column(Integer, primary_key=True, index=True)
    ticker           = Column(String,  nullable=False, index=True)
    interval         = Column(String,  nullable=False)
    timestamp        = Column(DateTime, default=datetime.utcnow)

    # Snapshot de mercado no momento da análise
    current_price    = Column(Float)
    ema_9            = Column(Float)
    ema_21           = Column(Float)
    rsi              = Column(Float)
    macd             = Column(Float)
    trend_predicted  = Column(String)   # "ALTA" | "BAIXA" | "LATERAL"

    # Pontos operacionais extraídos da análise LLM
    entry_price      = Column(Float, nullable=True)
    stop_loss        = Column(Float, nullable=True)
    target_1         = Column(Float, nullable=True)
    target_2         = Column(Float, nullable=True)
    confidence       = Column(Float, nullable=True)  # 0-100

    # Análise completa (texto)
    analysis_text    = Column(Text)

    # Resultado real (preenchido pelo accuracy_tracker)
    actual_high      = Column(Float, nullable=True)
    actual_low       = Column(Float, nullable=True)
    actual_close     = Column(Float, nullable=True)
    trend_actual     = Column(String, nullable=True)
    hit_target_1     = Column(Boolean, nullable=True)
    hit_target_2     = Column(Boolean, nullable=True)
    hit_stop         = Column(Boolean, nullable=True)
    result           = Column(String, nullable=True)  # "WIN" | "LOSS" | "NEUTRAL"
    evaluated        = Column(Boolean, default=False)


class BacktestResult(Base):
    """Resultado consolidado de cada sessão de backtest."""
    __tablename__ = "backtest_results"

    id              = Column(Integer, primary_key=True, index=True)
    ticker          = Column(String,  nullable=False)
    interval        = Column(String,  nullable=False)
    start_date      = Column(String)
    end_date        = Column(String)
    total_trades    = Column(Integer)
    wins            = Column(Integer)
    losses          = Column(Integer)
    win_rate        = Column(Float)    # 0-100%
    avg_return      = Column(Float)    # % médio por trade
    total_return    = Column(Float)    # % acumulado
    sharpe_ratio    = Column(Float)
    max_drawdown    = Column(Float)
    profit_factor   = Column(Float)
    created_at      = Column(DateTime, default=datetime.utcnow)
    trades_detail   = Column(JSON)     # lista de trades individuais


def init_db():
    """Cria todas as tabelas se não existirem."""
    import os
    os.makedirs("data", exist_ok=True)
    Base.metadata.create_all(sync_engine)
    print("Banco de dados inicializado com sucesso.")
