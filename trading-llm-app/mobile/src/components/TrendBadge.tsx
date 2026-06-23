import React from "react"
import { View, Text, StyleSheet } from "react-native"
import { theme } from "../theme"

interface Props { trend: "ALTA" | "BAIXA" | "LATERAL" }

export function TrendBadge({ trend }: Props) {
  // Configuração inline para garantir resiliência caso o tema demore a carregar no web
  const cores = theme?.colors || { alta: "#3FB950", baixa: "#F85149", lateral: "#D29922" };
  
  const config = {
    ALTA:    { label: "▲ ALTA",    color: cores.alta    },
    BAIXA:   { label: "▼ BAIXA",   color: cores.baixa   },
    LATERAL: { label: "◆ LATERAL", color: cores.lateral },
  };

  const current = config[trend] || config["LATERAL"];

  return (
    <View style={[styles.badge, { backgroundColor: current.color + "22", borderColor: current.color }]}>
      <Text style={[styles.text, { color: current.color }]}>{current.label}</Text>
    </View>
  )
}

const styles = StyleSheet.create({
  badge: { paddingHorizontal: 12, paddingVertical: 6, borderRadius: 20, borderWidth: 1, alignSelf: "flex-start" },
  text: { fontWeight: "700", fontSize: 13, letterSpacing: 1 }
})