import { useState, useCallback } from "react"
import { tradingApi, AnalysisResponse } from "../api/tradingApi"

// Gerador de dados OHLCV fictícios
function generateMockCandles(basePrice: number, count: number = 60) {
  const candles = [];
  let currentPrice = basePrice;
  const now = Math.floor(Date.now() / 1000); // Unix timestamp em segundos
  
  for (let i = count; i >= 0; i--) {
    const time = now - i * 5 * 60; // 5 min candles
    const open = currentPrice;
    const volatility = basePrice * 0.002; // 0.2% max move per candle
    const close = open + (Math.random() - 0.45) * volatility; // slight upward bias
    const high = Math.max(open, close) + Math.random() * volatility * 0.5;
    const low = Math.min(open, close) - Math.random() * volatility * 0.5;
    
    candles.push({
      time: time as any,
      open: Number(open.toFixed(4)),
      high: Number(high.toFixed(4)),
      low: Number(low.toFixed(4)),
      close: Number(close.toFixed(4)),
    });
    
    currentPrice = close;
  }
  return candles;
}

interface State {
  data:    AnalysisResponse | null
  loading: boolean
  error:   string | null
}

export function useAnalysis() {
  const [state, setState] = useState<State>({
    data: null, loading: false, error: null
  })

  const fetchAnalysis = useCallback(async (
    ticker:   string,
    interval: string = "5m"
  ) => {
    setState({ data: null, loading: true, error: null })
    try {
      const response = await tradingApi.getAnalysis(ticker, interval)
      // Inject mock candles so the chart still works (since backend doesn't return OHLCV array yet)
      response.candles = generateMockCandles(response.market_snapshot.current_price, 60)
      response.disclaimer = "⚠️ Análise gerada por IA (Google Gemini 2.0 Flash). Não constitui recomendação financeira."
      
      setState({ data: response, loading: false, error: null })
    } catch (err: any) {
      setState({ data: null, loading: false, error: err.message || "Erro desconhecido" })
    }
  }, [])

  const reset = useCallback(() => {
    setState({ data: null, loading: false, error: null })
  }, [])

  return { ...state, fetchAnalysis, reset }
}
