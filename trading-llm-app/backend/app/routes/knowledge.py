from fastapi import APIRouter, UploadFile, File, HTTPException, BackgroundTasks
from app.core.config import settings
import shutil
import os
import logging

router = APIRouter(prefix="/api/v1/knowledge", tags=["Base de Conhecimento"])
logger = logging.getLogger(__name__)

RAW_DIR    = "knowledge_base/raw"
VECTOR_DIR = "knowledge_base/vector_store"


def _rebuild_vector_store():
    """Reconstrói o vector store FAISS a partir dos arquivos em knowledge_base/raw/."""
    from langchain_community.document_loaders import DirectoryLoader, TextLoader
    from langchain.text_splitter import RecursiveCharacterTextSplitter
    from langchain_openai import OpenAIEmbeddings
    from langchain_community.vectorstores import FAISS

    logger.info("🔄 Iniciando rebuild do vector store...")

    loader = DirectoryLoader(
        RAW_DIR,
        glob="**/*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"}
    )
    documents = loader.load()
    logger.info(f"   📄 {len(documents)} documento(s) carregado(s)")

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
        separators=["\n\n", "\n", ".", " "]
    )
    chunks = splitter.split_documents(documents)
    logger.info(f"   ✂️  {len(chunks)} chunks gerados")

    embeddings = OpenAIEmbeddings(
        api_key=settings.OPENAI_API_KEY,
        model="text-embedding-3-small"
    )
    vector_store = FAISS.from_documents(chunks, embeddings)
    os.makedirs(VECTOR_DIR, exist_ok=True)
    vector_store.save_local(VECTOR_DIR)
    logger.info(f"   ✅ Vector store salvo em: {VECTOR_DIR}")

    # Invalida o singleton do RAG para recarregar na próxima análise
    try:
        from app.routes import analysis as analysis_route
        analysis_route._rag_service = None
        logger.info("   ♻️  Singleton RAG resetado — será recarregado na próxima análise.")
    except Exception as e:
        logger.warning(f"   ⚠️  Não foi possível resetar singleton RAG: {e}")

    return len(documents), len(chunks)


@router.get("/status")
async def rag_status():
    """Retorna o estado atual do RAG e da base de conhecimento."""
    if not settings.OPENAI_API_KEY:
        return {
            "rag_ready":   False,
            "vector_path": VECTOR_DIR,
            "message":     "⚠️ OPENAI_API_KEY não configurada — RAG desativado."
        }

    vector_exists = os.path.exists(VECTOR_DIR) and os.path.isdir(VECTOR_DIR)

    raw_files = []
    if os.path.exists(RAW_DIR):
        raw_files = [f for f in os.listdir(RAW_DIR) if f.endswith(".txt")]

    if not vector_exists:
        return {
            "rag_ready":   False,
            "vector_path": VECTOR_DIR,
            "raw_files":   raw_files,
            "message":     "⚠️ Vector store não encontrado. Chame POST /rebuild para construir."
        }

    try:
        from app.services.rag_service import RAGService
        rag   = RAGService(api_key=settings.OPENAI_API_KEY)
        ready = rag.is_ready()
    except Exception as e:
        logger.error(f"Erro ao verificar RAG: {e}")
        ready = False

    return {
        "rag_ready":   ready,
        "vector_path": VECTOR_DIR,
        "raw_files":   raw_files,
        "message":     "✅ RAG operacional" if ready else "❌ Erro ao carregar vector store"
    }


@router.post("/rebuild")
async def rebuild_knowledge_base(background_tasks: BackgroundTasks):
    """
    Reconstrói o vector store FAISS a partir dos arquivos em knowledge_base/raw/.
    Requer OPENAI_API_KEY configurada (usada para gerar os embeddings).
    Executa em background — retorna imediatamente.
    """
    if not settings.OPENAI_API_KEY:
        raise HTTPException(
            status_code=400,
            detail="OPENAI_API_KEY não configurada. Impossível gerar embeddings."
        )

    if not os.path.exists(RAW_DIR) or not any(
        f.endswith(".txt") for f in os.listdir(RAW_DIR)
    ):
        raise HTTPException(
            status_code=400,
            detail=f"Nenhum arquivo .txt encontrado em {RAW_DIR}. Faça upload primeiro."
        )

    background_tasks.add_task(_rebuild_vector_store)

    raw_files = [f for f in os.listdir(RAW_DIR) if f.endswith(".txt")]
    return {
        "status":    "rebuilding",
        "raw_files": raw_files,
        "message":   "Rebuild iniciado em background. Consulte GET /status para verificar quando estiver pronto."
    }


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    """
    Faz upload de um arquivo .txt para a base de conhecimento raw.
    Após o upload, chame POST /rebuild para reindexar.
    """
    if not file.filename.endswith(".txt"):
        raise HTTPException(status_code=400, detail="Apenas arquivos .txt são suportados.")

    os.makedirs(RAW_DIR, exist_ok=True)
    dest = os.path.join(RAW_DIR, file.filename)
    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)

    return {
        "status":  "uploaded",
        "file":    file.filename,
        "path":    dest,
        "message": "Arquivo salvo. Chame POST /rebuild para reindexar a base de conhecimento."
    }


@router.get("/query-test")
async def test_rag_query(q: str = "tendência de alta EMA RSI sobrecomprado"):
    """
    Testa a recuperação RAG com uma query livre.
    Retorna os chunks recuperados do vector store.
    """
    if not settings.OPENAI_API_KEY:
        raise HTTPException(
            status_code=400,
            detail="OPENAI_API_KEY não configurada."
        )

    try:
        from app.services.rag_service import RAGService
        rag = RAGService(api_key=settings.OPENAI_API_KEY)
        if not rag.is_ready():
            raise HTTPException(
                status_code=503,
                detail="Vector store não encontrado. Execute POST /rebuild primeiro."
            )
        context = rag.retrieve(q, k=4)
        return {
            "query":             q,
            "retrieved_context": context,
            "chars_retrieved":   len(context)
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Erro no query-test: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=str(e))
