export interface MarketSnapshot {
  ticker: string;
  current_price: number;
  timestamp: string;
  ema_9: number;
  ema_21: number;
  rsi: number;
  macd: number;
  macd_signal: number;
  bb_upper: number;
  bb_lower: number;
  bb_mid: number;
  support: number[];
  resistance: number[];
  trend: string;
}

export interface AnalysisResponse {
  status: string;
  market_snapshot: MarketSnapshot;
  analysis: string;
  disclaimer: string;
  candles?: any[]; // Injected by frontend for now
}

const API_URL = "http://localhost:8000/api/v1";

export const tradingApi = {
  async getAnalysis(ticker: string, interval: string = "5m"): Promise<AnalysisResponse> {
    const response = await fetch(`${API_URL}/analysis`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ ticker, interval }),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new Error(errorData.detail || "Erro ao buscar análise");
    }

    return response.json();
  },
};
