# indicators.py
import pandas as pd

def EMA(series, period):
    """Exponential Moving Average"""
    return series.ewm(span=period, adjust=False).mean()

def MACD(df, short=12, long=26, signal=9):
    """Moving Average Convergence Divergence"""
    df["EMA_short"] = EMA(df["close"], short)
    df["EMA_long"] = EMA(df["close"], long)
    df["MACD"] = df["EMA_short"] - df["EMA_long"]
    df["Signal"] = EMA(df["MACD"], signal)
    return df

def RSI(df, period=14):
    """Relative Strength Index"""
    delta = df["close"].diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()
    rs = avg_gain / avg_loss
    df["RSI"] = 100 - (100 / (1 + rs))
    return df

