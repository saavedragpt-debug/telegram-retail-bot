#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bot de Telegram para Web Scraping de Retail Chileno
Autor: Bot Expert
Fecha: Agosto 2025

Este bot permite monitorear precios, promociones y stock de productos
en las principales tiendas de retail de Chile.
"""

import requests
import time
import schedule
import json
import logging
from bs4 import BeautifulSoup
from datetime import datetime
from urllib.parse import urljoin
import telebot
from telebot import types
import sqlite3
import threading
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# Configuración del logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ============================================================================
# CONFIGURACIÓN DEL BOT
# ============================================================================

# Configuración del bot de Telegram
BOT_TOKEN = "TU_TOKEN_AQUI"  # Reemplazar con tu token de BotFather
bot = telebot.TeleBot(BOT_TOKEN)

# ============================================================================
# CONFIGURACIÓN DE BASE DE DATOS
# ============================================================================

def init_database():
    """Inicializar la base de datos SQLite"""
    conn = sqlite3.connect('bot_database.db', check_same_thread=False)
    cursor = conn.cursor()
    
    # Tabla de usuarios
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            chat_id INTEGER UNIQUE,
            username TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Tabla de productos monitoreados
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS monitored_products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            chat_id INTEGER,
            product_url TEXT,
            product_name TEXT,
            store TEXT,
            last_price REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (chat_id) REFERENCES users (chat_id)
        )
    ''')
    
    conn.commit()
    conn.close()

# ============================================================================
# CLASE PRINCIPAL DE WEB SCRAPING
# ============================================================================

class RetailScraper:
    """Clase principal para realizar web scraping en tiendas de retail chileno"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Configuración de las principales tiendas de retail chileno
        self.stores = {
            'falabella': {
                'base_url': 'https://www.falabella.com',
                'search_url': 'https://www.falabella.com/falabella-cl/search?Ntt={}',
                'price_selector': '.price-1',
                'name_selector': '.product-name',
                'stock_selector': '.stock-info'
            },
            'ripley': {
                'base_url': 'https://www.ripley.cl',
                'search_url': 'https://www.ripley.cl/search/{}',
                'price_selector': '.price',
                'name_selector': '.product-title',
                'stock_selector': '.availability'
            },
            'lider': {
                'base_url': 'https://www.lider.cl',
                'search_url': 'https://www.lider.cl/search?keyword={}',
                'price_selector': '.price-sell',
                'name_selector': '.product-name',
                'stock_selector': '.stock-label'
            },
            'paris': {
                'base_url': 'https://www.paris.cl',
                'search_url': 'https://www.paris.cl/search/?q={}',
                'price_selector': '.price-normal',
                'name_selector': '.product-item-name',
                'stock_selector': '.stock-status'
            },
            'sodimac': {
                'base_url': 'https://www.sodimac.cl',
                'search_url': 'https://www.sodimac.cl/search/{}',
                'price_selector': '.price-current',
                'name_selector': '.product-title',
                'stock_selector': '.stock-message'
            }
        }
    
    def setup_driver(self):
        """Configurar Selenium WebDriver para sitios que requieren JavaScript"""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
        driver = webdriver.Chrome(options=chrome_options)
        driver.set_page_load_timeout(30)
        return driver
    
    def scrape_product_info(self, url, store=None):
        """Extraer información de un producto específico"""
        try:
            if store and store in self.stores:
                return self._scrape_with_selenium(url, store)
            else:
                return self._scrape_with_requests(url)
        except Exception as e:
            logger.error(f"Error scraping {url}: {str(e)}")
            return None
    
    def _scrape_with_requests(self, url):
        """Scraping básico con requests y BeautifulSoup"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Intentar extraer información básica
            product_info = {
                'url': url,
                'name': self._extract_text(soup, ['h1', '.product-title', '.product-name']),
                'price': self._extract_price(soup),
                'stock': self._extract_stock(soup),
                'timestamp': datetime.now().isoformat()
            }
            
            return product_info
            
        except requests.RequestException as e:
            logger.error(f"Request error for {url}: {str(e)}")
            return None
    
    def _scrape_with_selenium(self, url, store):
        """Scraping avanzado con Selenium para sitios JavaScript"""
        driver = None
        try:
            driver = self.setup_driver()
            driver.get(url)
            
            # Esperar a que cargue el contenido
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            store_config = self.stores[store]
            
            product_info = {
                'url': url,
                'name': self._extract_text(soup, [store_config['name_selector']]),
                'price': self._extract_price(soup, [store_config['price_selector']]),
                'stock': self._extract_text(soup, [store_config['stock_selector']]),
                'store': store,
                'timestamp': datetime.now().isoformat()
            }
            
            return product_info
            
        except Exception as e:
            logger.error(f"Selenium error for {url}: {str(e)}")
            return None
        finally:
            if driver:
                driver.quit()
    
    def _extract_text(self, soup, selectors):
        """Extraer texto usando múltiples selectores"""
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                return element.get_text(strip=True)
        return "No disponible"
    
    def _extract_price(self, soup, selectors=None):
        """Extraer precio del producto"""
        if not selectors:
            selectors = ['.price', '.price-sell', '.price-normal', '.price-1', '[data-price]', '.price-current']
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                price_text = element.get_text(strip=True)
                # Limpiar y extraer número del precio
                import re
                price_match = re.search(r'[\$]?([0-9.,]+)', price_text.replace('.', '').replace(',', '.'))
                if price_match:
                    try:
                        return float(price_match.group(1))
                    except ValueError:
                        pass
        return 0.0
    
    def _extract_stock(self, soup, selectors=None):
        """Extraer información de stock"""
        if not selectors:
            selectors = ['.stock', '.availability', '.stock-info', '.stock-status', '.stock-message']
        
        for selector in selectors:
            element = soup.select_one(selector)
            if element:
                stock_text = element.get_text(strip=True).lower()
                if any(word in stock_text for word in ['disponible', 'stock', 'en stock']):
                    return "Disponible"
                elif any(word in stock_text for word in ['agotado', 'sin stock', 'no disponible']):
                    return "Agotado"
        return "Información no disponible"

# Instanciar el scraper
scraper = RetailScraper()

# ============================================================================
# FUNCIONES DE BASE DE DATOS
# ============================================================================

def add_user(chat_id, username=None):
    """Agregar usuario a la base de datos"""
    try:
        conn = sqlite3.connect('bot_database.db')
        cursor = conn.cursor()
        cursor.execute('INSERT OR IGNORE INTO users (chat_id, username) VALUES (?, ?)', 
                      (chat_id, username))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"Error adding user: {str(e)}")
        return False

def add_monitored_product(chat_id, url, name, store):
    """Agregar producto a monitorear"""
    try:
        conn = sqlite3.connect('bot_database.db')
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO monitored_products (chat_id, product_url, product_name, store, last_price)
            VALUES (?, ?, ?, ?, ?)
        ''', (chat_id, url, name, store, 0.0))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"Error adding monitored product: {str(e)}")
        return False

def get_user_products(chat_id):
    """Obtener productos monitoreados por un usuario"""
    try:
        conn = sqlite3.connect('bot_database.db')
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM monitored_products WHERE chat_id = ?', (chat_id,))
        products = cursor.fetchall()
        conn.close()
        return products
    except Exception as e:
        logger.error(f"Error getting user products: {str(e)}")
        return []

def update_product_price(product_id, new_price):
    """Actualizar precio de un producto"""
    try:
        conn = sqlite3.connect('bot_database.db')
        cursor = conn.cursor()
        cursor.execute('UPDATE monitored_products SET last_price = ? WHERE id = ?', 
                      (new_price, product_id))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        logger.error(f"Error updating product price: {str(e)}")
        return False

def get_all_monitored_products():
    """Obtener todos los productos monitoreados"""
    try:
        conn = sqlite3.connect('bot_database.db')
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM monitored_products')
        products = cursor.fetchall()
        conn.close()
        return products
    except Exception as e:
        logger.error(f"Error getting all monitored products: {str(e)}")
        return []

# ============================================================================
# HANDLERS DEL BOT DE TELEGRAM
# ============================================================================

@bot.message_handler(commands=['start'])
def start_command(message):
    """Comando /start"""
    chat_id = message.chat.id
    username = message.from_user.username
    
    add_user(chat_id, username)
    
    welcome_text = """
