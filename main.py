import os
import asyncio
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from dotenv import load_dotenv

import db
import scrapers
import scheduler

# Carrega variáveis de ambiente
load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN", "7790544599:AAEL3Nrat44v63Vcj-TWPevH7RPoFosFZys")

# Configuração de logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    db.add_user(chat_id)
    await update.message.reply_text(
        "👋 Olá! Eu sou o seu Bot de Monitoramento de Preços.\n\n"
        "Comandos disponíveis:\n"
        "/adicionar <nome> <valor> - Monitorar um produto\n"
        "/listar - Ver seus produtos\n"
        "/remover <id> - Parar de monitorar\n"
        "/verificar - Checar preços agora\n"
        "/intervalo <horas> - Mudar frequência\n"
        "/ajuda - Ver esta mensagem"
    )

async def ajuda(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await start(update, context)

async def adicionar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if len(context.args) < 2:
            await update.message.reply_text("Uso correto: /adicionar <nome do produto> <valor alvo>\nEx: /adicionar Nescau 30")
            return
        
        price = float(context.args[-1].replace(',', '.'))
        name = " ".join(context.args[:-1])
        chat_id = update.effective_chat.id
        
        db.add_product(chat_id, name, price)
        await update.message.reply_text(f"✅ Produto '{name}' adicionado! Vou te avisar quando o preço for menor ou igual a R$ {price:.2f}.")
    except ValueError:
        await update.message.reply_text("❌ Erro: O valor deve ser um número. Ex: 30 ou 29.90")

async def listar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id
    products = db.list_products(chat_id)
    
    if not products:
        await update.message.reply_text("Você ainda não tem produtos cadastrados.")
        return
    
    msg = "📋 *Seus Produtos Monitorados:*\n\n"
    for p_id, name, price in products:
        msg += f"ID: {p_id} | {name} - Alvo: R$ {price:.2f}\n"
    
    await update.message.reply_text(msg, parse_mode='Markdown')

async def remover(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text("Uso correto: /remover <id>\nUse /listar para ver os IDs.")
        return
    
    try:
        p_id = int(context.args[0])
        chat_id = update.effective_chat.id
        if db.remove_product(chat_id, p_id):
            await update.message.reply_text(f"🗑️ Produto ID {p_id} removido.")
        else:
            await update.message.reply_text("❌ Produto não encontrado ou não pertence a você.")
    except ValueError:
        await update.message.reply_text("❌ O ID deve ser um número.")

async def verificar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🔍 Verificando preços agora... Isso pode levar alguns segundos.")
    await scheduler.check_prices(context.bot)
    await update.message.reply_text("✅ Verificação concluída!")

async def intervalo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        chat_id = update.effective_chat.id
        current = db.get_user_interval(chat_id)
        await update.message.reply_text(f"O intervalo atual é de {current} horas. Use /intervalo <horas> para mudar.")
        return
    
    try:
        hours = int(context.args[0])
        if hours < 1:
            await update.message.reply_text("O intervalo mínimo é de 1 hora.")
            return
        
        chat_id = update.effective_chat.id
        db.update_interval(chat_id, hours)
        await update.message.reply_text(f"✅ Intervalo atualizado para {hours} horas.")
    except ValueError:
        await update.message.reply_text("❌ O valor deve ser um número inteiro.")

async def main():
    db.init_db()
    app = ApplicationBuilder().token(TOKEN).build()
    
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("ajuda", ajuda))
    app.add_handler(CommandHandler("adicionar", adicionar))
    app.add_handler(CommandHandler("listar", listar))
    app.add_handler(CommandHandler("remover", remover))
    app.add_handler(CommandHandler("verificar", verificar))
    app.add_handler(CommandHandler("intervalo", intervalo))
    
    # Inicia o agendador em background
    asyncio.create_task(scheduler.scheduler_loop(app.bot))
    
    print("Bot iniciado...")
    await app.run_polling()

if __name__ == '__main__':
    try:
        # Usar loop existente se houver, senão criar um novo
        loop = asyncio.get_event_loop()
        if loop.is_running():
            loop.create_task(main())
        else:
            asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
