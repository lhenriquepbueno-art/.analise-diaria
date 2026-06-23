"""
Executa um backtest via linha de comando e exibe
um relatório formatado no terminal.

Uso:
    python -m scripts.run_backtest --ticker BRL=X --start 2024-01-01 --end 2024-12-31
"""
import sys, os, argparse
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.backtest_engine import BacktestEngine


def print_report(result):
    sep = "─" * 50
    print(f"\n{'═' * 50}")
    print(f"  📊 RELATÓRIO DE BACKTEST — {result.ticker}")
    print(f"{'═' * 50}")
    print(f"  Período:        {result.start_date} → {result.end_date}")
    print(f"  Intervalo:      {result.interval}")
    print(f"  Capital Inicial: R$ {result.initial_capital:,.2f}")
    print(f"  Capital Final:   R$ {result.final_capital:,.2f}")
    print(sep)
    print(f"  Total de Trades: {result.total_trades}")
    print(f"  ✅ Wins:          {result.wins}")
    print(f"  ❌ Losses:        {result.losses}")
    print(sep)
    print(f"  Win Rate:        {result.win_rate:.1f}%")
    print(f"  Retorno Total:   {result.total_return:.2f}%")
    print(f"  Retorno Médio:   {result.avg_return:.4f}%")
    print(f"  Sharpe Ratio:    {result.sharpe_ratio:.2f}")
    print(f"  Max Drawdown:    {result.max_drawdown:.2f}%")
    print(f"  Profit Factor:   {result.profit_factor:.2f}")
    print(f"{'═' * 50}\n")

    # Top 5 trades
    sorted_trades = sorted(result.trades, key=lambda t: t.pnl_pct, reverse=True)
    print("  🏆 Top 5 Melhores Trades:")
    for t in sorted_trades[:5]:
        print(f"    {t.direction:5} | {t.entry_date[:10]} | "
              f"Entrada: {t.entry_price:.4f} → Saída: {t.exit_price:.4f} | "
              f"{t.result} | {t.pnl_pct:+.2f}%")
    print()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Backtest de Day Trade")
    parser.add_argument("--ticker",   default="BRL=X")
    parser.add_argument("--interval", default="1h")
    parser.add_argument("--start",    default="2024-01-01")
    parser.add_argument("--end",      default="2024-12-31")
    parser.add_argument("--capital",  type=float, default=10000.0)
    parser.add_argument("--risk",     type=float, default=1.0)
    args = parser.parse_args()

    engine = BacktestEngine(
        ticker=args.ticker, interval=args.interval,
        start_date=args.start, end_date=args.end,
        initial_capital=args.capital, risk_per_trade=args.risk
    )
    result = engine.run()
    print_report(result)
