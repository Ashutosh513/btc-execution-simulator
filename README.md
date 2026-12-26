# BTC Execution Simulator

Compares Immediate, TWAP and VWAP execution of one large BTCUSDT futures order, once per day.

## Run
    pip install -r requirements.txt
    pytest
    python run.py --demo                 # offline, fake data
    python run.py --days 60 --qty 50     # real Binance data

Outputs: a summary table, `results.csv` and `slippage.png`.

## Terms
- **Arrival price:** last price before the order starts. Slippage against it includes market drift.
- **Market VWAP:** volume-weighted average price over the execution window.
- **bps:** 0.01%.
- **Participation:** your order as a share of the market volume in that minute.

## Limitations
- No order book: spread and market impact are assumed values in `execution.py`.
- Impact does not carry over to later minutes.
- No fees, funding, latency or partial fills.
- Historical simulation only; it places no orders.
