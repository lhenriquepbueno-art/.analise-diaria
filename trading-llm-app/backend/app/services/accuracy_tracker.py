"""
Avalia as análises geradas pelo LLM comparando
as predições com o que realmente aconteceu no mercado.
Alimenta o ciclo de melhoria contínua do modelo.
"""
import yfinance as yf
import pandas as pd
from sqlalchemy.orm import Session
from app.models.database import SessionLocal, AnalysisRecord
from app.models.schemas import AccuracyStats
import logging

logger = logging.getLogger(__name__)


class AccuracyTracker:

    def evaluate_pending(self, hours_ago: int = 2) -> int:
        """
        Avalia todas as análises não avaliadas geradas
        há mais de N horas (tempo suficiente para o resultado se concretizar).
        Retorna o número de análises avaliadas.
        """
        from datetime import datetime, timedelta

        db: Session = SessionLocal()
        cutoff      = datetime.utcnow() - timedelta(hours=hours_ago)

        pending = db.query(AnalysisRecord).filter(
            AnalysisRecord.evaluated == False,
            AnalysisRecord.timestamp <= cutoff
        ).all()

        evaluated = 0
        for record in pending:
            try:
                self._evaluate_record(record, db)
                evaluated += 1
            except Exception as e:
                logger.warning(f"Erro ao avaliar record {record.id}: {e}")

        db.commit()
        db.close()
        logger.info(f"Acurácia: {evaluated} análises avaliadas.")
        return evaluated

    def _evaluate_record(self, record: AnalysisRecord, db: Session):
        """
        Baixa dados reais do período pós-análise e compara
        com as predições do LLM.
        """
        # Baixa os candles após o timestamp da análise
        df = yf.download(
            tickers   = record.ticker,
            start     = record.timestamp,
            period    = "1d",
            interval  = record.interval,
            progress  = False,
            auto_adjust = True
        )

        if df.empty or len(df) < 3:
            return

        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)

        # Dados reais do período
        actual_high  = float(df["High"].max())
        actual_low   = float(df["Low"].min())
        actual_close = float(df["Close"].iloc[-1])

        # Tendência real (baseada no fechamento vs abertura)
        first_open = float(df["Open"].iloc[0])
        if actual_close > first_open * 1.002:
            trend_actual = "ALTA"
        elif actual_close < first_open * 0.998:
            trend_actual = "BAIXA"
        else:
            trend_actual = "LATERAL"

        # Verifica se os alvos/stop foram atingidos
        hit_t1   = bool(record.target_1 and actual_high >= record.target_1) \
                   if record.trend_predicted == "ALTA" \
                   else bool(record.target_1 and actual_low <= record.target_1)

        hit_t2   = bool(record.target_2 and actual_high >= record.target_2) \
                   if record.trend_predicted == "ALTA" \
                   else bool(record.target_2 and actual_low <= record.target_2)

        hit_stop = bool(record.stop_loss and actual_low <= record.stop_loss) \
                   if record.trend_predicted == "ALTA" \
                   else bool(record.stop_loss and actual_high >= record.stop_loss)

        # Resultado final
        if hit_t1 and not hit_stop:
            result = "WIN"
        elif hit_stop:
            result = "LOSS"
        else:
            result = "NEUTRAL"

        # Atualiza o registro
        record.actual_high   = round(actual_high,  4)
        record.actual_low    = round(actual_low,   4)
        record.actual_close  = round(actual_close, 4)
        record.trend_actual  = trend_actual
        record.hit_target_1  = hit_t1
        record.hit_target_2  = hit_t2
        record.hit_stop      = hit_stop
        record.result        = result
        record.evaluated     = True

        db.add(record)

    def get_stats(self, ticker: str) -> AccuracyStats:
        """Retorna estatísticas de acurácia para um ticker."""
        db: Session = SessionLocal()

        records = db.query(AnalysisRecord).filter(
            AnalysisRecord.ticker    == ticker,
            AnalysisRecord.evaluated == True
        ).all()

        db.close()

        if not records:
            return AccuracyStats(
                ticker=ticker, total_evaluated=0,
                wins=0, losses=0, neutrals=0,
                win_rate=0, trend_accuracy=0,
                avg_confidence=0, target_1_hit=0,
                target_2_hit=0, stop_hit=0
            )

        total    = len(records)
        wins     = sum(1 for r in records if r.result == "WIN")
        losses   = sum(1 for r in records if r.result == "LOSS")
        neutrals = sum(1 for r in records if r.result == "NEUTRAL")

        trend_correct = sum(
            1 for r in records
            if r.trend_predicted == r.trend_actual
        )

        confidences = [r.confidence for r in records if r.confidence]
        t1_hits     = [r for r in records if r.hit_target_1]
        t2_hits     = [r for r in records if r.hit_target_2]
        stop_hits   = [r for r in records if r.hit_stop]

        return AccuracyStats(
            ticker          = ticker,
            total_evaluated = total,
            wins            = wins,
            losses          = losses,
            neutrals        = neutrals,
            win_rate        = round(wins / total * 100, 2),
            trend_accuracy  = round(trend_correct / total * 100, 2),
            avg_confidence  = round(sum(confidences) / len(confidences), 2) if confidences else 0,
            target_1_hit    = round(len(t1_hits) / total * 100, 2),
            target_2_hit    = round(len(t2_hits) / total * 100, 2),
            stop_hit        = round(len(stop_hits) / total * 100, 2)
        )
