import requests
from bs4 import BeautifulSoup
import re

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
    "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7"
}

def clean_price(price_str):
    if not price_str:
        return None
    # Remove tudo que não é número, vírgula ou ponto
    cleaned = re.sub(r'[^\d,.]', '', price_str)
    # Converte formato brasileiro (1.234,56) para float (1234.56)
    if ',' in cleaned:
        cleaned = cleaned.replace('.', '').replace(',', '.')
    try:
        return float(cleaned)
    except ValueError:
        return None

def search_amazon(product_name):
    url = f"https://www.amazon.com.br/s?k={product_name.replace(' ', '+')}"
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        if response.status_code != 200:
            return None
        
        soup = BeautifulSoup(response.text, 'html.parser')
        # Busca o primeiro item de resultado que tenha preço
        results = soup.select('div[data-component-type="s-search-result"]')
        
        for result in results:
            price_whole = result.select_one('.a-price-whole')
            price_fraction = result.select_one('.a-price-fraction')
            link_tag = result.select_one('h2 a')
            
            if price_whole and link_tag:
                price_str = price_whole.text + (price_fraction.text if price_fraction else "00")
                price = clean_price(price_str)
                link = "https://www.amazon.com.br" + link_tag['href']
                return {"price": price, "link": link, "source": "Amazon"}
        
        return None
    except Exception as e:
        print(f"Erro Amazon: {e}")
        return None

def search_mercadolivre(product_name):
    url = f"https://lista.mercadolivre.com.br/{product_name.replace(' ', '-')}"
    try:
        response = requests.get(url, headers=HEADERS, timeout=10)
        if response.status_code != 200:
            return None
        
        soup = BeautifulSoup(response.text, 'html.parser')
        # Busca itens de resultado
        results = soup.select('.ui-search-result__wrapper')
        
        for result in results:
            price_tag = result.select_one('.poly-price__current .andes-money-amount__fraction')
            link_tag = result.select_one('.poly-component__title a')
            
            if price_tag and link_tag:
                price = clean_price(price_tag.text)
                link = link_tag['href']
                return {"price": price, "link": link, "source": "Mercado Livre"}
        
        return None
    except Exception as e:
        print(f"Erro Mercado Livre: {e}")
        return None

def get_best_price(product_name):
    results = []
    
    amazon = search_amazon(product_name)
    if amazon:
        results.append(amazon)
        
    ml = search_mercadolivre(product_name)
    if ml:
        results.append(ml)
    
    if not results:
        return None
    
    # Retorna o menor preço encontrado entre as fontes
    return min(results, key=lambda x: x['price'])
