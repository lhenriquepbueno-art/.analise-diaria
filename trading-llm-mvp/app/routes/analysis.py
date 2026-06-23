from fastapi import APIRouter, HTTPException
from app.models.schemas import AnalysisRequest, AnalysisResponse
from app.services.market_data import MarketDataService
from app.services.technical import TechnicalAnalysisService
from app.services.llm_engine import LLMAnalysisEngine
from app.core.config import settings
import logging

router = APIRouter(prefix="/api/v1", tags=["Análise"])
logger = logging.getLogger(__name__)


@router.post("/analysis", response_model=AnalysisResponse)
async def get_analysis(request: AnalysisRequest):
    """
    Endpoint principal: recebe ticker + intervalo,
    coleta dados, calcula indicadores e retorna
    análise completa gerada pelo LLM.
    """
    try:
        # ── 1. Coleta dados de mercado ──────────────────────────
        market_svc = MarketDataService(
            ticker=request.ticker,
            interval=request.interval.value
        )
        df             = market_svc.fetch_ohlcv()
        current        = market_svc.get_current_price()

        # ── 2. Calcula indicadores técnicos ─────────────────────
        ta_svc   = TechnicalAnalysisService(df)
        snapshot = ta_svc.get_snapshot(
            ticker        = current["ticker"],
            current_price = current["price"],
            timestamp     = current["timestamp"]
        )

        # ── 3. Gera análise com LLM ─────────────────────────────
        llm      = LLMAnalysisEngine(api_key=settings.OPENAI_API_KEY)
        analysis = llm.generate(snapshot)

        return AnalysisResponse(
            status          = "success",
            market_snapshot = snapshot,
            analysis        = analysis
        )

    except ValueError as ve:
        logger.warning(f"Erro de validação: {ve}")
        raise HTTPException(status_code=422, detail=str(ve))

    except Exception as e:
        logger.error(f"Erro inesperado: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Erro interno ao gerar análise.")


@router.get("/tickers", tags=["Utilitários"])
async def list_tickers():
    """Lista os tickers suportados pelo MVP."""
    return {
        "tickers": [
            {"symbol": "BRL=X",  "name": "Dólar Comercial (USD/BRL)"},
            {"symbol": "^BVSP",  "name": "Ibovespa"},
            {"symbol": "dolar",  "name": "Alias → BRL=X"},
            {"symbol": "ibov",   "name": "Alias → ^BVSP"},
        ]
    }
