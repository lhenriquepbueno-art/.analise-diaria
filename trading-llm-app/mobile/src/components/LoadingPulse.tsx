import React, { useEffect, useRef } from "react"
import { Animated, View, Text, StyleSheet } from "react-native"
import { theme } from "../theme"

export function LoadingPulse() {
  const opacity = useRef(new Animated.Value(0.3)).current

  useEffect(() => {
    Animated.loop(
      Animated.sequence([
        Animated.timing(opacity, { toValue: 1,   duration: 800, useNativeDriver: true }),
        Animated.timing(opacity, { toValue: 0.3, duration: 800, useNativeDriver: true }),
      ])
    ).start()
  }, [])

  return (
    <View style={styles.container}>
      <Animated.View style={[styles.circle, { opacity }]} />
      <Text style={styles.text}>Analisando mercado com IA...</Text>
    </View>
  )
}

const styles = StyleSheet.create({
  container: { alignItems: "center", justifyContent: "center", gap: 16, flex: 1 },
  circle:    {
    width: 60, height: 60, borderRadius: 30,
    backgroundColor: theme.colors.primary
  },
  text: { color: theme.colors.textMuted, fontSize: 14 }
})