🛒 ¡Bienvenido al Bot de Monitoreo de Retail Chileno! 

Este bot te permite monitorear precios, promociones y stock de productos en las principales tiendas de retail de Chile.

*Comandos disponibles:*
/start - Iniciar el bot
/ayuda - Ver ayuda completa
/agregar - Agregar producto para monitorear
/mis_productos - Ver tus productos monitoreados
/buscar - Buscar productos en tiempo real
/tiendas - Ver tiendas disponibles

*Tiendas soportadas:*
• 🛍️ Falabella
• 🏬 Ripley  
• 🛒 Líder
• 👗 Paris
• 🔨 Sodimac

¡Empezemos! Usa /ayuda para más información.
    """
    
    bot.reply_to(message, welcome_text, parse_mode='Markdown')

@bot.message_handler(commands=['ayuda'])
def help_command(message):
    """Comando /ayuda"""
    help_text = """
📋 *GUÍA DE USO DEL BOT*

*🔍 BUSCAR PRODUCTOS:*
/buscar [nombre del producto] - Buscar en todas las tiendas
Ejemplo: /buscar iPhone 15

*➕ AGREGAR PRODUCTO:*
/agregar [URL del producto] - Monitorear un producto específico
Ejemplo: /agregar https://www.falabella.com/producto123

