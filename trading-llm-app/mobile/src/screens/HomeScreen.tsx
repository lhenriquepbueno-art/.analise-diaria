import React, { useState, useRef } from "react"
import {
  View, Text, TouchableOpacity,
  ScrollView, StyleSheet, SafeAreaView, StatusBar, Dimensions,
  Platform
} from "react-native"
import { useAnalysis } from "../hooks/useAnalysis"
import { TrendBadge }     from "../components/TrendBadge"
import { MarketSnapshot } from "../components/MarketSnapshot"
import { AnalysisCard }   from "../components/AnalysisCard"
import { TradingChart }   from "../components/TradingChart"
import { LoadingPulse }   from "../components/LoadingPulse"
import { theme } from "../theme"

const TICKERS = [
  { label: "💵 Dólar (BRL)", value: "BRL=X"  },
  { label: "📈 Ibovespa",    value: "^BVSP"  },
  { label: "🇬🇧 GBP/USD",     value: "GBPUSD=X" },
  { label: "🇨🇭 USD/CHF",     value: "USDCHF=X" },
  { label: "🇦🇺 AUD/USD",     value: "AUDUSD=X" },
  { label: "🥇 Ouro (XAU)",  value: "GC=F" },
  { label: "₿ Bitcoin",      value: "BTC-USD" },
]

const INTERVALS = [
  { label: "1m",  value: "1m"  },
  { label: "5m",  value: "5m"  },
  { label: "15m", value: "15m" },
  { label: "1h",  value: "1h"  },
]

export function HomeScreen() {
  const [ticker,   setTicker]   = useState("BRL=X")
  const [interval, setInterval] = useState("5m")
  const { data, loading, error, fetchAnalysis, reset } = useAnalysis()
  const scrollViewRef = useRef<ScrollView>(null)
  const [toolLayoutY, setToolLayoutY] = useState(0)

  const scrollToTool = () => {
    scrollViewRef.current?.scrollTo({ y: toolLayoutY, animated: true })
    // Também dispara a análise automaticamente para agilizar a demonstração
    fetchAnalysis(ticker, interval)
  }

  return (
    <SafeAreaView style={styles.safe}>
      <StatusBar barStyle="light-content" backgroundColor={theme.colors.background} />

      <ScrollView
        ref={scrollViewRef}
        style={styles.scroll}
        contentContainerStyle={styles.container}
        showsVerticalScrollIndicator={false}
      >
        {/* Top Promo Bar */}
        <View style={styles.promoBar}>
          <Text style={styles.promoText}>
            🔥 PROMOÇÃO: <Text style={styles.promoHighlight}>30% DE DESCONTO</Text> / CUPOM: <Text style={styles.promoHighlight}>PROMO30</Text>
          </Text>
        </View>

        {/* Header */}
        <View style={styles.header}>
          <View style={styles.logoContainer}>
            <View style={styles.logoIconBg}>
              <Text style={{fontSize: 14}}>⚡</Text>
            </View>
          </View>
          
          {Platform.OS === 'web' && Dimensions.get('window').width > 768 && (
            <View style={styles.navLinks}>
              <Text style={styles.navLink}>FUNCIONALIDADES</Text>
              <Text style={styles.navLink}>POR QUE USAR</Text>
              <Text style={styles.navLink}>PREÇOS</Text>
            </View>
          )}

          <TouchableOpacity style={styles.loginBtn}>
            <Text style={styles.loginBtnText}>CONECTE-SE</Text>
          </TouchableOpacity>
        </View>

        {/* Hero Section */}
        <View style={styles.heroSection}>
          <View style={styles.badge}>
            <Text style={{fontSize: 12}}>⚡</Text>
            <Text style={styles.badgeText}>REVOLUCIONANDO O TRADING QUANTITATIVO</Text>
          </View>

          <Text style={styles.heroTitle}>
            TRANSFORME O MERCADO{'\n'}FINANCEIRO DE <Text style={styles.heroTitleHighlight}>ALEATÓRIO</Text> PARA{'\n'}
            <Text style={styles.heroTitleHighlight}>PREVISÍVEL</Text>
          </Text>

          <Text style={styles.heroSubtitle}>
            Uma ferramenta que utiliza dados exatos e matemática institucional, para{'\n'}determinar os <Text style={styles.subtitleBold}>pontos de compra e venda</Text> com a maior <Text style={styles.subtitleBold}>probabilidade estatística</Text>{'\n'}de sucesso possível.
          </Text>

          <TouchableOpacity style={styles.ctaButton} onPress={scrollToTool}>
            <Text style={styles.ctaButtonText}>COMEÇAR AGORA ➔</Text>
          </TouchableOpacity>
        </View>

        {/* Tool Section */}
        <View 
          style={styles.toolSection} 
          onLayout={(e) => setToolLayoutY(e.nativeEvent.layout.y)}
        >
          <Text style={styles.toolTitle}>Simulador de Operações</Text>
          <Text style={styles.sectionLabel}>Ativo</Text>
          <View style={styles.selectorRow}>
            {TICKERS.map(t => (
              <TouchableOpacity
                key={t.value}
                style={[styles.chip, ticker === t.value && styles.chipActive]}
                onPress={() => { setTicker(t.value); reset() }}
              >
                <Text style={[styles.chipText, ticker === t.value && styles.chipTextActive]}>
                  {t.label}
                </Text>
              </TouchableOpacity>
            ))}
          </View>

          <Text style={styles.sectionLabel}>Intervalo</Text>
          <View style={styles.selectorRow}>
            {INTERVALS.map(i => (
              <TouchableOpacity
                key={i.value}
                style={[styles.chip, interval === i.value && styles.chipActive]}
                onPress={() => { setInterval(i.value); reset() }}
              >
                <Text style={[styles.chipText, interval === i.value && styles.chipTextActive]}>
                  {i.label}
                </Text>
              </TouchableOpacity>
            ))}
          </View>

          <TouchableOpacity
            style={[styles.btn, loading && styles.btnDisabled]}
            onPress={() => fetchAnalysis(ticker, interval)}
            disabled={loading}
          >
            <Text style={styles.btnText}>
              {loading ? "Analisando..." : "🔍 Analisar Agora"}
            </Text>
          </TouchableOpacity>

          {/* States */}
          {loading && <LoadingPulse />}

          {error && (
            <View style={styles.errorBox}>
              <Text style={styles.errorText}>❌ {error}</Text>
            </View>
          )}

          {data && !loading && (
            <View style={{marginTop: theme.spacing.lg}}>
              <View style={styles.trendRow}>
                <Text style={styles.trendLabel}>Tendência:</Text>
                <TrendBadge trend={data.market_snapshot.trend} />
              </View>

              {/* Gráfico de Candlestick com Linhas de Suporte/Resistência */}
              {(data as any).candles && (
                <View style={styles.chartSection}>
                  <Text style={styles.chartTitle}>📊 PONTOS DE COMPRA E VENDA</Text>
                  <Text style={styles.chartSubtitle}>
                    Zonas de alta liquidez onde os grandes players institucionais costumam atuar, calculados através de desvios estatísticos precisos.
                  </Text>
                  <TradingChart
                    data={(data as any).candles}
                    supportLines={data.market_snapshot.support?.slice(0, 1) || []}
                    resistanceLines={data.market_snapshot.resistance?.slice(0, 1) || []}
                  />
                </View>
              )}

              <MarketSnapshot snapshot={data.market_snapshot} />

              <AnalysisCard
                analysis={data.analysis}
                disclaimer={data.disclaimer}
              />
            </View>
          )}
        </View>
      </ScrollView>

      {/* WhatsApp FAB */}
      <TouchableOpacity style={styles.fab}>
        <Text style={{fontSize: 32}}>💬</Text>
      </TouchableOpacity>
    </SafeAreaView>
  )
}

