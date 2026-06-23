from fastapi import FastAPI
from app.routes.analysis  import router as analysis_router
from app.routes.knowledge import router as knowledge_router
from app.routes.backtest  import router as backtest_router
from app.models.database  import init_db
import logging

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="Trading LLM API",
    description="Day Trade Analysis — LLM + RAG + Backtest + Fine-tuning",
    version="3.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Permite requisições de qualquer origem, como o localhost:8081
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
    init_db()

app.include_router(analysis_router)
app.include_router(knowledge_router)
app.include_router(backtest_router)

@app.get("/health")
async def health():
    return {"status": "online", "version": "3.0.0"}
