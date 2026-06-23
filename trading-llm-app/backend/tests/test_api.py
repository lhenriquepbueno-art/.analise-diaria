"""
Testes de integração para as rotas da API.
Usa TestClient do FastAPI + banco em memória.
"""
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from app.main import app

client = TestClient(app)


# ── Health Check ──────────────────────────────────────────────────────────────

def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "online"


# ── Análise ───────────────────────────────────────────────────────────────────

@patch("app.services.market_data.MarketDataService.get_snapshot")
@patch("app.services.llm_engine.LLMEngine.generate_analysis")
def test_analysis_success(mock_llm, mock_market):
    mock_market.return_value = {
        "ticker": "BRL=X", "current_price": 5.12,
        "timestamp": "2024-01-01 10:00:00",
        "ema_9": 5.10, "ema_21": 5.08,
        "rsi": 55.3, "macd": 0.002, "macd_signal": 0.001,
        "bb_upper": 5.20, "bb_lower": 5.00, "bb_mid": 5.10,
        "support": [5.05, 5.00], "resistance": [5.15, 5.20],
        "trend": "ALTA"
    }
    mock_llm.return_value = "📊 Análise mock: Tendência de alta confirmada."

    response = client.post("/api/v1/analysis", json={
        "ticker": "BRL=X",
        "interval": "5m"
    })

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "success"
    assert "analysis" in data
    assert "market_snapshot" in data


def test_analysis_invalid_interval():
    response = client.post("/api/v1/analysis", json={
        "ticker": "BRL=X",
        "interval": "99x"   # inválido
    })
    assert response.status_code == 422


# ── Backtest ──────────────────────────────────────────────────────────────────

@patch("app.services.backtest_engine.BacktestEngine.run")
def test_backtest_success(mock_run):
    from app.models.schemas import BacktestResponse
    mock_run.return_value = BacktestResponse(
        ticker="BRL=X", interval="1h",
        start_date="2024-01-01", end_date="2024-12-31",
        initial_capital=10000.0, final_capital=11500.0,
        total_trades=42, wins=28, losses=14,
        win_rate=66.7, avg_return=0.35,
        total_return=15.0, sharpe_ratio=1.8,
        max_drawdown=-5.2, profit_factor=2.1, trades=[]
    )

    response = client.post("/api/v1/backtest", json={
        "ticker": "BRL=X", "interval": "1h",
        "start_date": "2024-01-01", "end_date": "2024-12-31",
        "initial_capital": 10000, "risk_per_trade": 1.0
    })

    assert response.status_code == 200
    data = response.json()
    assert data["win_rate"] == 66.7
    assert data["total_trades"] == 42


# ── Acurácia ──────────────────────────────────────────────────────────────────

@patch("app.services.accuracy_tracker.AccuracyTracker.get_stats")
def test_accuracy_stats(mock_stats):
    from app.models.schemas import AccuracyStats
    mock_stats.return_value = AccuracyStats(
        ticker="BRL=X", total_evaluated=100,
        wins=68, losses=22, neutrals=10,
        win_rate=68.0, trend_accuracy=72.0,
        avg_confidence=74.5, target_1_hit=65.0,
        target_2_hit=40.0, stop_hit=22.0
    )

    response = client.get("/api/v1/accuracy/BRL=X")
    assert response.status_code == 200
    data = response.json()
    assert data["win_rate"] == 68.0
    assert data["trend_accuracy"] == 72.0
