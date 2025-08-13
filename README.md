# Bot de Telegram para Web Scraping de Retail Chileno

## Descripción
Bot de Telegram especializado en el monitoreo de precios, promociones y stock de productos en las principales tiendas de retail de Chile. Permite a los usuarios recibir notificaciones automáticas en tiempo real sobre cambios en los precios y disponibilidad de productos.

## Características Principales

### 🛍️ Tiendas Soportadas
- **Falabella** (falabella.com)
- **Ripley** (ripley.cl) 
- **Líder** (lider.cl)
- **Paris** (paris.cl)
- **Sodimac** (sodimac.cl)

### 🚀 Funcionalidades
- ✅ Monitoreo automático de precios cada 30 minutos
- ✅ Notificaciones de cambios de precio (>10% de descuento)
- ✅ Alertas de disponibilidad de stock
- ✅ Búsqueda de productos en tiempo real
- ✅ Base de datos SQLite para persistencia
- ✅ Interfaz amigable con comandos intuitivos
- ✅ Scraping inteligente con requests y Selenium

## Instalación

### 1. Requisitos del Sistema
```bash
# Python 3.8 o superior
python --version

# Instalar Chrome/Chromium para Selenium
# Ubuntu/Debian:
sudo apt-get install chromium-browser

# macOS:
brew install --cask google-chrome

# Windows: Descargar desde google.com/chrome
```

### 2. Instalar Dependencias
```bash
# Clonar o descargar el proyecto
mkdir telegram-retail-bot
cd telegram-retail-bot

# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
# Linux/macOS:
source venv/bin/activate
# Windows:
venv\Scripts\activate

# Instalar dependencias
pip install -r requirements.txt
```

### 3. Archivo requirements.txt
```txt
pyTelegramBotAPI==4.14.0
requests==2.31.0
beautifulsoup4==4.12.2
selenium==4.15.0
schedule==1.2.0
lxml==4.9.3
```

### 4. Configurar ChromeDriver
```bash
# Instalar ChromeDriver automáticamente
pip install webdriver-manager

# O descargar manualmente desde:
# https://chromedriver.chromium.org/
```

## Configuración

### 1. Crear Bot de Telegram
1. Buscar **@BotFather** en Telegram
2. Enviar `/newbot`
3. Seguir las instrucciones para crear el bot
4. Copiar el **TOKEN** proporcionado

### 2. Configurar el Bot
```python
# En telegram-retail-bot.py, línea 38:
BOT_TOKEN = "TU_TOKEN_AQUI"  # Reemplazar con tu token
```

### 3. Configuración Avanzada (Opcional)
```python
# Configurar intervalo de monitoreo (línea 520)
schedule.every(30).minutes.do(check_products_prices)  # Cada 30 minutos

# Configurar umbral de notificación de precio (línea 470)
if price_change_percent <= -10:  # Más del 10% de descuento
```

## Uso del Bot

### Comandos Principales

#### `/start`
Inicializa el bot y registra al usuario
```
🛒 ¡Bienvenido al Bot de Monitoreo de Retail Chileno!
```

#### `/ayuda`
Muestra la guía completa de uso
```
📋 GUÍA DE USO DEL BOT
🔍 BUSCAR PRODUCTOS
➕ AGREGAR PRODUCTO
📦 MIS PRODUCTOS
```

#### `/agregar [URL]`
Agrega un producto para monitorear
```
Ejemplo:
/agregar https://www.falabella.com/falabella-cl/product/123456

✅ Producto agregado exitosamente
📦 Producto: iPhone 15 Pro
💰 Precio actual: $1.299.990
```

#### `/buscar [término]`
Busca productos en todas las tiendas
```
Ejemplo:
/buscar iPhone 15

🛍️ Resultados para 'iPhone 15':
1. iPhone 15 Pro - $1.299.990 (Falabella)
2. iPhone 15 - $999.990 (Ripley)
```

#### `/mis_productos`
Muestra todos los productos monitoreados
```
📦 Tus productos monitoreados:
1. iPhone 15 Pro
   💰 Último precio: $1.299.990
   🏪 Tienda: Falabella
```

#### `/tiendas`
Lista todas las tiendas disponibles
```
🏪 TIENDAS DISPONIBLES
• 🛍️ Falabella - falabella.com
• 🏬 Ripley - ripley.cl
```

