"""
Prepara datasets de fine-tuning no formato OpenAI JSONL.
"""
import json
import os
from openai import OpenAI
from sqlalchemy.orm import Session
from app.models.database import SessionLocal, AnalysisRecord
from app.core.config import settings
import logging

logger = logging.getLogger(__name__)

OUTPUT_DIR  = "data/finetune"
JSONL_FILE  = f"{OUTPUT_DIR}/training_data.jsonl"


class FineTuneService:

    def __init__(self):
        self.api_key = settings.OPENAI_API_KEY
        self.client = None
        if self.api_key:
            try:
                self.client = OpenAI(api_key=self.api_key)
            except Exception as e:
                logger.error(f"Erro ao inicializar OpenAI em FineTuneService: {e}")
        os.makedirs(OUTPUT_DIR, exist_ok=True)

    def prepare_dataset(self, min_confidence: float = 60.0) -> int:
        db: Session = SessionLocal()
        records = db.query(AnalysisRecord).filter(
            AnalysisRecord.evaluated   == True,
            AnalysisRecord.result      == "WIN",
            AnalysisRecord.confidence  >= min_confidence
        ).all()
        db.close()

        examples = []
        for r in records:
            example = self._build_training_example(r)
            if example:
                examples.append(example)

        with open(JSONL_FILE, "w", encoding="utf-8") as f:
            for ex in examples:
                f.write(json.dumps(ex, ensure_ascii=False) + "\n")

        return len(examples)

    def _build_training_example(self, record: AnalysisRecord) -> dict | None:
        if not record.analysis_text:
            return None

        user_msg = f"Ticker: {record.ticker} | Intervalo: {record.interval}\nGere a análise."
        return {
            "messages": [
                {"role": "system", "content": "Você é um analista quantitativo sênior."},
                {"role": "user", "content": user_msg},
                {"role": "assistant", "content": record.analysis_text}
            ]
        }

    def upload_and_start(self) -> dict:
        if not self.client:
            raise ValueError("Chave de API OpenAI não configurada. Defina OPENAI_API_KEY no arquivo .env.")
        if not os.path.exists(JSONL_FILE):
            raise FileNotFoundError("Dataset não encontrado.")
        return {"status": "mock_started_local"}

    def check_job_status(self, job_id: str) -> dict:
        return {"job_id": job_id, "status": "completed"}

    def list_jobs(self) -> list:
        return []
