import pandas as pd
import numpy as np

def ema(series, period):
    return series.ewm(span=period, adjust=False).mean()

def sma(series, period):
    return series.rolling(window=period).mean()

def rsi(series, period=14):
    delta = series.diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = gain.rolling(window=period).mean()
    avg_loss = loss.rolling(window=period).mean()
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))

def macd(series, fast=12, slow=26, signal=9):
    ema_fast = ema(series, fast)
    ema_slow = ema(series, slow)
    macd_line = ema_fast - ema_slow
    signal_line = ema(macd_line, signal)
    histogram = macd_line - signal_line
    return macd_line, signal_line, histogram

def bollinger_bands(series, period=20, std_dev=2):
    sma_mid = sma(series, period)
    std = series.rolling(window=period).std()
    upper = sma_mid + (std * std_dev)
    lower = sma_mid - (std * std_dev)
    return upper, sma_mid, lower

def atr(df, period=14):
    high = df["high"]
    low = df["low"]
    close = df["close"]
    tr1 = high - low
    tr2 = abs(high - close.shift())
    tr3 = abs(low - close.shift())
    tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    return tr.rolling(window=period).mean()

def heikin_ashi(df):
    ha = df.copy()
    ha["ha_close"] = (df["open"] + df["high"] + df["low"] + df["close"]) / 4
    ha["ha_open"] = (ha["ha_open"].shift(1) + ha["ha_close"].shift(1)) / 2
    ha.loc[0, "ha_open"] = df.loc[0, "open"]
    ha["ha_high"] = ha[["high", "ha_open", "ha_close"]].max(axis=1)
    ha["ha_low"] = ha[["low", "ha_open", "ha_close"]].min(axis=1)
    return ha

def detect_candle_patterns(df):
    patterns = []
    for i in range(len(df)):
        o, h, l, c = df.loc[i, "open"], df.loc[i, "high"], df.loc[i, "low"], df.loc[i, "close"]
        body = abs(c - o)
        total_range = h - l
        upper_wick = h - max(o, c)
        lower_wick = min(o, c) - l
        
        if total_range == 0:
            patterns.append("neutral")
            continue
        
        body_pct = body / total_range
        direction = "bullish" if c > o else "bearish"
        
        if body_pct < 0.1:
            patterns.append("doji")
        elif direction == "bullish" and lower_wick > body * 2 and upper_wick < body:
            patterns.append("hammer")
        elif direction == "bearish" and upper_wick > body * 2 and lower_wick < body:
            patterns.append("shooting_star")
        elif body_pct > 0.8:
            patterns.append("marubozu_" + direction)
        else:
            patterns.append(direction)
    
    df["pattern"] = patterns
    return df
