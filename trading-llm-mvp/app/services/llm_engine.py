from openai import OpenAI
from app.models.schemas import MarketSnapshot
import json
import logging

logger = logging.getLogger(__name__)


class LLMAnalysisEngine:
    """
    Gera análise de day trade usando GPT-4o com base
    no snapshot de mercado calculado pelos indicadores técnicos.
    """

    SYSTEM_PROMPT = """
    Você é um analista quantitativo sênior especializado em day trade 
    do mercado futuro brasileiro (Dólar Futuro e Mini-Índice B3).
    
    Sua análise é:
    - Baseada exclusivamente em dados técnicos e indicadores quantitativos
    - Objetiva, sem viés emocional
    - Estruturada sempre no mesmo formato
    - Expressa em português do Brasil
    
    Formato obrigatório da sua resposta:
    
    ## 📊 Análise de Mercado — {ticker}
    
    ### 🔍 Contexto Atual
    [Descreva o que os indicadores estão dizendo de forma clara]
    
    ### 📈 Tendência Predominante
    [ALTA / BAIXA / LATERAL + justificativa com os indicadores]
    
    ### 🎯 Pontos Operacionais
    - **Entrada:** [preço ou zona]
    - **Stop Loss:** [preço + justificativa]
    - **Alvo 1:** [preço + relação risco/retorno]
    - **Alvo 2:** [preço + relação risco/retorno]
    
    ### ⚡ Cenários Alternativos
    [O que invalidaria esta análise? O que observar?]
    
    ### 🧠 Nível de Confiança
    [0-100%] — [justificativa]
    """

    def __init__(self, api_key: str):
        self.client = OpenAI(api_key=api_key)

    def generate(self, snapshot: MarketSnapshot) -> str:
        """
        Envia o snapshot de mercado ao GPT-4o
        e retorna a análise estruturada.
        """
        snapshot_dict = snapshot.model_dump()

        user_prompt = f"""
        Analise os seguintes dados de mercado e gere o relatório completo de day trade:

        ```json
        {json.dumps(snapshot_dict, indent=2, ensure_ascii=False)}
        ```

        Leve em conta especialmente:
        1. A relação entre EMA_9 e EMA_21 (tendência de curto prazo)
        2. O RSI ({snapshot.rsi:.1f}) — sobrecompra (>70) ou sobrevenda (<30)?
        3. MACD vs Signal — cruzamento positivo ou negativo?
        4. Onde o preço está em relação às Bandas de Bollinger?
        5. Os níveis de suporte: {snapshot.support}
        6. Os níveis de resistência: {snapshot.resistance}
        """

        logger.info(f"Enviando snapshot ao LLM para análise: {snapshot.ticker}")

        response = self.client.chat.completions.create(
            model="gpt-4o",
            messages=[
                {"role": "system", "content": self.SYSTEM_PROMPT},
                {"role": "user",   "content": user_prompt}
            ],
            temperature=0.2,   # Baixo = mais consistente e analítico
            max_tokens=1200
        )

        analysis = response.choices[0].message.content
        logger.info("Análise LLM gerada com sucesso.")
        return analysis
