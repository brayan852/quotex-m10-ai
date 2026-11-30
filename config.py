import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
TIMEZONE = os.getenv("TIMEZONE", "America/Santo_Domingo")
TWELVE_DATA_API_KEY = os.getenv("TWELVE_DATA_API_KEY", "demo")

PAIRS = {
    "EUR/USD": "EUR/USD",
    "GBP/USD": "GBP/USD",
    "USD/JPY": "USD/JPY",
    "AUD/USD": "AUD/USD",
    "EUR/GBP": "EUR/GBP",
    "USD/CAD": "USD/CAD",
    "USD/CHF": "USD/CHF",
    "NZD/USD": "NZD/USD",
    "BTC/USD": "BTC/USD",
    "ETH/USD": "ETH/USD"
}

M10_MINUTES = [0, 10, 20, 30, 40, 50]
