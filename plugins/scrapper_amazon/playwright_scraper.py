import os
import csv
import json
import time
from datetime import datetime
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

def scrape_amazon(headless=False):
    # Definir caminhos baseados na localização atual do script para garantir que rodem da raiz
    root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    csv_file = os.path.join(root_dir, "products_to_monitor.csv")
    output_json = os.path.join(root_dir, "amazon_scraped_data.json")
    
    if not os.path.exists(csv_file):
        print(f"Arquivo {csv_file} não encontrado na raiz do projeto.")
        return

    # Lendo os produtos a monitorar
    products = []
    with open(csv_file, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            products.append(row)

    results = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=headless)
        context = browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36",
            viewport={'width': 1280, 'height': 720}
        )
        page = context.new_page()
        
        for item in products:
            search_term = item['search_term']
            id_hash = item['id_hash']
            print(f"Buscando por: {search_term}")
            
            # Navegar para Amazon BR
            try:
                page.goto("https://www.amazon.com.br/", wait_until="domcontentloaded", timeout=30000)
                
                # Preencher a busca
                page.fill("input#twotabsearchtextbox", search_term)
                page.click("input#nav-search-submit-button")
                
                # Esperar os resultados
                page.wait_for_selector("div[data-component-type='s-search-result']", timeout=15000)
            except PlaywrightTimeoutError:
                print(f" -> Timeout ao buscar {search_term} (Captcha ou conexão lenta).")
                continue
            except Exception as e:
                print(f" -> Erro inesperado ao buscar {search_term}: {e}")
                continue
                
            # Extrair resultados
            results_elements = page.query_selector_all("div[data-component-type='s-search-result']")
            
            lowest_price = float('inf')
            best_product = None
            
            # Checagem básica de relevância
            search_words = set(search_term.lower().split())
            
            # Vamos olhar os top 5 resultados para encontrar o de menor preço que bata com a intenção
            for el in results_elements[:5]:
                try:
                    title_el = el.query_selector("h2 a span")
                    price_whole_el = el.query_selector("span.a-price-whole")
                    price_fraction_el = el.query_selector("span.a-price-fraction")
                    link_el = el.query_selector("h2 a")
                    img_el = el.query_selector("img.s-image")
                    
                    if title_el and price_whole_el and link_el and img_el:
                        title = title_el.inner_text()
                        
                        # Limpar preço (ex: "459," para "459.00")
                        whole = price_whole_el.inner_text().replace('.', '').replace(',', '')
                        fraction = price_fraction_el.inner_text() if price_fraction_el else '00'
                        price = float(f"{whole}.{fraction}")
                        
                        url = "https://www.amazon.com.br" + link_el.get_attribute("href")
                        image_url = img_el.get_attribute("src")
                        
                        # Checar relevância (quantas palavras da busca estão no título do anúncio)
                        title_words = set(title.lower().split())
                        intersection = search_words.intersection(title_words)
                        
                        print(f"   [Debug] Título na Amazon: {title[:80]}... | Preço: {price}")
                        print(f"   [Debug] Interseção de palavras: {len(intersection)} de {len(search_words)}")
                        
                        # Se tiver uma boa sobreposição de palavras (ou se contiver o nome chave, evitamos capas e cabos)
                        if len(intersection) >= len(search_words) * 0.2: # relaxado para 20%
                            if price < lowest_price:
                                lowest_price = price
                                best_product = {
                                    "id_hash": id_hash,
                                    "search_term": search_term,
                                    "category": item['category'],
                                    "title": title,
                                    "lowest_price": price,
                                    "url": url,
                                    "image_url": image_url,
                                    "timestamp": datetime.now().isoformat()
                                }
                except Exception as e:
                    # Ignorar erros pontuais de parsing num elemento
                    continue
            
            if best_product:
                print(f" -> Encontrado: {best_product['title'][:50]}... por R$ {best_product['lowest_price']:.2f}")
                results.append(best_product)
            else:
                print(" -> Nenhum produto relevante com preço encontrado nesta busca.")
                
            time.sleep(2) # Pausa amigável entre requisições
            
        browser.close()
        
    # Salvar resultados consolidados
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(results, f, ensure_ascii=False, indent=4)
        
    print(f"\nBusca finalizada! Resultados salvos em {output_json}")

if __name__ == "__main__":
    # Rodando em modo NÃO headless para vermos funcionando ou lidarmos com captchas se necessário
    scrape_amazon(headless=False)
