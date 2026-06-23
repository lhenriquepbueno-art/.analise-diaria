"""
Motor de backtest que simula operações de day trade usando dados históricos reais.
"""
import pandas as pd
import numpy as np
import yfinance as yf
from app.models.schemas import TradeResult, BacktestResponse
import logging

logger = logging.getLogger(__name__)


class BacktestEngine:

    def __init__(
        self,
        ticker:          str,
        interval:        str,
        start_date:      str,
        end_date:        str,
        initial_capital: float = 10000.0,
        risk_per_trade:  float = 1.0
    ):
        self.ticker           = ticker
        self.interval         = interval
        self.start_date       = start_date
        self.end_date         = end_date
        self.initial_capital  = initial_capital
        self.risk_per_trade   = risk_per_trade / 100

    def _fetch_data(self) -> pd.DataFrame:
        logger.info(f"Backtest: baixando dados {self.ticker}")
        df = yf.download(
            tickers=self.ticker,
            start=self.start_date,
            end=self.end_date,
            interval=self.interval,
            progress=False,
            auto_adjust=True
        )
        if df.empty:
            raise ValueError(f"Sem dados para {self.ticker} no período informado.")
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df.dropna(inplace=True)
        return df

    def _add_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        df["EMA_9"]  = df["Close"].ewm(span=9,  adjust=False).mean()
        df["EMA_21"] = df["Close"].ewm(span=21, adjust=False).mean()

        delta = df["Close"].diff()
        gain  = delta.clip(lower=0).rolling(14).mean()
        loss  = (-delta.clip(upper=0)).rolling(14).mean()
        df["RSI"] = 100 - (100 / (1 + gain / loss.replace(0, np.nan)))

        ema12 = df["Close"].ewm(span=12, adjust=False).mean()
        ema26 = df["Close"].ewm(span=26, adjust=False).mean()
        df["MACD"]        = ema12 - ema26
        df["MACD_Signal"] = df["MACD"].ewm(span=9, adjust=False).mean()

        high_low   = df["High"] - df["Low"]
        high_close = (df["High"] - df["Close"].shift()).abs()
        low_close  = (df["Low"]  - df["Close"].shift()).abs()
        tr         = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        df["ATR"]  = tr.rolling(14).mean()

        return df.dropna()

    def _generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        ema_cross_up   = (df["EMA_9"] > df["EMA_21"]) & (df["EMA_9"].shift() <= df["EMA_21"].shift())
        ema_cross_down = (df["EMA_9"] < df["EMA_21"]) & (df["EMA_9"].shift() >= df["EMA_21"].shift())

        df["Signal"] = 0
        df.loc[ema_cross_up   & (df["RSI"] > 50) & (df["MACD"] > df["MACD_Signal"]), "Signal"] =  1
        df.loc[ema_cross_down & (df["RSI"] < 50) & (df["MACD"] < df["MACD_Signal"]), "Signal"] = -1
        return df

    def _simulate_trades(self, df: pd.DataFrame) -> list[TradeResult]:
        trades     = []
        capital    = self.initial_capital

        for i in range(1, len(df) - 1):
            row = df.iloc[i]
            if row["Signal"] == 0:
                continue

            direction    = "LONG" if row["Signal"] == 1 else "SHORT"
            entry_price  = float(row["Close"])
            atr          = float(row["ATR"])

            if direction == "LONG":
                stop_loss = entry_price - (1.5 * atr)
                target    = entry_price + (3.0 * atr)
            else:
                stop_loss = entry_price + (1.5 * atr)
                target    = entry_price - (3.0 * atr)

            result      = "NEUTRAL"
            exit_price  = entry_price
            exit_idx    = min(i + 20, len(df) - 1)

            for j in range(i + 1, exit_idx + 1):
                future = df.iloc[j]
                if direction == "LONG":
                    if float(future["Low"]) <= stop_loss:
                        result     = "LOSS"
                        exit_price = stop_loss
                        break
                    if float(future["High"]) >= target:
                        result     = "WIN"
                        exit_price = target
                        break
                else:
                    if float(future["High"]) >= stop_loss:
                        result     = "LOSS"
                        exit_price = stop_loss
                        break
                    if float(future["Low"]) <= target:
                        result     = "WIN"
                        exit_price = target
                        break

            if direction == "LONG":
                pnl_pct = (exit_price - entry_price) / entry_price * 100
            else:
                pnl_pct = (entry_price - exit_price) / entry_price * 100

            risk_amount = capital * self.risk_per_trade
            pnl_value   = risk_amount * (pnl_pct / 100) * (1.5 if result == "WIN" else 1.0)
            capital += pnl_value

            trades.append(TradeResult(
                entry_date  = str(df.index[i]),
                exit_date   = str(df.index[min(i + 1, len(df) - 1)]),
                direction   = direction,
                entry_price = round(entry_price, 4),
                exit_price  = round(exit_price,  4),
                stop_loss   = round(stop_loss,   4),
                target      = round(target,      4),
                result      = result,
                pnl_pct     = round(pnl_pct,     4),
                pnl_value   = round(pnl_value,   2)
            ))
        return trades

    def _calculate_metrics(self, trades: list[TradeResult]) -> dict:
        if not trades:
            return {"win_rate": 0, "avg_return": 0, "total_return": 0, "sharpe_ratio": 0, "max_drawdown": 0, "profit_factor": 0}

        returns = [t.pnl_pct for t in trades]
        wins    = [t for t in trades if t.result == "WIN"]
        losses  = [t for t in trades if t.result == "LOSS"]

        win_rate     = len(wins) / len(trades) * 100
        avg_return   = float(np.mean(returns))
        total_return = float(np.sum(returns))

        std_returns = float(np.std(returns)) if len(returns) > 1 else 1
        sharpe      = (avg_return / std_returns) * np.sqrt(252) if std_returns else 0

        cumulative   = np.cumsum(returns)
        peak         = np.maximum.accumulate(cumulative)
        drawdown     = cumulative - peak
        max_dd       = float(np.min(drawdown)) if len(drawdown) > 0 else 0.0

        gross_profit = sum(t.pnl_pct for t in wins)   if wins   else 0
        gross_loss   = abs(sum(t.pnl_pct for t in losses)) if losses else 1
        profit_factor = gross_profit / gross_loss if gross_loss else 0.0

        return {
            "win_rate": round(win_rate, 2),
            "avg_return": round(avg_return, 4),
            "total_return": round(total_return, 2),
            "sharpe_ratio": round(sharpe, 2),
            "max_drawdown": round(max_dd, 2),
            "profit_factor": round(profit_factor, 2)
        }

    def run(self) -> BacktestResponse:
        df_raw     = self._fetch_data()
        df_ind     = self._add_indicators(df_raw)
        df_signals = self._generate_signals(df_ind)
        trades     = self._simulate_trades(df_signals)
        metrics    = self._calculate_metrics(trades)

        final_capital = self.initial_capital * (1 + (metrics.get("total_return", 0) / 100))

        return BacktestResponse(
            ticker          = self.ticker,
            interval        = self.interval,
            start_date      = self.start_date,
            end_date        = self.end_date,
            initial_capital = self.initial_capital,
            final_capital   = round(final_capital, 2),
            total_trades    = len(trades),
            wins            = len([t for t in trades if t.result == "WIN"]),
            losses          = len([t for t in trades if t.result == "LOSS"]),
            win_rate        = metrics.get("win_rate", 0.0),
            avg_return      = metrics.get("avg_return", 0.0),
            total_return    = metrics.get("total_return", 0.0),
            sharpe_ratio    = metrics.get("sharpe_ratio", 0.0),
            max_drawdown    = metrics.get("max_drawdown", 0.0),
            profit_factor   = metrics.get("profit_factor", 0.0),
            trades          = trades
        )
