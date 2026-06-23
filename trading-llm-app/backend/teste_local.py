import os
import json
import pandas as pd
from datetime import datetime
from app.services.market_data import MarketDataService
from app.services.technical import TechnicalAnalysisService
from app.services.llm_engine import LLMAnalysisEngine

def iniciar_testes():
    print("====== 1. TESTANDO COLETA DE DADOS (yfinance) ======")
    try:
        # Instancia o coletor para o Dólar no intervalo de 1 hora
        market_svc = MarketDataService(ticker="BRL=X", interval="1h")
        df = market_svc.fetch_ohlcv()
        current = market_svc.get_current_price()
        
        print(f"✅ Sucesso! Preço Atual obtido: {current['price']}")
        print(f"📊 Total de candles baixados: {len(df)}")
        print(df.tail(2)) # Exibe os dois últimos candles
    except Exception as e:
        print(f"❌ Erro na coleta de dados: {e}")
        return

    print("\n====== 2. TESTANDO CÁLCULO DE INDICADORES (Pandas/Numpy) ======")
    try:
        ta_svc = TechnicalAnalysisService(df)
        snapshot = ta_svc.get_snapshot(
            ticker=current["ticker"],
            current_price=current["price"],
            timestamp=current["timestamp"]
        )
        print(f"✅ Sucesso! Snapshot gerado.")
        print(f"📈 Tendência Calculada por Regra: {snapshot.trend}")
        print(f"🎯 RSI: {snapshot.rsi} | EMA_9: {snapshot.ema_9} | EMA_21: {snapshot.ema_21}")
        print(f"🛑 Suportes: {snapshot.support} | Resistências: {snapshot.resistance}")
    except Exception as e:
        print(f"❌ Erro nos cálculos técnicos: {e}")
        return

    print("\n====== 3. TESTANDO INFERÊNCIA DO LLM (OpenAI) ======")
    if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "sk-sua-chave-aqui":
        print("⚠️ OPENAI_API_KEY não configurada no terminal. Pulando teste do LLM.")
        print("💡 Para rodar esta etapa, configure a chave no terminal antes de executar.")
        return
        
    try:
        llm = LLMAnalysisEngine(api_key=os.getenv("OPENAI_API_KEY"))
        print("🧠 Enviando snapshot e aguardando resposta do GPT-4o...")
        analise_final = llm.generate(snapshot)
        print("\n🤖 RESPOSTA DO LLM:")
        print(analise_final)
    except Exception as e:
        print(f"❌ Erro na chamada da OpenAI: {e}")

if __name__ == "__main__":
    iniciar_testes()
