from fastapi import APIRouter, HTTPException
from app.models.schemas import AnalysisRequest, AnalysisResponse, MarketSnapshot
from app.services.market_data import MarketDataService
from app.services.technical import TechnicalAnalysisService
from app.services.llm_engine import LLMAnalysisEngine
from app.services.rag_service import RAGService
from app.core.config import settings
from app.models.database import SessionLocal, AnalysisRecord
import logging
import re
from datetime import datetime

router = APIRouter(prefix="/api/v1", tags=["Análise"])
logger = logging.getLogger(__name__)


# ── RAG singleton (inicializado uma vez na primeira requisição) ────────────────

_rag_service: RAGService | None = None


def _get_rag() -> RAGService | None:
    """
    Retorna o RAGService singleton.
    Retorna None silenciosamente se OPENAI_API_KEY não estiver configurada
    ou se o vector store não existir — sem crashar a análise.
    """
    global _rag_service
    if _rag_service is not None:
        return _rag_service

    if not settings.OPENAI_API_KEY:
        logger.warning("RAG desativado: OPENAI_API_KEY não configurada.")
        return None

    try:
        svc = RAGService(api_key=settings.OPENAI_API_KEY)
        if svc.is_ready():
            _rag_service = svc
            logger.info("✅ RAGService inicializado e pronto.")
        else:
            logger.warning("⚠️ RAGService inicializado mas vector store não encontrado.")
    except Exception as e:
        logger.error(f"Erro ao inicializar RAGService: {e}")

    return _rag_service


def _build_rag_query(snapshot: MarketSnapshot) -> str:
    """
    Monta uma query semântica a partir do snapshot para busca no vector store.
    Ex: "tendência de alta BRL=X RSI 58 EMA crossover MACD positivo"
    """
    trend_pt = {"ALTA": "tendência de alta", "BAIXA": "tendência de baixa"}.get(
        snapshot.trend, "mercado lateral"
    )
    rsi_desc = (
        "RSI sobrecomprado" if snapshot.rsi > 70
        else "RSI sobrevendido" if snapshot.rsi < 30
        else f"RSI neutro {snapshot.rsi:.0f}"
    )
    ema_desc = (
        "EMA crossover altista" if snapshot.ema_9 > snapshot.ema_21
        else "EMA crossover baixista"
    )
    macd_desc = (
        "MACD positivo acima do sinal" if snapshot.macd > snapshot.macd_signal
        else "MACD negativo abaixo do sinal"
    )
    return (
        f"{trend_pt} {snapshot.ticker} {rsi_desc} {ema_desc} {macd_desc} "
        f"day trade scalp estratégia operacional"
    )


# ── Extração de pontos operacionais do texto do LLM ───────────────────────────

def extract_operational_points(text: str, snapshot: MarketSnapshot):
    entry      = snapshot.current_price
    stop       = snapshot.support[0]      if snapshot.support     else entry * 0.995
    t1         = snapshot.resistance[0]   if snapshot.resistance  else entry * 1.005
    t2         = snapshot.resistance[-1]  if snapshot.resistance  else entry * 1.012
    confidence = 75.0

    try:
        normalized = text.replace("**", "")

        entry_match = re.search(r'(?:Entrada|Entry):\s*([\d\.,]+)', normalized, re.IGNORECASE)
        if entry_match:
            try: entry = float(entry_match.group(1).replace(",", "."))
            except ValueError: pass

        stop_match = re.search(r'(?:Stop Loss|Stop):\s*([\d\.,]+)', normalized, re.IGNORECASE)
        if stop_match:
            try: stop = float(stop_match.group(1).replace(",", "."))
            except ValueError: pass

        t1_match = re.search(r'(?:Alvo 1|Target 1):\s*([\d\.,]+)', normalized, re.IGNORECASE)
        if t1_match:
            try: t1 = float(t1_match.group(1).replace(",", "."))
            except ValueError: pass

        t2_match = re.search(r'(?:Alvo 2|Target 2):\s*([\d\.,]+)', normalized, re.IGNORECASE)
        if t2_match:
            try: t2 = float(t2_match.group(1).replace(",", "."))
            except ValueError: pass

        conf_section = re.search(
            r'(?:Confiança|Confidence|Confianca)[\s\S]*?(\d+)\s*%', normalized, re.IGNORECASE
        )
        if conf_section:
            confidence = float(conf_section.group(1))
        else:
            conf_match = re.search(r'(\d+)\s*%', normalized)
            if conf_match:
                confidence = float(conf_match.group(1))

    except Exception as e:
        logger.warning(f"Erro ao extrair pontos operacionais com regex: {e}")

    return entry, stop, t1, t2, confidence


# ── Endpoint principal ────────────────────────────────────────────────────────

@router.post("/analysis", response_model=AnalysisResponse)
async def get_analysis(request: AnalysisRequest):
    try:
        # 1. Dados de mercado
        market_svc = MarketDataService(ticker=request.ticker, interval=request.interval.value)
        df         = market_svc.fetch_ohlcv()
        current    = market_svc.get_current_price()

        # 2. Indicadores técnicos
        ta_svc   = TechnicalAnalysisService(df)
        snapshot = ta_svc.get_snapshot(
            ticker        = current["ticker"],
            current_price = current["price"],
            timestamp     = current["timestamp"]
        )

        # 3. RAG — recupera contexto relevante da base de conhecimento
        rag_context = ""
        rag = _get_rag()
        if rag:
            try:
                query       = _build_rag_query(snapshot)
                rag_context = rag.retrieve(query, k=4)
                logger.info(f"RAG: contexto recuperado ({len(rag_context)} chars) para {snapshot.ticker}")
            except Exception as e:
                logger.warning(f"⚠️ RAG falhou silenciosamente: {e}")

        # 4. LLM — análise com contexto RAG injetado
        llm      = LLMAnalysisEngine(api_key=settings.GEMINI_API_KEY)
        analysis = llm.generate(snapshot, rag_context=rag_context)

        # 5. Extrai pontos operacionais da análise textual
        entry, stop, t1, t2, confidence = extract_operational_points(analysis, snapshot)

        # 6. Persiste no banco
        try:
            record_time = datetime.fromisoformat(snapshot.timestamp)
        except Exception:
            record_time = datetime.utcnow()

        db = SessionLocal()
        record = AnalysisRecord(
            ticker           = snapshot.ticker,
            interval         = request.interval.value,
            timestamp        = record_time,
            current_price    = snapshot.current_price,
            ema_9            = snapshot.ema_9,
            ema_21           = snapshot.ema_21,
            rsi              = snapshot.rsi,
            macd             = snapshot.macd,
            trend_predicted  = snapshot.trend,
            entry_price      = entry,
            stop_loss        = stop,
            target_1         = t1,
            target_2         = t2,
            confidence       = confidence,
            analysis_text    = analysis,
            evaluated        = False
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        record_id = record.id
        db.close()

        return AnalysisResponse(
            status          = "success",
            record_id       = record_id,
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
    return {
        "tickers": [
            {"symbol": "BRL=X",  "name": "Dólar Comercial (USD/BRL)"},
            {"symbol": "^BVSP",  "name": "Ibovespa"},
        ]
    }
