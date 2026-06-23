import React from "react"
import { View, Text, StyleSheet } from "react-native"
import { MarketSnapshot as ISnapshot } from "../api/tradingApi"
import { theme } from "../theme"

interface Props { snapshot: ISnapshot }

function Row({ label, value, color }: { label: string; value: string; color?: string }) {
  return (
    <View style={styles.row}>
      <Text style={styles.label}>{label}</Text>
      <Text style={[styles.value, color ? { color } : {}]}>{value}</Text>
    </View>
  )
}

export function MarketSnapshot({ snapshot }: Props) {
  const macdColor = snapshot.macd > snapshot.macd_signal
    ? theme.colors.alta : theme.colors.baixa

  return (
    <View style={styles.card}>
      <Text style={styles.title}>📊 Snapshot de Mercado</Text>

      <Row label="Preço Atual"  value={snapshot.current_price.toFixed(4)} />
      <Row label="EMA 9"        value={snapshot.ema_9.toFixed(4)} />
      <Row label="EMA 21"       value={snapshot.ema_21.toFixed(4)} />
      <Row
        label="RSI"
        value={snapshot.rsi.toFixed(1)}
        color={
          snapshot.rsi > 70 ? theme.colors.baixa :
          snapshot.rsi < 30 ? theme.colors.alta  :
          theme.colors.text
        }
      />
      <Row label="MACD"         value={snapshot.macd.toFixed(4)}        color={macdColor} />
      <Row label="BB Superior"  value={snapshot.bb_upper.toFixed(4)} />
      <Row label="BB Inferior"  value={snapshot.bb_lower.toFixed(4)} />

      <View style={styles.levels}>
        <View style={styles.levelGroup}>
          <Text style={[styles.levelTitle, { color: theme.colors.alta }]}>Suportes</Text>
          {snapshot.support.map((s, i) => (
            <Text key={i} style={styles.levelValue}>{s.toFixed(4)}</Text>
          ))}
        </View>
        <View style={styles.levelGroup}>
          <Text style={[styles.levelTitle, { color: theme.colors.baixa }]}>Resistências</Text>
          {snapshot.resistance.map((r, i) => (
            <Text key={i} style={styles.levelValue}>{r.toFixed(4)}</Text>
          ))}
        </View>
      </View>
    </View>
  )
}

const styles = StyleSheet.create({
  card:         { backgroundColor: theme.colors.card, borderRadius: theme.radius.md, padding: theme.spacing.md, marginBottom: theme.spacing.md },
  title:        { color: theme.colors.text, fontWeight: "700", fontSize: 15, marginBottom: theme.spacing.sm },
  row:          { flexDirection: "row", justifyContent: "space-between", paddingVertical: 4, borderBottomWidth: 1, borderBottomColor: theme.colors.border },
  label:        { color: theme.colors.textMuted, fontSize: 13 },
  value:        { color: theme.colors.text, fontSize: 13, fontWeight: "600" },
  levels:       { flexDirection: "row", justifyContent: "space-between", marginTop: theme.spacing.sm },
  levelGroup:   { flex: 1 },
  levelTitle:   { fontWeight: "700", fontSize: 12, marginBottom: 4 },
  levelValue:   { color: theme.colors.textMuted, fontSize: 12 }
})
