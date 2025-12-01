# main.py
import time
import pandas as pd
from datetime import datetime
import alpaca_trade_api as tradeapi
from indicators import MACD, RSI
from config import *

# Initialize Alpaca API
api = tradeapi.REST(API_KEY, API_SECRET, BASE_URL, api_version="v2")

# Ensure log folder exists
import os
os.makedirs("logs", exist_ok=True)
LOG_FILE = "logs/trades.csv"
if not os.path.exists(LOG_FILE):
    pd.DataFrame(columns=["time", "symbol", "side", "price", "reason"]).to_csv(LOG_FILE, index=False)

def log_trade(symbol, side, price, reason):
    """Save trade info to logs/trades.csv"""
    pd.DataFrame(
        [[datetime.now(), symbol, side, price, reason]],
        columns=["time", "symbol", "side", "price", "reason"]
    ).to_csv(LOG_FILE, mode="a", header=False, index=False)

def get_bars(symbol, limit=100):
    """Fetch latest 5-minute bars for a given symbol"""
    try:
        bars = api.get_bars(symbol, "5Min", limit=limit).df

        # Handle new Alpaca DataFrame format
        if bars is None or len(bars) == 0:
            print(f"[{symbol}] No bar data returned")
            return None

        # Reset index and rename columns if needed
        if "timestamp" not in bars.columns:
            bars = bars.reset_index()

        bars = bars.rename(columns={
            "t": "timestamp",
            "o": "open",
            "h": "high",
            "l": "low",
            "c": "close",
            "v": "volume"
        })

        # Only keep these columns
        needed_cols = ["timestamp", "open", "high", "low", "close", "volume"]
        bars = bars[[c for c in needed_cols if c in bars.columns]]

        return bars

    except Exception as e:
        print(f"[{symbol}] Error fetching bars: {e}")
        return None

def analyze(symbol):
    """Analyze trading signals for a given symbol"""
    df = get_bars(symbol)
    if df is None or len(df) < 30:
        return

    # Compute indicators
    df = MACD(df, EMA_SHORT, EMA_LONG, MACD_SIGNAL)
    df = RSI(df, RSI_PERIOD)

    latest = df.iloc[-1]
    prev = df.iloc[-2]
    price = latest["close"]

    # Get position info
    try:
        pos = api.get_position(symbol)
        position = float(pos.qty)
        entry_price = float(pos.avg_entry_price)
    except:
        position = 0
        entry_price = 0

    # BUY SIGNAL
    if (
        latest["MACD"] > latest["Signal"]
        and prev["MACD"] <= prev["Signal"]
        and latest["RSI"] < 65
        and position == 0
    ):
        qty = TRADE_AMOUNT / price
        tif = "day" if not qty.is_integer() else "gtc"  # fractional check
        api.submit_order(symbol=symbol, qty=qty, side="buy", type="market", time_in_force=tif)
        log_trade(symbol, "BUY", price, f"MACD crossover + RSI={latest['RSI']:.1f} | {tif.upper()}")
        print(f"[{symbol}] BUY @ {price:.2f} | MACD crossover + RSI={latest['RSI']:.1f} | {tif.upper()}")

    # SELL SIGNAL
    elif position > 0:
        # Stop-loss
        if price <= entry_price * STOP_LOSS:
            tif = "day" if not position.is_integer() else "gtc"
            api.submit_order(symbol=symbol, qty=position, side="sell", type="market", time_in_force=tif)
            log_trade(symbol, "SELL", price, f"Stop-loss hit | {tif.upper()}")
            print(f"[{symbol}] SELL @ {price:.2f} | Stop-loss hit | {tif.upper()}")

        # Take-profit
        elif price >= entry_price * TAKE_PROFIT:
            tif = "day" if not position.is_integer() else "gtc"
            api.submit_order(symbol=symbol, qty=position, side="sell", type="market", time_in_force=tif)
            log_trade(symbol, "SELL", price, f"Take-profit hit | {tif.upper()}")
            print(f"[{symbol}] SELL @ {price:.2f} | Take-profit hit | {tif.upper()}")

        # Bearish MACD cross or RSI > 70
        elif (
            latest["MACD"] < latest["Signal"]
            and prev["MACD"] >= prev["Signal"]
            and latest["RSI"] > 70
        ):
            tif = "day" if not position.is_integer() else "gtc"
            api.submit_order(symbol=symbol, qty=position, side="sell", type="market", time_in_force=tif)
            log_trade(symbol, "SELL", price, f"Bearish MACD crossover + RSI={latest['RSI']:.1f} | {tif.upper()}")
            print(f"[{symbol}] SELL @ {price:.2f} | Bearish MACD crossover + RSI={latest['RSI']:.1f} | {tif.upper()}")

def main():
    print("🚀 Starting hybrid trading bot (day + swing mode)")
    print(f"Tracking: {', '.join(SYMBOLS)}\n")

    try:
        while True:
            for symbol in SYMBOLS:
                try:
                    analyze(symbol)
                except Exception as e:
                    print(f"[{symbol}] Error: {e}")
            print(f"\nCycle complete @ {datetime.now().strftime('%H:%M:%S')} | Sleeping {CHECK_INTERVAL/60:.0f} min...\n")
            time.sleep(CHECK_INTERVAL)
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped safely by user.\n")

if __name__ == "__main__":
    main()

