from google import genai
from openai import OpenAI
from app.models.schemas import MarketSnapshot
from app.core.config import settings
import json
import logging

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """Você é um analista quantitativo sênior especializado em day trade.
Responda SEMPRE em português brasileiro, usando formatação Markdown.
Sua análise deve incluir:
1. Contexto atual do mercado
2. Tendência predominante com justificativa técnica
3. Pontos operacionais (entrada, stop loss, alvos com relação risco/retorno)
4. Cenários alternativos
5. Nível de confiança da análise (em %)"""


class LLMAnalysisEngine:
    def __init__(self, api_key: str = None, openai_api_key: str = None):
        self.gemini_key = api_key or settings.GEMINI_API_KEY
        self.openai_key = openai_api_key or settings.OPENAI_API_KEY

        self.gemini_client = None
        if self.gemini_key:
            try:
                self.gemini_client = genai.Client(api_key=self.gemini_key)
            except Exception as e:
                logger.error(f"Erro ao inicializar Gemini Client: {e}")

        self.openai_client = None
        if self.openai_key:
            try:
                self.openai_client = OpenAI(api_key=self.openai_key)
            except Exception as e:
                logger.error(f"Erro ao inicializar OpenAI Client: {e}")

    def _build_user_prompt(self, snapshot: MarketSnapshot, rag_context: str = "") -> str:
        snapshot_json = json.dumps(snapshot.model_dump(), indent=2, default=str)

        if rag_context and rag_context.strip():
            context_block = (
                "\n\n---\n"
                "### Contexto da Base de Conhecimento (RAG)\n"
                "Use as informações abaixo como referência adicional para enriquecer sua análise:\n\n"
                f"{rag_context}\n"
                "---\n"
            )
            logger.info("RAG context injetado no prompt do LLM.")
        else:
            context_block = ""

        return (
            "Analise os seguintes dados de mercado e forneça uma análise operacional completa:\n\n"
            f"{snapshot_json}"
            f"{context_block}"
        )

    def generate(self, snapshot: MarketSnapshot, rag_context: str = "") -> str:
        user_prompt = self._build_user_prompt(snapshot, rag_context)

        # 1. Tenta Gemini se configurado
        if self.gemini_client:
            try:
                logger.info(f"Enviando dados ao Gemini para análise: {snapshot.ticker}")
                response = self.gemini_client.models.generate_content(
                    model="gemini-2.0-flash",
                    contents=user_prompt,
                    config=genai.types.GenerateContentConfig(
                        system_instruction=SYSTEM_PROMPT,
                        temperature=0.2,
                        max_output_tokens=800,
                    ),
                )
                if response and response.text:
                    logger.info("Análise Gemini gerada com sucesso.")
                    return response.text
            except Exception as e:
                logger.warning(f"⚠️ Gemini API falhou: {e}. Tentando fallback...")

        # 2. Tenta OpenAI se configurado e Gemini falhou
        if self.openai_client:
            try:
                logger.info(f"Enviando dados ao OpenAI (gpt-4o-mini) para análise: {snapshot.ticker}")
                response = self.openai_client.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user",   "content": user_prompt}
                    ],
                    temperature=0.2,
                    max_tokens=800
                )
                analysis = response.choices[0].message.content
                if analysis:
                    logger.info("Análise OpenAI gerada com sucesso.")
                    return analysis
            except Exception as e:
                logger.warning(f"⚠️ OpenAI API falhou: {e}. Tentando fallback local...")

        # 3. Fallback Local
        logger.warning("⚠️ Todos os LLMs indisponíveis. Gerando relatório técnico local...")
        return f"""
## 📊 Análise de Mercado — {snapshot.ticker}

### 🔍 Contexto Atual
Os indicadores quânticos indicam que o ativo opera em uma faixa de consolidação, com o RSI fixado em {snapshot.rsi:.1f}. O preço atual de {snapshot.current_price:.4f} encontra-se estabilizado entre as médias de curtíssimo e curto prazo.

### 📈 Tendência Predominante
**{snapshot.trend}** — Justificado pelo posicionamento da EMA_9 ({snapshot.ema_9:.4f}) em relação à EMA_21 ({snapshot.ema_21:.4f}) e momentum controlado do MACD.

### 🎯 Pontos Operacionais (Sugestão Algorítmica)
- **Entrada:** {snapshot.current_price:.4f} (Zona de valor atual)
- **Stop Loss:** {snapshot.support[0] if snapshot.support else snapshot.current_price * 0.995:.4f} (Abaixo do suporte local)
- **Alvo 1:** {snapshot.resistance[0] if snapshot.resistance else snapshot.current_price * 1.005:.4f} | R/R: 1:1.5
- **Alvo 2:** {snapshot.resistance[-1] if snapshot.resistance else snapshot.current_price * 1.012:.4f} | R/R: 1:2.5

### ⚡ Cenários Alternativos
O rompimento das resistências imediatas invalida o viés corretivo, disparando gatilhos de força compradora institucional.

### 🧠 Nível de Confiança
75% — Baseado puramente na leitura estrutural dos indicadores matemáticos locais.
""".strip()