### Uso Directo
```
# Enviar URL directamente (sin comando)
https://www.ripley.cl/producto/123

# Buscar directamente (sin comando)
notebook gamer
```

## Estructura del Proyecto

```
telegram-retail-bot/
├── telegram-retail-bot.py     # Archivo principal del bot
├── requirements.txt           # Dependencias de Python
├── README.md                 # Este archivo
├── bot_database.db           # Base de datos SQLite (se crea automáticamente)
├── logs/                     # Archivos de log (opcional)
└── config/                   # Configuraciones adicionales (opcional)
    └── stores.json           # Configuración de tiendas (opcional)
```

## Características Técnicas

### Sistema de Web Scraping
```python
# Doble estrategia de scraping:
1. requests + BeautifulSoup (sitios simples)
2. Selenium + Chrome (sitios con JavaScript)

# Selectors inteligentes por tienda:
'falabella': {
    'price_selector': '.price-1',
    'name_selector': '.product-name',
    'stock_selector': '.stock-info'
}
```

### Base de Datos
```sql
-- Tabla de usuarios
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    chat_id INTEGER UNIQUE,
    username TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla de productos monitoreados
CREATE TABLE monitored_products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER,
    product_url TEXT,
    product_name TEXT,
    store TEXT,
    last_price REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Sistema de Notificaciones
```python
# Condiciones para notificar:
- Precio baja más del 10%
- Producto vuelve a tener stock
- Cambios en promociones

# Frecuencia de revisión:
- Cada 30 minutos automáticamente
- Threading para no bloquear el bot
```

## Ejecución

### Desarrollo
```bash
# Activar entorno virtual
source venv/bin/activate

# Ejecutar el bot
python telegram-retail-bot.py

# Salida esperada:
🤖 Bot de Retail Chileno iniciado...
📊 Monitoreando productos cada 30 minutos...
```

### Producción (con systemd en Linux)
```bash
# Crear archivo de servicio
sudo nano /etc/systemd/system/telegram-retail-bot.service

[Unit]
Description=Telegram Retail Bot
After=network.target

[Service]
Type=simple
User=tu_usuario
WorkingDirectory=/ruta/al/proyecto
Environment=PATH=/ruta/al/proyecto/venv/bin
ExecStart=/ruta/al/proyecto/venv/bin/python telegram-retail-bot.py
Restart=always

[Install]
WantedBy=multi-user.target

# Habilitar y iniciar servicio
sudo systemctl enable telegram-retail-bot.service
sudo systemctl start telegram-retail-bot.service
sudo systemctl status telegram-retail-bot.service
```

### Docker (Opcional)
```dockerfile
FROM python:3.9-slim

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    chromium \
    chromium-driver \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
CMD ["python", "telegram-retail-bot.py"]
```

## Personalización

### Agregar Nueva Tienda
```python
# En la clase RetailScraper, agregar en self.stores:
'nueva_tienda': {
    'base_url': 'https://www.nuevatienda.cl',
    'search_url': 'https://www.nuevatienda.cl/search?q={}',
    'price_selector': '.precio',
    'name_selector': '.nombre-producto',
    'stock_selector': '.stock'
}

# Actualizar detect_store_from_url():
elif 'nuevatienda.cl' in url_lower:
    return 'nueva_tienda'
```

### Modificar Frecuencia de Monitoreo
```python
# Cambiar línea 520:
schedule.every(15).minutes.do(check_products_prices)  # Cada 15 minutos
schedule.every(1).hours.do(check_products_prices)     # Cada hora
schedule.every().day.at("09:00").do(check_products_prices)  # Diario a las 9 AM
```

### Configurar Umbrales de Notificación
```python
# En check_products_prices(), línea 470:
if price_change_percent <= -5:   # Notificar con 5% de descuento
if price_change_percent <= -15:  # Notificar solo con 15% de descuento
```

## Monitoreo y Logs

### Logs del Sistema
```python
# Los logs se muestran en consola y se pueden redirigir:
python telegram-retail-bot.py > logs/bot.log 2>&1

# Configuración de logging más avanzada:
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/bot.log'),
        logging.StreamHandler()
    ]
)
```

### Métricas del Bot
```python
# Agregar estas funciones para estadísticas:
def get_user_count():
    """Obtener número total de usuarios"""
    
