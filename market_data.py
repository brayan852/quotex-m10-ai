import requests
import pandas as pd
from datetime import datetime, timedelta
import pytz
from config import TIMEZONE, TWELVE_DATA_API_KEY

tz = pytz.timezone(TIMEZONE)

def get_available_pairs():
    return [
        "EUR/USD", "GBP/USD", "USD/JPY", "AUD/USD",
        "EUR/GBP", "USD/CAD", "USD/CHF", "NZD/USD",
        "BTC/USD", "ETH/USD"
    ]

def fetch_candles(symbol, interval="1min", limit=100):
    try:
        url = f"https://api.twelvedata.com/time_series"
        params = {
            "symbol": symbol,
            "interval": interval,
            "outputsize": limit,
            "apikey": TWELVE_DATA_API_KEY
        }
        r = requests.get(url, params=params, timeout=30)
        data = r.json()
        
        if "values" not in data:
            return None
        
        df = pd.DataFrame(data["values"])
        df = df.iloc[::-1].reset_index(drop=True)
        df["datetime"] = pd.to_datetime(df["datetime"])
        df["open"] = df["open"].astype(float)
        df["high"] = df["high"].astype(float)
        df["low"] = df["low"].astype(float)
        df["close"] = df["close"].astype(float)
        
        return df
    except Exception as e:
        print(f"Error obteniendo datos: {e}")
        return None

def aggregate_m10(df_1min):
    if df_1min is None or len(df_1min) < 10:
        return None
    
    df = df_1min.copy()
    df.set_index("datetime", inplace=True)
    
    m10 = df.resample("10min").agg({
        "open": "first",
        "high": "max",
        "low": "min",
        "close": "last"
    }).dropna()
    
    return m10.reset_index()

def get_next_m10_time():
    now = datetime.now(tz)
    minutes = now.minute
    next_min = ((minutes // 10) + 1) * 10
    if next_min >= 60:
        next_min = 0
        next_time = (now + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
    else:
        next_time = now.replace(minute=next_min, second=0, microsecond=0)
    return next_time
