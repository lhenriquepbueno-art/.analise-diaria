"""
Execute este script UMA VEZ para indexar os documentos
e criar o vector store FAISS persistido em disco.

Uso:
    python -m scripts.build_knowledge_base
"""
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from app.core.config import settings

RAW_DIR    = "knowledge_base/raw"
VECTOR_DIR = "knowledge_base/vector_store"


def build():
    print("📚 Carregando documentos...")

    # Carrega todos os .txt da pasta raw
    loader = DirectoryLoader(
        RAW_DIR,
        glob="**/*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"}
    )
    documents = loader.load()
    print(f"   ✅ {len(documents)} documento(s) carregado(s)")

    # Divide em chunks menores para melhor recuperação
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=100,
        separators=["\n\n", "\n", ".", " "]
    )
    chunks = splitter.split_documents(documents)
    print(f"   ✅ {len(chunks)} chunks gerados")

    # Gera embeddings e persiste o vector store
    print("🔢 Gerando embeddings com OpenAI...")
    embeddings = OpenAIEmbeddings(
        api_key=settings.OPENAI_API_KEY,
        model="text-embedding-3-small"
    )

    vector_store = FAISS.from_documents(chunks, embeddings)
    vector_store.save_local(VECTOR_DIR)

    print(f"   ✅ Vector store salvo em: {VECTOR_DIR}")
    print("🎉 Base de conhecimento construída com sucesso!")


if __name__ == "__main__":
    build()
