import React, { useState } from "react"
import {
  View, Text, TouchableOpacity, ScrollView,
  StyleSheet, SafeAreaView, ActivityIndicator
} from "react-native"
import axios from "axios"
import { theme } from "../theme"

const BASE_URL = "http://localhost:8000"

interface BacktestResult {
  ticker: string; win_rate: number; total_return: number
  sharpe_ratio: number; max_drawdown: number; profit_factor: number
  total_trades: number; wins: number; losses: number
  initial_capital: number; final_capital: number
}

function MetricCard({ label, value, color }: {
  label: string; value: string; color?: string
}) {
  return (
    <View style={mc.card}>
      <Text style={mc.label}>{label}</Text>
      <Text style={[mc.value, color ? { color } : {}]}>{value}</Text>
    </View>
  )
}

const mc = StyleSheet.create({
  card:  { flex: 1, backgroundColor: theme.colors.card, borderRadius: theme.radius.md, padding: theme.spacing.md, margin: 4, alignItems: "center" },
  label: { color: theme.colors.textMuted, fontSize: 11, textAlign: "center", marginBottom: 4 },
  value: { color: theme.colors.text, fontSize: 18, fontWeight: "800" }
})

export function BacktestScreen() {
  const [loading, setLoading] = useState(false)
  const [result,  setResult]  = useState<BacktestResult | null>(null)
  const [error,   setError]   = useState<string | null>(null)

  const runBacktest = async () => {
    setLoading(true); setError(null); setResult(null)
    try {
      const { data } = await axios.post(`${BASE_URL}/api/v1/backtest`, {
        ticker: "BRL=X", interval: "1h",
        start_date: "2024-01-01", end_date: "2024-12-31",
        initial_capital: 10000, risk_per_trade: 1.0
      })
      setResult(data)
    } catch (e: any) {
      setError(e?.response?.data?.detail ?? "Erro ao executar backtest.")
    } finally {
      setLoading(false)
    }
  }

  const returnColor = result
    ? result.total_return >= 0 ? theme.colors.alta : theme.colors.baixa
    : theme.colors.text

  return (
    <SafeAreaView style={s.safe}>
      <ScrollView contentContainerStyle={s.container}>

        <Text style={s.title}>📊 Backtest</Text>
        <Text style={s.subtitle}>Simule a estratégia com dados históricos reais</Text>

        <TouchableOpacity
          style={[s.btn, loading && s.btnOff]}
          onPress={runBacktest}
          disabled={loading}
        >
          {loading
            ? <ActivityIndicator color="#fff" />
            : <Text style={s.btnText}>▶ Executar Backtest (2024)</Text>
          }
        </TouchableOpacity>

        {error && (
          <View style={s.errorBox}>
            <Text style={s.errorText}>❌ {error}</Text>
          </View>
        )}

        {result && (
          <View>
            {/* Capital */}
            <View style={s.capitalCard}>
              <Text style={s.capitalLabel}>Capital Inicial → Final</Text>
              <Text style={s.capitalValue}>
                R$ {result.initial_capital.toLocaleString("pt-BR")} →{" "}
                <Text style={{ color: returnColor }}>
                  R$ {result.final_capital.toLocaleString("pt-BR")}
                </Text>
              </Text>
            </View>

            {/* Grid de Métricas */}
            <View style={s.grid}>
              <MetricCard label="Win Rate"      value={`${result.win_rate.toFixed(1)}%`}     color={result.win_rate > 50 ? theme.colors.alta : theme.colors.baixa} />
              <MetricCard label="Retorno Total" value={`${result.total_return.toFixed(2)}%`}  color={returnColor} />
            </View>
            <View style={s.grid}>
              <MetricCard label="Sharpe Ratio"  value={result.sharpe_ratio.toFixed(2)}  color={result.sharpe_ratio > 1 ? theme.colors.alta : theme.colors.warning} />
              <MetricCard label="Max Drawdown"  value={`${result.max_drawdown.toFixed(2)}%`}  color={theme.colors.baixa} />
            </View>
            <View style={s.grid}>
              <MetricCard label="Profit Factor" value={result.profit_factor.toFixed(2)}  color={result.profit_factor > 1 ? theme.colors.alta : theme.colors.baixa} />
              <MetricCard label="Total Trades"  value={String(result.total_trades)} />
            </View>
            <View style={s.grid}>
              <MetricCard label="✅ Wins"  value={String(result.wins)}   color={theme.colors.alta}  />
              <MetricCard label="❌ Losses" value={String(result.losses)} color={theme.colors.baixa} />
            </View>
          </View>
        )}
      </ScrollView>
    </SafeAreaView>
  )
}

const s = StyleSheet.create({
  safe:        { flex: 1, backgroundColor: theme.colors.background },
  container:   { padding: theme.spacing.md, paddingBottom: 40 },
  title:       { color: theme.colors.text, fontSize: 24, fontWeight: "800", marginBottom: 4 },
  subtitle:    { color: theme.colors.textMuted, fontSize: 13, marginBottom: theme.spacing.lg },
  btn:         { backgroundColor: theme.colors.primary, padding: theme.spacing.md, borderRadius: theme.radius.md, alignItems: "center", marginBottom: theme.spacing.lg },
  btnOff:      { opacity: 0.5 },
  btnText:     { color: "#fff", fontWeight: "700", fontSize: 15 },
  errorBox:    { backgroundColor: theme.colors.danger + "22", padding: theme.spacing.md, borderRadius: theme.radius.md, marginBottom: theme.spacing.md },
  errorText:   { color: theme.colors.danger },
  capitalCard: { backgroundColor: theme.colors.card, borderRadius: theme.radius.md, padding: theme.spacing.md, marginBottom: theme.spacing.sm, alignItems: "center" },
  capitalLabel:{ color: theme.colors.textMuted, fontSize: 12, marginBottom: 4 },
  capitalValue:{ color: theme.colors.text, fontSize: 16, fontWeight: "700" },
  grid:        { flexDirection: "row", marginBottom: 4 }
})
