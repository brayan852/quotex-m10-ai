import pandas as pd
from datetime import datetime
import pytz
from config import TIMEZONE
from market_data import fetch_candles, aggregate_m10, get_next_m10_time
from indicators import *

tz = pytz.timezone(TIMEZONE)

def analyze_symbol(symbol):
    now = datetime.now(tz)
    next_m10 = get_next_m10_time()
    
    result = {
        "symbol": symbol,
        "analysis_time": now.strftime("%H:%M:%S"),
        "entry_time": next_m10.strftime("%H:%M:%S"),
        "close_time": next_m10.replace(minute=next_m10.minute + 10).strftime("%H:%M:%S"),
        "buy_score": 0,
        "sell_score": 0,
        "confidence": 0,
        "direction": "NEUTRAL",
        "confirmations": [],
        "warnings": [],
        "regime": "INDEFINIDO"
    }
    
    df_1min = fetch_candles(symbol, interval="1min", limit=120)
    if df_1min is None or len(df_1min) < 30:
        result["warnings"].append("⚠️ No se pudieron obtener datos suficientes")
        return result
    
    df = aggregate_m10(df_1min)
    if df is None or len(df) < 15:
        result["warnings"].append("⚠️ No hay suficientes velas M10 para analizar")
        return result
    
    close = df["close"]
    
    df["ema9"] = ema(close, 9)
    df["ema20"] = ema(close, 20)
    df["ema50"] = ema(close, 50)
    df["rsi"] = rsi(close, 14)
    df["macd"], df["macd_signal"], df["macd_hist"] = macd(close)
    df["bb_upper"], df["bb_mid"], df["bb_lower"] = bollinger_bands(close)
    df["atr"] = atr(df)
    
    latest = df.iloc[-1]
    prev = df.iloc[-2]
    
    # === TENDENCIA ===
    if latest["ema9"] > latest["ema20"] > latest["ema50"]:
        result["buy_score"] += 20
        result["confirmations"].append("✅ Tendencia alcista (EMA9 > EMA20 > EMA50)")
        result["regime"] = "TENDENCIA ALCISTA"
    elif latest["ema9"] < latest["ema20"] < latest["ema50"]:
        result["sell_score"] += 20
        result["confirmations"].append("✅ Tendencia bajista (EMA9 < EMA20 < EMA50)")
        result["regime"] = "TENDENCIA BAJISTA"
    else:
        result["regime"] = "MERCADO LATERAL"
    
    # === RSI ===
    if latest["rsi"] < 30:
        result["buy_score"] += 15
        result["confirmations"].append("✅ RSI en sobreventa (< 30)")
    elif latest["rsi"] > 70:
        result["sell_score"] += 15
        result["confirmations"].append("✅ RSI en sobrecompra (> 70)")
    
    # === MACD ===
    if latest["macd"] > latest["macd_signal"] and prev["macd"] <= prev["macd_signal"]:
        result["buy_score"] += 20
        result["confirmations"].append("✅ MACD cruzó al alza")
    elif latest["macd"] < latest["macd_signal"] and prev["macd"] >= prev["macd_signal"]:
        result["sell_score"] += 20
        result["confirmations"].append("✅ MACD cruzó a la baja")
    elif latest["macd"] > latest["macd_signal"]:
        result["buy_score"] += 10
        result["confirmations"].append("✅ MACD por encima de su señal")
    elif latest["macd"] < latest["macd_signal"]:
        result["sell_score"] += 10
        result["confirmations"].append("✅ MACD por debajo de su señal")
    
    # === BANDAS DE BOLLINGER ===
    if latest["close"] <= latest["bb_lower"]:
        result["buy_score"] += 15
        result["confirmations"].append("✅ Precio toca banda inferior Bollinger")
    elif latest["close"] >= latest["bb_upper"]:
        result["sell_score"] += 15
        result["confirmations"].append("✅ Precio toca banda superior Bollinger")
    
    # === CRUCE DE EMAS ===
    if latest["ema20"] > latest["ema50"] and prev["ema20"] <= prev["ema50"]:
        result["buy_score"] += 20
        result["confirmations"].append("✅ EMA20 cruzó al alza a EMA50")
    elif latest["ema20"] < latest["ema50"] and prev["ema20"] >= prev["ema50"]:
        result["sell_score"] += 20
        result["confirmations"].append("✅ EMA20 cruzó a la baja a EMA50")
    
    # === DECISIÓN FINAL ===
    buy = result["buy_score"]
    sell = result["sell_score"]
    
    if buy > sell and buy >= 25:
        result["direction"] = "COMPRA"
        result["confidence"] = min(95, 50 + int((buy - sell) * 1.5))
    elif sell > buy and sell >= 25:
        result["direction"] = "VENTA"
        result["confidence"] = min(95, 50 + int((sell - buy) * 1.5))
    else:
        result["direction"] = "SIN SEÑAL CLARA"
        result["confidence"] = 0
        result["warnings"].append("⚠️ No hay suficiente confluencia — operación no recomendada")
    
    return result