*📦 MIS PRODUCTOS:*
/mis_productos - Ver todos los productos que monitoreas

*🏪 TIENDAS:*
/tiendas - Ver todas las tiendas disponibles

*⚙️ CONFIGURACIÓN:*
El bot revisa automáticamente los precios cada 30 minutos y te notifica cuando:
• El precio baja más del 10%
• El producto vuelve a tener stock
• Hay promociones especiales

*🔔 NOTIFICACIONES:*
Recibirás alertas automáticas cuando detectemos cambios importantes en tus productos monitoreados.

¿Necesitas ayuda? Escríbeme directamente el nombre de un producto o pega la URL.
    """
    
    bot.reply_to(message, help_text, parse_mode='Markdown')

@bot.message_handler(commands=['tiendas'])
def stores_command(message):
    """Comando /tiendas"""
    stores_text = """
🏪 *TIENDAS DISPONIBLES*

*Principales Retail:*
• 🛍️ **Falabella** - falabella.com
• 🏬 **Ripley** - ripley.cl  
• 🛒 **Líder** - lider.cl
• 👗 **Paris** - paris.cl
• 🔨 **Sodimac** - sodimac.cl

*Cómo usar:*
1. Busca el producto en la tienda
2. Copia la URL del producto
3. Envíame /agregar seguido de la URL
4. ¡Listo! Te notificaré de cambios

*Ejemplo:*
/agregar https://www.falabella.com/falabella-cl/product/123456
    """
    
    bot.reply_to(message, stores_text, parse_mode='Markdown')

@bot.message_handler(commands=['buscar'])
def search_command(message):
    """Comando /buscar"""
    try:
        text = message.text.split('/buscar', 1)
        if len(text) < 2 or not text[1].strip():
            bot.reply_to(message, "❌ Debes especificar qué producto buscar.\n\nEjemplo: /buscar iPhone 15")
            return
        
        search_term = text[1].strip()
        bot.reply_to(message, f"🔍 Buscando '{search_term}' en todas las tiendas...\n\n⏳ Esto puede tomar unos segundos.")
        
        # Simular búsqueda (implementar búsqueda real según necesidades)
        results = search_products(search_term)
        
        if results:
            response = f"🛍️ **Resultados para '{search_term}':**\n\n"
            for i, product in enumerate(results[:5], 1):  # Limitar a 5 resultados
                response += f"{i}. **{product['name']}**\n"
                response += f"   💰 Precio: ${product['price']:,.0f}\n"
                response += f"   🏪 Tienda: {product['store']}\n"
                response += f"   📦 Stock: {product['stock']}\n\n"
            
            response += "Para monitorear algún producto, usa /agregar con la URL completa."
        else:
            response = f"❌ No se encontraron productos para '{search_term}'.\n\n💡 Intenta con otros términos de búsqueda."
        
        bot.reply_to(message, response, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error in search command: {str(e)}")
        bot.reply_to(message, "❌ Error al buscar productos. Intenta nuevamente.")

@bot.message_handler(commands=['agregar'])
def add_product_command(message):
    """Comando /agregar"""
    try:
        text = message.text.split('/agregar', 1)
        if len(text) < 2 or not text[1].strip():
            bot.reply_to(message, "❌ Debes proporcionar la URL del producto.\n\nEjemplo: /agregar https://www.falabella.com/producto123")
            return
        
        url = text[1].strip()
        chat_id = message.chat.id
        
        # Validar URL
        if not url.startswith('http'):
            bot.reply_to(message, "❌ La URL debe comenzar con http:// o https://")
            return
        
        bot.reply_to(message, "⏳ Analizando producto...\n\nEsto puede tomar unos segundos.")
        
        # Determinar la tienda basándose en la URL
        store = detect_store_from_url(url)
        
        # Hacer scraping del producto
        product_info = scraper.scrape_product_info(url, store)
        
        if product_info and product_info['name'] != "No disponible":
            # Agregar a la base de datos
            if add_monitored_product(chat_id, url, product_info['name'], store or 'desconocida'):
                success_text = f"""