def get_monitored_products_count():
    """Obtener número total de productos monitoreados"""
    
def get_price_alerts_sent():
    """Obtener número de alertas enviadas"""
```

## Troubleshooting

### Problemas Comunes

#### Error: "This app can't open"
```bash
# Problema con ChromeDriver en macOS
xattr -d com.apple.quarantine /usr/local/bin/chromedriver
```

#### Error: "chrome not reachable"
```bash
# Instalar dependencias adicionales en Ubuntu
sudo apt-get install -y chromium-browser chromium-chromedriver
```

#### Error: "sqlite3.OperationalError"
```bash
# Problema de permisos en base de datos
chmod 777 .
chmod 666 bot_database.db
```

#### Error: "requests.exceptions.ConnectionError"
```python
# Agregar retry logic en requests
import time
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

def create_session():
    session = requests.Session()
    retry = Retry(total=3, backoff_factor=0.3)
    adapter = HTTPAdapter(max_retries=retry)
    session.mount('http://', adapter)
    session.mount('https://', adapter)
    return session
```

### Debug Mode
```python
# Activar modo debug en línea 30:
logging.basicConfig(level=logging.DEBUG)

# Agregar prints para debugging:
print(f"Scraping URL: {url}")
print(f"Product info: {product_info}")
print(f"Store detected: {store}")
```

## Consideraciones de Seguridad

### Protección del Token
```bash
# Usar variables de entorno
export TELEGRAM_BOT_TOKEN="tu_token_aqui"

# En el código:
import os
BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
```

### Rate Limiting
```python
# Implementar rate limiting para requests
import time

class RateLimiter:
    def __init__(self, min_interval=1.0):
        self.min_interval = min_interval
        self.last_called = 0

    def wait(self):
        elapsed = time.time() - self.last_called
        left_to_wait = self.min_interval - elapsed
        if left_to_wait > 0:
            time.sleep(left_to_wait)
        self.last_called = time.time()
```

### Respeto a robots.txt
```python
# Verificar robots.txt antes de hacer scraping
import urllib.robotparser

def can_fetch(url):
    rp = urllib.robotparser.RobotFileParser()
    rp.set_url(f"{url}/robots.txt")
    rp.read()
    return rp.can_fetch('*', url)
```

## Mantenimiento

### Actualizaciones Regulares
```bash
# Actualizar dependencias mensualmente
pip list --outdated
pip install --upgrade pyTelegramBotAPI requests beautifulsoup4 selenium

# Verificar cambios en sitios web
# Los selectores CSS pueden cambiar, revisar regularmente
```

### Backup de Datos
```bash
# Backup automático de la base de datos
cp bot_database.db "backup_$(date +%Y%m%d_%H%M%S).db"

# Script de backup automatizado
#!/bin/bash
BACKUP_DIR="/path/to/backups"
DATE=$(date +%Y%m%d_%H%M%S)
cp bot_database.db "$BACKUP_DIR/backup_$DATE.db"
find $BACKUP_DIR -name "backup_*.db" -mtime +30 -delete
```

## Próximas Mejoras

### Funcionalidades Planeadas
- [ ] Soporte para más tiendas (MercadoLibre, Amazon)
- [ ] Alertas de promociones específicas (Cyber Monday, Black Friday)
- [ ] Comparador de precios entre tiendas
- [ ] Historial de precios con gráficos
- [ ] API REST para integración externa
- [ ] Bot para WhatsApp
- [ ] Notificaciones por email
- [ ] Dashboard web administrativo

### Optimizaciones Técnicas
- [ ] Implementar cache Redis
- [ ] Usar Celery para tareas asíncronas
- [ ] Migrar a PostgreSQL
- [ ] Implementar machine learning para detección de ofertas
- [ ] Usar proxies rotativos para evitar bloqueos
- [ ] Implementar OCR para sitios con precios en imágenes

## Licencia
Este proyecto es de código abierto bajo licencia MIT.

## Soporte
Para soporte técnico, reportar bugs o sugerir mejoras:
- GitHub Issues: [Crear issue]
- Email: support@retailbot.cl
- Telegram: @RetailBotSupport

## Contribuciones
Las contribuciones son bienvenidas. Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature
3. Commit tus cambios
4. Push a la rama
5. Abre un Pull Request

---

**¡Gracias por usar el Bot de Retail Chileno! 🇨🇱🛒**