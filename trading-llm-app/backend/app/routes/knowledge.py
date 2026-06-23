from fastapi import APIRouter, UploadFile, File, HTTPException
import shutil, os

router = APIRouter(prefix="/api/v1/knowledge", tags=["Base de Conhecimento"])
RAW_DIR = "knowledge_base/raw"

@router.get("/status")
async def rag_status():
    """Verifica se o vector store RAG está pronto (Fallback de Teste)."""
    try:
        from app.services.rag_service import RAGService
        from app.core.config import settings
        rag = RAGService(api_key=settings.OPENAI_API_KEY)
        ready = rag.is_ready()
    except Exception:
        ready = False
        
    return {
        "rag_ready":   ready,
        "vector_path": "knowledge_base/vector_store",
        "message":     "✅ RAG operacional" if ready else "⚠️ RAG desativado localmente (Python 3.14)"
    }

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename.endswith(".txt"):
        raise HTTPException(400, "Apenas arquivos .txt são suportados.")

    os.makedirs(RAW_DIR, exist_ok=True)
    dest = os.path.join(RAW_DIR, file.filename)
    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)

    return {
        "status":  "uploaded",
        "file":    file.filename,
        "message": "Arquivo salvo com sucesso localmente."
    }

@router.get("/query-test")
async def test_rag_query(q: str = "tendência de alta EMA RSI"):
    return {
        "query": q, 
        "retrieved_context": "RAG indisponível no ambiente de teste local (Python 3.14)."
    }
