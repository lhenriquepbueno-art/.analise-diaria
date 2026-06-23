from fastapi import APIRouter, HTTPException, BackgroundTasks
from app.models.schemas import (
    BacktestRequest, BacktestResponse, AccuracyStats
)
from app.services.backtest_engine  import BacktestEngine
from app.services.accuracy_tracker import AccuracyTracker
from app.services.finetune_service import FineTuneService
from app.models.database import SessionLocal, BacktestResult, init_db
import json, logging
from datetime import datetime

router = APIRouter(prefix="/api/v1", tags=["Backtest & Acurácia"])
logger = logging.getLogger(__name__)


# ── Backtest ──────────────────────────────────────────────────────────────────

@router.post("/backtest", response_model=BacktestResponse)
async def run_backtest(request: BacktestRequest):
    """
    Executa backtest completo com dados históricos reais.
    Retorna métricas de performance: win rate, Sharpe, drawdown, etc.
    """
    try:
        engine = BacktestEngine(
            ticker          = request.ticker,
            interval        = request.interval.value,
            start_date      = request.start_date,
            end_date        = request.end_date,
            initial_capital = request.initial_capital,
            risk_per_trade  = request.risk_per_trade
        )
        result = engine.run()

        # Persiste no banco
        _save_backtest(result)

        return result

    except ValueError as ve:
        raise HTTPException(422, detail=str(ve))
    except Exception as e:
        logger.error(f"Erro no backtest: {e}", exc_info=True)
        raise HTTPException(500, detail="Erro interno no backtest.")


def _save_backtest(result: BacktestResponse):
    db = SessionLocal()
    try:
        record = BacktestResult(
            ticker        = result.ticker,
            interval      = result.interval,
            start_date    = result.start_date,
            end_date      = result.end_date,
            total_trades  = result.total_trades,
            wins          = result.wins,
            losses        = result.losses,
            win_rate      = result.win_rate,
            avg_return    = result.avg_return,
            total_return  = result.total_return,
            sharpe_ratio  = result.sharpe_ratio,
            max_drawdown  = result.max_drawdown,
            profit_factor = result.profit_factor,
            trades_detail = [t.model_dump() for t in result.trades]
        )
        db.add(record)
        db.commit()
    finally:
        db.close()


@router.get("/backtest/history")
async def backtest_history():
    """Lista o histórico de backtests executados."""
    db = SessionLocal()
    records = db.query(BacktestResult).order_by(
        BacktestResult.created_at.desc()
    ).limit(20).all()
    db.close()

    return [
        {
            "id":           r.id,
            "ticker":       r.ticker,
            "interval":     r.interval,
            "period":       f"{r.start_date} → {r.end_date}",
            "win_rate":     r.win_rate,
            "total_return": r.total_return,
            "sharpe_ratio": r.sharpe_ratio,
            "max_drawdown": r.max_drawdown,
            "total_trades": r.total_trades,
            "created_at":   str(r.created_at)
        }
        for r in records
    ]


# ── Acurácia ──────────────────────────────────────────────────────────────────

@router.post("/accuracy/evaluate")
async def evaluate_pending(
    background_tasks: BackgroundTasks,
    hours_ago: int = 2
):
    """
    Dispara avaliação em background das análises pendentes.
    Compara predições do LLM com o resultado real do mercado.
    """
    tracker = AccuracyTracker()
    background_tasks.add_task(tracker.evaluate_pending, hours_ago)
    return {"status": "evaluation_started", "hours_ago": hours_ago}


@router.get("/accuracy/{ticker}", response_model=AccuracyStats)
async def get_accuracy(ticker: str):
    """Retorna estatísticas de acurácia do LLM para um ticker."""
    tracker = AccuracyTracker()
    return tracker.get_stats(ticker)


# ── Fine-tuning ───────────────────────────────────────────────────────────────

@router.post("/finetune/prepare")
async def prepare_finetune(min_confidence: float = 60.0):
    """Prepara o dataset JSONL para fine-tuning com as análises vencedoras."""
    try:
        svc   = FineTuneService()
        count = svc.prepare_dataset(min_confidence)
        return {
            "examples_generated": count,
            "output_file": "data/finetune/training_data.jsonl",
            "ready_to_train": count >= 10
        }
    except Exception as e:
        logger.error(f"Erro ao preparar dataset: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/finetune/start")
async def start_finetune():
    """
    ⚠️ Inicia o fine-tuning na OpenAI (gera custos).
    Execute somente após validar o dataset.
    """
    try:
        svc = FineTuneService()
        return svc.upload_and_start()
    except ValueError as ve:
        raise HTTPException(status_code=400, detail=str(ve))
    except FileNotFoundError as fnf:
        raise HTTPException(status_code=404, detail=str(fnf))
    except Exception as e:
        logger.error(f"Erro ao iniciar fine-tuning: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/finetune/status/{job_id}")
async def finetune_status(job_id: str):
    """Verifica o status de um job de fine-tuning."""
    svc = FineTuneService()
    return svc.check_job_status(job_id)


@router.get("/finetune/jobs")
async def list_finetune_jobs():
    """Lista todos os jobs de fine-tuning."""
    svc = FineTuneService()
    return svc.list_jobs()
