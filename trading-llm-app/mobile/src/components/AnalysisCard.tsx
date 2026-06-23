import React, { useState } from "react"
import { View, Text, ScrollView, TouchableOpacity, StyleSheet } from "react-native"
import { theme } from "../theme"

interface Props { analysis: string; disclaimer: string }

export function AnalysisCard({ analysis, disclaimer }: Props) {
  const [expanded, setExpanded] = useState(true)

  return (
    <View style={styles.card}>
      <TouchableOpacity
        style={styles.header}
        onPress={() => setExpanded(e => !e)}
      >
        <Text style={styles.title}>🤖 Análise IA</Text>
        <Text style={styles.toggle}>{expanded ? "▲" : "▼"}</Text>
      </TouchableOpacity>

      {expanded && (
        <>
          <ScrollView
            style={styles.content}
            nestedScrollEnabled
            showsVerticalScrollIndicator={false}
          >
            <Text style={styles.analysisText}>{analysis}</Text>
          </ScrollView>
          <View style={styles.disclaimerBox}>
            <Text style={styles.disclaimerText}>{disclaimer}</Text>
          </View>
        </>
      )}
    </View>
  )
}

const styles = StyleSheet.create({
  card:           { backgroundColor: theme.colors.card, borderRadius: theme.radius.md, marginBottom: theme.spacing.md, overflow: "hidden" },
  header:         { flexDirection: "row", justifyContent: "space-between", alignItems: "center", padding: theme.spacing.md },
  title:          { color: theme.colors.text, fontWeight: "700", fontSize: 15 },
  toggle:         { color: theme.colors.textMuted, fontSize: 16 },
  content:        { maxHeight: 350, paddingHorizontal: theme.spacing.md },
  analysisText:   { color: theme.colors.text, fontSize: 13, lineHeight: 20 },
  disclaimerBox:  { backgroundColor: theme.colors.warning + "22", margin: theme.spacing.md, padding: theme.spacing.sm, borderRadius: theme.radius.sm, borderLeftWidth: 3, borderLeftColor: theme.colors.warning },
  disclaimerText: { color: theme.colors.warning, fontSize: 11, lineHeight: 16 }
})
