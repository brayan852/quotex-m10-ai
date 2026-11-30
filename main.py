from fastapi import FastAPI
import uvicorn
import threading
from telegram_bot import main as iniciar_bot

app = FastAPI()

@app.get("/")
def root():
    return {"mensaje": "QUOTEX M10 ULTIMATE AI está activo", "estado": "ejecutándose"}

@app.get("/health")
def health():
    return {"status": "ok"}

def run_bot():
    iniciar_bot()

if __name__ == "__main__":
    bot_thread = threading.Thread(target=run_bot)
    bot_thread.daemon = True
    bot_thread.start()
    print("🚀 Servidor y Bot iniciados correctamente")
    uvicorn.run(app, host="0.0.0.0", port=8000)