const styles = StyleSheet.create({
  safe:          { flex: 1, backgroundColor: theme.colors.background },
  scroll:        { flex: 1 },
  container:     { paddingBottom: 100 },
  
  promoBar:      { backgroundColor: '#0a0a0a', padding: 8, alignItems: 'center', borderBottomWidth: 1, borderBottomColor: theme.colors.border },
  promoText:     { color: theme.colors.textMuted, fontSize: 11, fontWeight: '600', letterSpacing: 0.5 },
  promoHighlight:{ color: theme.colors.primary },

  header:        { flexDirection: 'row', justifyContent: 'space-between', alignItems: 'center', paddingHorizontal: theme.spacing.xl, paddingVertical: theme.spacing.lg },
  logoContainer: { width: 40, height: 40, borderRadius: 8, backgroundColor: theme.colors.surface, alignItems: 'center', justifyContent: 'center', borderWidth: 1, borderColor: '#222' },
  logoIconBg:    { backgroundColor: theme.colors.primary, width: 24, height: 24, borderRadius: 4, alignItems: 'center', justifyContent: 'center' },
  
  navLinks:      { flexDirection: 'row', gap: 32 },
  navLink:       { color: theme.colors.textMuted, fontSize: 12, fontWeight: '600', letterSpacing: 1 },
  
  loginBtn:      { paddingHorizontal: 20, paddingVertical: 10, borderRadius: 20, borderWidth: 1, borderColor: '#333' },
  loginBtnText:  { color: theme.colors.textMuted, fontSize: 12, fontWeight: '700', letterSpacing: 1 },

  heroSection:   { paddingHorizontal: theme.spacing.md, paddingTop: theme.spacing.hero, paddingBottom: 60, alignItems: 'center' },
  badge:         { flexDirection: 'row', alignItems: 'center', gap: 6, backgroundColor: 'rgba(0, 230, 118, 0.1)', paddingHorizontal: 16, paddingVertical: 8, borderRadius: 20, borderWidth: 1, borderColor: 'rgba(0, 230, 118, 0.3)', marginBottom: theme.spacing.lg },
  badgeText:     { color: theme.colors.primary, fontSize: 11, fontWeight: '700', letterSpacing: 1 },
  
  heroTitle:     { color: theme.colors.text, fontSize: Platform.OS === 'web' && Dimensions.get('window').width > 768 ? 64 : 36, fontWeight: '900', textAlign: 'center', letterSpacing: -1, lineHeight: Platform.OS === 'web' && Dimensions.get('window').width > 768 ? 68 : 40, marginBottom: theme.spacing.lg },
  heroTitleHighlight: { color: theme.colors.primary },
  
  heroSubtitle:  { color: theme.colors.textMuted, fontSize: Platform.OS === 'web' && Dimensions.get('window').width > 768 ? 16 : 14, textAlign: 'center', lineHeight: 24, marginBottom: theme.spacing.xl, maxWidth: 800 },
  subtitleBold:  { color: theme.colors.text, fontWeight: '700' },
  
  ctaButton:     { flexDirection: 'row', alignItems: 'center', backgroundColor: theme.colors.primary, paddingHorizontal: 32, paddingVertical: 16, borderRadius: 30, shadowColor: theme.colors.primary, shadowOffset: { width: 0, height: 4 }, shadowOpacity: 0.3, shadowRadius: 12, elevation: 8 },
  ctaButtonText: { color: '#000', fontSize: 14, fontWeight: '800', letterSpacing: 1 },

  toolSection:   { backgroundColor: theme.colors.card, marginHorizontal: theme.spacing.md, borderRadius: theme.radius.lg, padding: theme.spacing.xl, borderWidth: 1, borderColor: theme.colors.border, maxWidth: 800, alignSelf: 'center', width: '100%' },
  toolTitle:     { color: theme.colors.text, fontSize: 24, fontWeight: '800', marginBottom: theme.spacing.xl, textAlign: 'center' },
  
  sectionLabel:  { color: theme.colors.textMuted, fontSize: 12, fontWeight: "600", letterSpacing: 1, marginBottom: theme.spacing.sm, textTransform: "uppercase" },
  selectorRow:   { flexDirection: "row", flexWrap: "wrap", gap: 8, marginBottom: theme.spacing.xl },
  chip:          { paddingHorizontal: 16, paddingVertical: 8, borderRadius: 20, borderWidth: 1, borderColor: theme.colors.border, backgroundColor: theme.colors.surface },
  chipActive:    { backgroundColor: theme.colors.primary, borderColor: theme.colors.primary },
  chipText:      { color: theme.colors.textMuted, fontSize: 13, fontWeight: "600" },
  chipTextActive:{ color: "#000000", fontWeight: "700" },
  
  btn:           { backgroundColor: theme.colors.primary, padding: theme.spacing.md, borderRadius: theme.radius.md, alignItems: "center", marginTop: theme.spacing.sm },
  btnDisabled:   { opacity: 0.5 },
  btnText:       { color: "#000", fontWeight: "800", fontSize: 16 },
  
  trendRow:      { flexDirection: "row", alignItems: "center", gap: 12, marginBottom: theme.spacing.md },
  trendLabel:    { color: theme.colors.textMuted, fontSize: 14 },
  errorBox:      { backgroundColor: theme.colors.danger + "22", padding: theme.spacing.md, borderRadius: theme.radius.md, borderLeftWidth: 3, borderLeftColor: theme.colors.danger, marginTop: theme.spacing.lg },
  errorText:     { color: theme.colors.danger, fontSize: 13 },

  chartSection:  { marginBottom: theme.spacing.lg },
  chartTitle:    { color: theme.colors.text, fontSize: 18, fontWeight: '800', marginBottom: 6, letterSpacing: 0.5 },
  chartSubtitle: { color: theme.colors.textMuted, fontSize: 13, lineHeight: 20, marginBottom: theme.spacing.md },

  fab:           { position: 'absolute', bottom: 32, right: 32, width: 60, height: 60, borderRadius: 30, backgroundColor: '#25D366', alignItems: 'center', justifyContent: 'center', shadowColor: '#000', shadowOffset: { width: 0, height: 4 }, shadowOpacity: 0.3, shadowRadius: 8, elevation: 6 }
})
