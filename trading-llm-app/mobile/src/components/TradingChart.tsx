import React, { useEffect, useRef } from "react";
import { Platform, View, Text, StyleSheet } from "react-native";
import { theme } from "../theme";
import { createChart, CandlestickSeries, ColorType, CrosshairMode, LineStyle } from "lightweight-charts";

// Tipagem básica para os dados
export interface CandleData {
  time: number;
  open: number;
  high: number;
  low: number;
  close: number;
}

interface TradingChartProps {
  data: CandleData[];
  supportLines?: number[];
  resistanceLines?: number[];
}

export const TradingChart: React.FC<TradingChartProps> = ({ data, supportLines = [], resistanceLines = [] }) => {
  const chartContainerRef = useRef<any>(null);
  const chartInstanceRef = useRef<any>(null);

  useEffect(() => {
    if (Platform.OS !== "web") return;
    if (!chartContainerRef.current) return;
    if (!data || data.length === 0) return;

    // Clean up previous chart
    if (chartInstanceRef.current) {
      chartInstanceRef.current.remove();
      chartInstanceRef.current = null;
    }

    const container = chartContainerRef.current;

    const chart = createChart(container, {
      layout: {
        background: { type: ColorType.Solid, color: 'transparent' },
        textColor: '#888',
      },
      grid: {
        vertLines: { color: 'rgba(255,255,255,0.04)' },
        horzLines: { color: 'rgba(255,255,255,0.04)' },
      },
      crosshair: {
        mode: CrosshairMode.Normal,
      },
      rightPriceScale: {
        borderColor: 'rgba(255,255,255,0.1)',
      },
      timeScale: {
        borderColor: 'rgba(255,255,255,0.1)',
        timeVisible: true,
        secondsVisible: false,
      },
      width: container.clientWidth,
      height: 320,
    });

    chartInstanceRef.current = chart;

    const candleSeries = chart.addSeries(CandlestickSeries, {
      upColor: '#00E676',
      downColor: '#EF5350',
      borderVisible: false,
      wickUpColor: '#00E676',
      wickDownColor: '#EF5350',
    });

    candleSeries.setData(data as any);

    // Add Support Lines (COMPRA)
    supportLines.forEach((price) => {
      candleSeries.createPriceLine({
        price: price,
        color: '#00E676',
        lineWidth: 2,
        lineStyle: LineStyle.Solid,
        axisLabelVisible: true,
        title: '   COMPRA',
      });
    });

    // Add Resistance Lines (VENDA)
    resistanceLines.forEach((price) => {
      candleSeries.createPriceLine({
        price: price,
        color: '#EF5350',
        lineWidth: 2,
        lineStyle: LineStyle.Solid,
        axisLabelVisible: true,
        title: '   VENDA',
      });
    });

    // Fit all data into the view
    chart.timeScale().fitContent();

    // Handle resize
    const handleResize = () => {
      if (chartInstanceRef.current && container) {
        chartInstanceRef.current.applyOptions({ width: container.clientWidth });
      }
    };

    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      if (chartInstanceRef.current) {
        chartInstanceRef.current.remove();
        chartInstanceRef.current = null;
      }
    };
  }, [data, supportLines, resistanceLines]);

  if (Platform.OS !== "web") {
    return (
      <View style={styles.fallbackContainer}>
        <Text style={styles.fallbackText}>
          Gráficos interativos estão disponíveis apenas na versão Web no momento.
        </Text>
      </View>
    );
  }

  return (
    <View style={styles.container}>
      <div
        ref={chartContainerRef}
        style={{
          width: "100%",
          height: 320,
          position: "relative",
        }}
      />
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    width: "100%" as any,
    height: 320,
    backgroundColor: theme.colors.surface,
    borderRadius: theme.radius.md,
    overflow: "hidden",
    borderWidth: 1,
    borderColor: theme.colors.border,
    marginBottom: theme.spacing.lg,
  },
  fallbackContainer: {
    width: "100%" as any,
    height: 320,
    backgroundColor: theme.colors.surface,
    borderRadius: theme.radius.md,
    justifyContent: "center",
    alignItems: "center",
    borderWidth: 1,
    borderColor: theme.colors.border,
    marginBottom: theme.spacing.lg,
    padding: theme.spacing.md,
  },
  fallbackText: {
    color: theme.colors.textMuted,
    textAlign: "center",
  },
});
