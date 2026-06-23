from fastapi import APIRouter, HTTPException
from app.models.schemas import AnalysisRequest, AnalysisResponse, MarketSnapshot
from app.services.market_data import MarketDataService
from app.services.technical import TechnicalAnalysisService
from app.services.llm_engine import LLMAnalysisEngine
from app.core.config import settings
from app.models.database import SessionLocal, AnalysisRecord
import logging
import re
from datetime import datetime

router = APIRouter(prefix="/api/v1", tags=["Análise"])
logger = logging.getLogger(__name__)


def extract_operational_points(text: str, snapshot: MarketSnapshot):
    # Default values from snapshot just in case parsing fails
    entry = snapshot.current_price
    stop = snapshot.support[0] if snapshot.support else entry * 0.995
    t1 = snapshot.resistance[0] if snapshot.resistance else entry * 1.005
    t2 = snapshot.resistance[-1] if snapshot.resistance else entry * 1.012
    confidence = 75.0
    
    try:
        # Normalize text by removing asterisks (bold markdown)
        normalized = text.replace("**", "")
        
        # Extract entry price (e.g. Entrada: 5.1410)
        entry_match = re.search(r'(?:Entrada|Entry):\s*([\d\.,]+)', normalized, re.IGNORECASE)
        if entry_match:
            val_str = entry_match.group(1).replace(",", ".")
            try:
                entry = float(val_str)
            except ValueError:
                pass
            
        # Extract stop loss (e.g. Stop Loss: 5.0469)
        stop_match = re.search(r'(?:Stop Loss|Stop):\s*([\d\.,]+)', normalized, re.IGNORECASE)
        if stop_match:
            val_str = stop_match.group(1).replace(",", ".")
            try:
                stop = float(val_str)
            except ValueError:
                pass
            
        # Extract target 1 (e.g. Alvo 1: 5.0734)
        t1_match = re.search(r'(?:Alvo 1|Target 1):\s*([\d\.,]+)', normalized, re.IGNORECASE)
        if t1_match:
            val_str = t1_match.group(1).replace(",", ".")
            try:
                t1 = float(val_str)
            except ValueError:
                pass
            
        # Extract target 2 (e.g. Alvo 2: 5.1897)
        t2_match = re.search(r'(?:Alvo 2|Target 2):\s*([\d\.,]+)', normalized, re.IGNORECASE)
        if t2_match:
            val_str = t2_match.group(1).replace(",", ".")
            try:
                t2 = float(val_str)
            except ValueError:
                pass
            
        # Extract confidence (e.g. 75% or Confiança: 75%)
        conf_section = re.search(r'(?:Confiança|Confidence|Confianca)[\s\S]*?(\d+)\s*%', normalized, re.IGNORECASE)
        if conf_section:
            confidence = float(conf_section.group(1))
        else:
            conf_match = re.search(r'(\d+)\s*%', normalized)
            if conf_match:
                confidence = float(conf_match.group(1))
    except Exception as e:
        logger.warning(f"Erro ao extrair pontos operacionais com regex: {e}")
        
    return entry, stop, t1, t2, confidence


@router.post("/analysis", response_model=AnalysisResponse)
async def get_analysis(request: AnalysisRequest):
    try:
        market_svc = MarketDataService(
            ticker=request.ticker,
            interval=request.interval.value
        )
        df             = market_svc.fetch_ohlcv()
        current        = market_svc.get_current_price()

        ta_svc   = TechnicalAnalysisService(df)
        snapshot = ta_svc.get_snapshot(
            ticker        = current["ticker"],
            current_price = current["price"],
            timestamp     = current["timestamp"]
        )

        llm      = LLMAnalysisEngine(api_key=settings.GEMINI_API_KEY)
        analysis = llm.generate(snapshot)

        # Parse operational points
        entry, stop, t1, t2, confidence = extract_operational_points(analysis, snapshot)

        # Parse timestamp
        try:
            record_time = datetime.fromisoformat(snapshot.timestamp)
        except Exception:
            record_time = datetime.utcnow()

        # Save to database
        db = SessionLocal()
        record = AnalysisRecord(
            ticker=snapshot.ticker,
            interval=request.interval.value,
            timestamp=record_time,
            current_price=snapshot.current_price,
            ema_9=snapshot.ema_9,
            ema_21=snapshot.ema_21,
            rsi=snapshot.rsi,
            macd=snapshot.macd,
            trend_predicted=snapshot.trend,
            entry_price=entry,
            stop_loss=stop,
            target_1=t1,
            target_2=t2,
            confidence=confidence,
            analysis_text=analysis,
            evaluated=False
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
