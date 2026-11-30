from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove
from telegram.ext import Updater, CommandHandler, MessageHandler, Filters, ConversationHandler, CallbackContext
from config import TELEGRAM_TOKEN
from market_data import get_available_pairs
from analysis_engine import analyze_symbol

SELECT_PAIR = 1

def start(update: Update, context: CallbackContext):
    update.message.reply_text(
        "🤖 *QUOTEX M10 ULTIMATE AI*\n\n"
        "Sistema de Análisis de Mercado M10\n\n"
        "Comandos disponibles:\n"
        "/analiza — 📊 Iniciar análisis\n"
        "/pares — 💱 Ver instrumentos disponibles\n"
        "/ayuda — ℹ️ Información de uso",
        parse_mode="Markdown"
    )

def ayuda(update: Update, context: CallbackContext):
    update.message.reply_text(
        "ℹ️ *AYUDA — QUOTEX M10 ULTIMATE AI*\n\n"
        "Este bot realiza análisis técnico completo y te indica:\n"
        "• Dirección sugerida: COMPRA o VENTA\n"
        "• Hora exacta de entrada y caducidad\n"
        "• Nivel de confianza y confirmaciones\n\n"
        "⚠️ *Importante:* Esta señal es educativa. "
        "Confirma siempre en el gráfico de Quotex antes de operar.",
        parse_mode="Markdown"
    )

def pares(update: Update, context: CallbackContext):
    lista = "\n".join(f"• {p}" for p in get_available_pairs())
    update.message.reply_text(f"💱 *Instrumentos disponibles:*\n\n{lista}", parse_mode="Markdown")

def estado(update: Update, context: CallbackContext):
    update.message.reply_text("🟢 Sistema activo y listo para analizar")

def analiza(update: Update, context: CallbackContext):
    botones = [[p] for p in get_available_pairs()]
    markup = ReplyKeyboardMarkup(botones, one_time_keyboard=True, resize_keyboard=True)
    update.message.reply_text(
        "📊 *QUOTEX M10 ULTIMATE AI*\n"
        "Selecciona el instrumento que deseas analizar:",
        reply_markup=markup,
        parse_mode="Markdown"
    )
    return SELECT_PAIR

def select_pair(update: Update, context: CallbackContext):
    symbol = update.message.text.strip()
    
    if symbol not in get_available_pairs():
        update.message.reply_text("❌ Instrumento no disponible. Escribe /analiza de nuevo.")
        return ConversationHandler.END
    
    update.message.reply_text(f"🔄 Analizando {symbol}... Por favor espera unos segundos.")
    
    res = analyze_symbol(symbol)
    
    if res["warnings"]:
        advertencia = "\n".join(res["warnings"])
        update.message.reply_text(f"⚠️ *ADVERTENCIAS:*\n{advertencia}", parse_mode="Markdown")
    
    msg = f"""
🤖 *QUOTEX M10 ULTIMATE AI*

📊 *PAR:* {res['symbol']}
🕐 *HORA DE ANÁLISIS:* {res['analysis_time']}
⏰ *ENTRADA SUGERIDA:* {res['entry_time']}
⏳ *CADUCIDAD:* {res['close_time']}
📈 *TEMPORALIDAD:* M10

🎯 *DIRECCIÓN:* {res['direction']}
📊 *CONFIANZA:* {res['confidence']}%
🌐 *RÉGIMEN:* {res['regime']}

✅ *CONFIRMACIONES:*
"""
    if res["confirmations"]:
        msg += "\n".join(res["confirmations"])
    else:
        msg += "• Ninguna confluencia clara"
    
    msg += "\n\n⚠️ *Nota:* Esta señal es educativa. Confirma en Quotex antes de operar."
    
    update.message.reply_text(msg, parse_mode="Markdown", reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END

def cancelar(update: Update, context: CallbackContext):
    update.message.reply_text("❌ Análisis cancelado.", reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END

def error_handler(update: Update, context: CallbackContext):
    print(f"Error: {context.error}")

def main():
    updater = Updater(TELEGRAM_TOKEN, use_context=True)
    dp = updater.dispatcher
    
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("ayuda", ayuda))
    dp.add_handler(CommandHandler("pares", pares))
    dp.add_handler(CommandHandler("estado", estado))
    
    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("analiza", analiza)],
        states={
            SELECT_PAIR: [MessageHandler(Filters.text & ~Filters.command, select_pair)]
        },
        fallbacks=[CommandHandler("cancelar", cancelar)]
    )
    dp.add_handler(conv_handler)
    dp.add_handler(CommandHandler("cancelar", cancelar))
    dp.add_error_handler(error_handler)
    
    updater.start_polling()
    print("✅ BOT INICIADO — Escuchando comandos de Telegram")
    updater.idle()

if __name__ == "__main__":
    main()
