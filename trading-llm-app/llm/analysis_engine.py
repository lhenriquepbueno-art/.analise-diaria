from openai import OpenAI
from langchain_community.vectorstores import FAISS
from langchain_openai import OpenAIEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
import json

class TradingLLMEngine:
    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)
        self.embeddings = OpenAIEmbeddings(api_key=api_key)
        self.vectorstore = None

    def build_knowledge_base(self, documents: list[str]):
        splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
        chunks = splitter.create_documents(documents)
        self.vectorstore = FAISS.from_documents(chunks, self.embeddings)
        print("✅ Base de conhecimento construída com sucesso!")

    def retrieve_context(self, query: str, k: int = 4) -> str:
        if not self.vectorstore:
            return ""
        docs = self.vectorstore.similarity_search(query, k=k)
        return "\n".join([d.page_content for d in docs])

    def generate_analysis(self, market_data: dict) -> str:
        query = f"análise day trade {market_data.get('ticker')} tendência"
        context = self.retrieve_context(query)

        system_prompt = \"\"\"
        Você é um analista quantitativo especializado em day trade de mercado 
        futuro brasileiro (Dólar e Índice B3). Sua análise é baseada 
        exclusivamente em dados técnicos e quantitativos. 
        \"\"\"

        user_prompt = f\"\"\"
        ## Dados de Mercado Atual:
        {json.dumps(market_data, indent=2, ensure_ascii=False)}
        ## Contexto:
        {context}
        \"\"\"

        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user",   "content": user_prompt}
            ],
            temperature=0.2,
            max_tokens=1500
        )
        return response.choices[0].message.content
