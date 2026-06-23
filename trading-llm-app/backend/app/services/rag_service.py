from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain.schema import Document
import logging
import os

logger = logging.getLogger(__name__)

VECTOR_DIR = "knowledge_base/vector_store"


class RAGService:
    """
    Serviço de Retrieval-Augmented Generation.
    Carrega o vector store FAISS e recupera os chunks
    mais relevantes para enriquecer o prompt do LLM.
    """

    def __init__(self, api_key: str):
        self.embeddings = OpenAIEmbeddings(
            api_key=api_key,
            model="text-embedding-3-small"
        )
        self.vector_store = self._load_vector_store()

    def _load_vector_store(self) -> FAISS | None:
        if not os.path.exists(VECTOR_DIR):
            logger.warning(
                "⚠️ Vector store não encontrado. "
                "Execute: python -m scripts.build_knowledge_base"
            )
            return None

        store = FAISS.load_local(
            VECTOR_DIR,
            self.embeddings,
            allow_dangerous_deserialization=True
        )
        logger.info("✅ Vector store RAG carregado com sucesso.")
        return store

    def retrieve(self, query: str, k: int = 4) -> str:
        """
        Busca os k chunks mais relevantes para a query
        e retorna como texto concatenado.
        """
        if not self.vector_store:
            return "Base de conhecimento não disponível."

        docs: list[Document] = self.vector_store.similarity_search(query, k=k)

        context = "\n\n---\n\n".join([
            f"[Fonte: {doc.metadata.get('source', 'base_conhecimento')}]\n{doc.page_content}"
            for doc in docs
        ])

        logger.info(f"RAG: {len(docs)} chunks recuperados para query: '{query[:60]}...'")
        return context

    def is_ready(self) -> bool:
        return self.vector_store is not None