✅ **Producto agregado exitosamente**

📦 **Producto:** {product_info['name']}
💰 **Precio actual:** ${product_info['price']:,.0f}
📦 **Stock:** {product_info['stock']}
🏪 **Tienda:** {store or 'Desconocida'}

🔔 Te notificaré cuando:
• El precio baje más del 10%
• Vuelva a tener stock
• Haya promociones especiales

Usa /mis_productos para ver todos tus productos monitoreados.
                """
                bot.reply_to(message, success_text, parse_mode='Markdown')
            else:
                bot.reply_to(message, "❌ Error al agregar el producto a la base de datos.")
        else:
            bot.reply_to(message, "❌ No se pudo obtener información del producto.\n\n💡 Verifica que la URL sea correcta y accesible.")
            
    except Exception as e:
        logger.error(f"Error in add product command: {str(e)}")
        bot.reply_to(message, "❌ Error al agregar el producto. Intenta nuevamente.")

@bot.message_handler(commands=['mis_productos'])
def my_products_command(message):
    """Comando /mis_productos"""
    try:
        chat_id = message.chat.id
        products = get_user_products(chat_id)
        
        if not products:
            response = """
📦 **No tienes productos monitoreados**

Para agregar productos:
• Usa /agregar [URL del producto]
• O busca con /buscar [nombre del producto]

