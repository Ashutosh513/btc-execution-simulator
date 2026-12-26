"""Backtest execution strategies on the same parent order, once per day."""
import argparse
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import data, execution as ex

def backtest(df, qty, side, hour, minutes, lookback):
    df = df[df.volume > 0].copy()
    df["date"] = df.time.dt.date
    df["minute"] = df.time.dt.hour * 60 + df.time.dt.minute
    start = hour * 60
    w = df[(df.minute >= start) & (df.minute < start + minutes)]
    days = [g for _, g in w.groupby("date") if len(g) == minutes]
    if len(days) <= lookback:
        raise SystemExit("Not enough complete days: increase --days or lower --lookback.")
    results = []
    for i in range(lookback, len(days)):
        d = days[i]
        volume = d.volume.to_numpy()
        price = d.quote_volume.to_numpy() / volume          # each minute's VWAP
        profile = np.mean([p.volume.to_numpy() for p in days[i - lookback:i]], axis=0)
        arrival = df.close[df.time < d.time.iloc[0]].iloc[-1]  # last price before start
        market_vwap = d.quote_volume.sum() / volume.sum()
        schedules = {"Immediate": ex.immediate(qty, minutes),
                     "TWAP": ex.twap(qty, minutes),
                     "VWAP": ex.vwap(qty, profile)}
        for name, s in schedules.items():
            fills = ex.fill_prices(s, price, volume, side)
            avg = np.sum(fills * s) / qty
            results.append({"date": d.date.iloc[0], "strategy": name, "avg_fill": avg,
                            "vs_arrival_bps": ex.slippage_bps(avg, arrival, side),
                            "vs_vwap_bps": ex.slippage_bps(avg, market_vwap, side),
                            "max_participation_pct": np.max(s / volume) * 100})
    return pd.DataFrame(results)

def main():
    a = argparse.ArgumentParser()
    a.add_argument("--demo", action="store_true", help="use synthetic data (offline)")
    a.add_argument("--days", type=int, default=30)
    a.add_argument("--qty", type=float, default=50, help="order size in BTC")
    a.add_argument("--side", choices=["buy", "sell"], default="buy")
    a.add_argument("--hour", type=int, default=14, help="start hour, UTC")
    a.add_argument("--minutes", type=int, default=60)
    a.add_argument("--lookback", type=int, default=7)
    args = a.parse_args()

    df = data.synthetic(args.days) if args.demo else data.download(args.days)
    res = backtest(df, args.qty, 1 if args.side == "buy" else -1,
                   args.hour, args.minutes, args.lookback)
    summary = res.groupby("strategy")[["vs_arrival_bps", "vs_vwap_bps",
                                       "max_participation_pct"]].agg(["mean", "std"]).round(2)
    print("SYNTHETIC DATA" if args.demo else "Binance BTCUSDT futures")
    print(f"{res.date.nunique()} days tested\n{summary.T}")
    res.to_csv("results.csv", index=False)
    res.boxplot(column="vs_vwap_bps", by="strategy")
    plt.suptitle("")
    plt.title("Slippage vs market VWAP (lower is better)" + (" - SYNTHETIC" if args.demo else ""))
    plt.ylabel("basis points")
    plt.savefig("slippage.png", dpi=150)

if __name__ == "__main__":
    main()
