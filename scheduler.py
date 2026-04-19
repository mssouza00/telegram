import asyncio
import datetime
from db import get_all_users, get_user_products
from scrapers import get_best_price

async def check_prices(bot):
    print(f"[{datetime.datetime.now()}] Iniciando verificação de preços...")
    users = get_all_users()
    
    for chat_id, interval in users:
        products = get_user_products(chat_id)
        for name, target_price in products:
            result = get_best_price(name)
            if result and result['price'] <= target_price:
                message = (
                    f"🚨 *ALERTA DE PREÇO!*\n\n"
                    f"Produto: {name}\n"
                    f"Preço Alvo: R$ {target_price:.2f}\n"
                    f"Preço Encontrado: *R$ {result['price']:.2f}*\n"
                    f"Loja: {result['source']}\n\n"
                    f"[Ver Produto]({result['link']})"
                )
                try:
                    await bot.send_message(chat_id=chat_id, text=message, parse_mode='Markdown')
                except Exception as e:
                    print(f"Erro ao enviar mensagem para {chat_id}: {e}")
            
            # Pequeno delay para evitar rate limit nos sites
            await asyncio.sleep(2)

async def scheduler_loop(bot):
    while True:
        # Executa a verificação
        await check_prices(bot)
        
        # O intervalo padrão é 2h, mas o usuário pode mudar. 
        # Para simplificar, o loop roda a cada 2h.
        await asyncio.sleep(7200) 