¡Empieza a monitorear tus productos favoritos!
            """
        else:
            response = "📦 **Tus productos monitoreados:**\n\n"
            for i, product in enumerate(products, 1):
                response += f"{i}. **{product[3]}**\n"  # product_name
                response += f"   💰 Último precio: ${product[5]:,.0f}\n"  # last_price
                response += f"   🏪 Tienda: {product[4]}\n"  # store
                response += f"   📅 Agregado: {product[6][:10]}\n\n"  # created_at
            
            response += f"Total: {len(products)} productos monitoreados"
        
        bot.reply_to(message, response, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error in my products command: {str(e)}")
        bot.reply_to(message, "❌ Error al obtener tus productos.")

# ============================================================================
# FUNCIONES AUXILIARES
# ============================================================================

def detect_store_from_url(url):
    """Detectar la tienda basándose en la URL"""
    url_lower = url.lower()
    
    if 'falabella.com' in url_lower:
        return 'falabella'
    elif 'ripley.cl' in url_lower:
        return 'ripley'
    elif 'lider.cl' in url_lower:
        return 'lider'
    elif 'paris.cl' in url_lower:
        return 'paris'
    elif 'sodimac.cl' in url_lower:
        return 'sodimac'
    elif 'jumbo.cl' in url_lower:
        return 'jumbo'
    else:
        return None

def search_products(search_term):
    """Función simulada de búsqueda"""
    # Esta es una función de ejemplo que devuelve resultados simulados
    # En una implementación real, harías scraping de las páginas de búsqueda
    sample_results = [
        {
            'name': f'{search_term} - Producto 1',
            'price': 159990,
            'store': 'Falabella',
            'stock': 'Disponible',
            'url': 'https://ejemplo.com/1'
        },
        {
            'name': f'{search_term} - Producto 2',
            'price': 145990,
            'store': 'Ripley',
            'stock': 'Últimas unidades',
            'url': 'https://ejemplo.com/2'
        }
    ]
    return sample_results

# ============================================================================
# SISTEMA DE MONITOREO AUTOMÁTICO
# ============================================================================

def check_products_prices():
    """Revisar precios de todos los productos monitoreados"""
    try:
        products = get_all_monitored_products()
        
        for product in products:
            product_id, chat_id, url, name, store, last_price, created_at = product
            
            # Hacer scraping del producto actual
            current_info = scraper.scrape_product_info(url, store)
            
            if current_info and current_info['price'] > 0:
                current_price = current_info['price']
                
                # Verificar cambios significativos
                if last_price > 0:
                    price_change_percent = ((current_price - last_price) / last_price) * 100
                    
                    if price_change_percent <= -10:  # Bajó más del 10%
                        send_price_alert(chat_id, name, last_price, current_price, "📉 ¡PRECIO BAJO!")
                    elif current_info['stock'] == "Disponible" and "agotado" in name.lower():
                        send_stock_alert(chat_id, name, "✅ ¡VOLVIÓ EL STOCK!")
                
                # Actualizar precio en la base de datos
                update_product_price(product_id, current_price)
            
            # Pausa entre productos para no sobrecargar los servidores
            time.sleep(2)
            
    except Exception as e:
        logger.error(f"Error checking product prices: {str(e)}")

def send_price_alert(chat_id, product_name, old_price, new_price, alert_type):
    """Enviar alerta de cambio de precio"""
    try:
        savings = old_price - new_price
        savings_percent = ((savings / old_price) * 100)
        
        message = f"""
{alert_type}

📦 **{product_name}**

💰 **Precio anterior:** ${old_price:,.0f}
💸 **Precio actual:** ${new_price:,.0f}
💵 **Ahorro:** ${savings:,.0f} ({savings_percent:.1f}%)

¡Es un buen momento para comprar!
        """
        
        bot.send_message(chat_id, message, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error sending price alert: {str(e)}")

def send_stock_alert(chat_id, product_name, alert_type):
    """Enviar alerta de stock disponible"""
    try:
        message = f"""
{alert_type}

📦 **{product_name}**

El producto ya está disponible nuevamente.
¡No pierdas la oportunidad!
        """
        
        bot.send_message(chat_id, message, parse_mode='Markdown')
        
    except Exception as e:
        logger.error(f"Error sending stock alert: {str(e)}")

# Programar revisión automática de precios
schedule.every(30).minutes.do(check_products_prices)

def run_scheduler():
    """Ejecutar el programador de tareas en un hilo separado"""
    while True:
        schedule.run_pending()
        time.sleep(1)

# ============================================================================
# HANDLER PARA MENSAJES DE TEXTO
# ============================================================================

@bot.message_handler(content_types=['text'])
def handle_text_message(message):
    """Manejar mensajes de texto generales"""
    text = message.text.strip()
    
    if text.startswith('http'):
        # Es una URL, tratarla como agregar producto
        message.text = f"/agregar {text}"
        add_product_command(message)
    else:
        # Es una búsqueda
        message.text = f"/buscar {text}"
        search_command(message)

# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def main():
    """Función principal del bot"""
    try:
        # Inicializar base de datos
        init_database()
        
        # Iniciar el programador de tareas en un hilo separado
        scheduler_thread = threading.Thread(target=run_scheduler, daemon=True)
        scheduler_thread.start()
        
        logger.info("Bot iniciado correctamente")
        print("🤖 Bot de Retail Chileno iniciado...")
        print("📊 Monitoreando productos cada 30 minutos...")
        
        # Iniciar el bot
        bot.polling(none_stop=True, interval=0)
        
    except Exception as e:
        logger.error(f"Error starting bot: {str(e)}")
        print(f"❌ Error iniciando el bot: {str(e)}")

if __name__ == "__main__":
    main()