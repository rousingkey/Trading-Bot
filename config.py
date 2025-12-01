# config.py
# Configuration file for Alpaca trading bot

API_KEY = "PK7IBHKG53UF2QDDD5Z4XGP2YD"
API_SECRET = "6djYr1TRyrYQqwZUkuXQUQCB5G5PvRHjPx2wsMvU8YQp"
BASE_URL = "https://paper-api.alpaca.markets"  # Paper trading endpoint

# Stocks to monitor
SYMBOLS = ["SPY", "AAPL", "MSFT", "AMZN", "GOOG", "NVDA", "TSLA", "META", "NFLX", "AMD", "JPM", "BAC", "XOM"]

# Trading parameters
TRADE_AMOUNT = 10000     # dollars per position
CHECK_INTERVAL = 60      # seconds (5 minutes)
STOP_LOSS = 0.97          # -3%
TAKE_PROFIT = 1.07        # +7%

# Indicator parameters
RSI_PERIOD = 14
EMA_SHORT = 12
EMA_LONG = 26
MACD_SIGNAL = 9
