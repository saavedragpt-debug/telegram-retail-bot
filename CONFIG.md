# Configuración adicional para el Bot de Telegram

## Variables de Entorno

### Configuración básica
```bash
# Token del bot de Telegram
export TELEGRAM_BOT_TOKEN="tu_token_del_botfather"

# Configuraciones opcionales
export BOT_NAME="Retail Chile Bot"
export BOT_USERNAME="@tu_bot_username"
export DATABASE_PATH="./bot_database.db"

# Configuración de monitoreo
export CHECK_INTERVAL_MINUTES=30
export PRICE_THRESHOLD_PERCENT=10

# Configuración de Selenium
export SELENIUM_HEADLESS=true
export SELENIUM_TIMEOUT=30
```

### Configuración avanzada
```bash
# Para producción
export LOG_LEVEL="INFO"
export LOG_FILE="./logs/bot.log"
export MAX_WORKERS=4

# Para desarrollo/debug
export LOG_LEVEL="DEBUG"
export DEBUG_MODE=true
```

## Configuración de Tiendas (stores_config.json)

```json
{
  "stores": {
    "falabella": {
      "name": "Falabella",
      "base_url": "https://www.falabella.com",
      "search_url": "https://www.falabella.com/falabella-cl/search?Ntt={}",
      "selectors": {
        "price": [".price-1", ".price", "[data-price]"],
        "name": [".product-name", "h1", ".title"],
        "stock": [".stock-info", ".availability"],
        "image": [".product-image img", ".main-image img"]
      },
      "currency": "CLP",
      "enabled": true
    },
    "ripley": {
      "name": "Ripley",
      "base_url": "https://www.ripley.cl",
      "search_url": "https://www.ripley.cl/search/{}",
      "selectors": {
        "price": [".price", ".price-container", "[data-price]"],
        "name": [".product-title", "h1", ".name"],
        "stock": [".availability", ".stock"],
        "image": [".product-img img", ".main-img img"]
      },
      "currency": "CLP",
      "enabled": true
    },
    "lider": {
      "name": "Líder",
      "base_url": "https://www.lider.cl",
      "search_url": "https://www.lider.cl/search?keyword={}",
      "selectors": {
        "price": [".price-sell", ".price", ".current-price"],
        "name": [".product-name", "h1", ".title"],
        "stock": [".stock-label", ".availability"],
        "image": [".product-image img", ".hero-image img"]
      },
      "currency": "CLP",
      "enabled": true
    },
    "paris": {
      "name": "Paris",
      "base_url": "https://www.paris.cl",
      "search_url": "https://www.paris.cl/search/?q={}",
      "selectors": {
        "price": [".price-normal", ".price", ".selling-price"],
        "name": [".product-item-name", "h1", ".product-title"],
        "stock": [".stock-status", ".availability"],
        "image": [".product-image img", ".main-image img"]
      },
      "currency": "CLP",
      "enabled": true
    },
    "sodimac": {
      "name": "Sodimac",
      "base_url": "https://www.sodimac.cl",
      "search_url": "https://www.sodimac.cl/search/{}",
      "selectors": {
        "price": [".price-current", ".price", ".final-price"],
        "name": [".product-title", "h1", ".name"],
        "stock": [".stock-message", ".availability"],
        "image": [".product-img img", ".gallery-img img"]
      },
      "currency": "CLP",
      "enabled": true
    }
  },
  "global_settings": {
    "request_delay": 2,
    "max_retries": 3,
    "timeout": 30,
    "use_selenium_fallback": true,
    "respect_robots_txt": true
  }
}
```

## Configuración de Base de Datos

### Configuración SQLite (por defecto)
```python
DATABASE_CONFIG = {
    "type": "sqlite",
    "path": "bot_database.db",
    "backup_enabled": True,
    "backup_interval_hours": 24
}
```

### Configuración PostgreSQL (opcional)
```python
DATABASE_CONFIG = {
    "type": "postgresql",
    "host": "localhost",
    "port": 5432,
    "database": "retail_bot",
    "username": "bot_user",
    "password": "secure_password",
    "connection_pool_size": 5
}
```

## Configuración de Notificaciones

```json
{
  "notifications": {
    "price_drop": {
      "enabled": true,
      "threshold_percent": 10,
      "min_amount": 1000,
      "max_notifications_per_day": 10
    },
    "stock_available": {
      "enabled": true,
      "recheck_interval_hours": 6
    },
    "new_promotions": {
      "enabled": true,
      "keywords": ["oferta", "descuento", "promo", "cyber", "black friday"]
    },
    "daily_summary": {
      "enabled": false,
      "time": "09:00",
      "timezone": "America/Santiago"
    }
  },
  "message_templates": {
    "price_drop": "📉 ¡PRECIO BAJO!\n\n📦 **{product_name}**\n💰 Precio anterior: ${old_price:,.0f}\n💸 Precio actual: ${new_price:,.0f}\n💵 Ahorro: ${savings:,.0f} ({savings_percent:.1f}%)\n\n¡Es un buen momento para comprar!",
    "stock_available": "✅ ¡VOLVIÓ EL STOCK!\n\n📦 **{product_name}**\n\nEl producto ya está disponible nuevamente.\n¡No pierdas la oportunidad!",
    "welcome": "🛒 ¡Bienvenido al Bot de Monitoreo de Retail Chileno!\n\nEste bot te permite monitorear precios, promociones y stock de productos en las principales tiendas de retail de Chile."
  }
}
```

## Configuración de Seguridad

```json
{
  "security": {
    "rate_limiting": {
      "enabled": true,
      "requests_per_minute": 60,
      "requests_per_hour": 1000
    },
    "user_limits": {
      "max_products_per_user": 50,
      "max_searches_per_day": 100
    },
    "data_protection": {
      "encrypt_sensitive_data": true,
      "data_retention_days": 365,
      "anonymize_logs": true
    },
    "telegram": {
      "webhook_secret": "tu_secreto_webhook",
      "allowed_updates": ["message", "callback_query"],
      "drop_pending_updates": true
    }
  }
}
```

## Configuración de Proxy (opcional)

```json
{
  "proxy": {
    "enabled": false,
    "type": "http",
    "host": "proxy.ejemplo.com",
    "port": 8080,
    "username": "usuario",
    "password": "contraseña",
    "rotation": {
      "enabled": true,
      "interval_minutes": 30,
      "proxy_list": [
        {
          "host": "proxy1.ejemplo.com",
          "port": 8080
        },
        {
          "host": "proxy2.ejemplo.com", 
          "port": 8080
        }
      ]
    }
  }
}
```

## Configuración de Logging

```json
{
  "logging": {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "handlers": {
      "console": {
        "enabled": true,
        "level": "INFO"
      },
      "file": {
        "enabled": true,
        "level": "DEBUG",
        "filename": "logs/bot.log",
        "max_bytes": 10485760,
        "backup_count": 5
      },
      "telegram": {
        "enabled": false,
        "level": "ERROR",
        "chat_id": "tu_chat_id_admin",
        "bot_token": "token_bot_admin"
      }
    }
  }
}
```

## Scripts de Utilidad

### Script de inicio (start.sh)
```bash
#!/bin/bash

# Cargar variables de entorno
source .env

# Activar entorno virtual
source venv/bin/activate

# Crear directorios necesarios
mkdir -p logs
mkdir -p backups

# Backup de la base de datos
if [ -f "bot_database.db" ]; then
    cp bot_database.db "backups/backup_$(date +%Y%m%d_%H%M%S).db"
fi

# Limpiar backups antiguos (más de 30 días)
find backups/ -name "backup_*.db" -mtime +30 -delete

# Iniciar el bot
echo "Iniciando Bot de Retail Chileno..."
python telegram-retail-bot.py
```

### Script de deploy (deploy.sh)
```bash
#!/bin/bash

echo "Desplegando Bot de Retail Chileno..."

# Detener servicio si está corriendo
sudo systemctl stop telegram-retail-bot 2>/dev/null || true

# Actualizar código
git pull origin main

# Instalar/actualizar dependencias
pip install -r requirements.txt --upgrade

# Ejecutar migraciones de DB si existen
python migrate_db.py 2>/dev/null || true

# Reiniciar servicio
sudo systemctl start telegram-retail-bot
sudo systemctl status telegram-retail-bot

echo "Deploy completado!"
```

### Script de monitoreo (monitor.sh)
```bash
#!/bin/bash

# Verificar si el bot está corriendo
if ! pgrep -f "telegram-retail-bot.py" > /dev/null; then
    echo "Bot no está corriendo. Reiniciando..."
    sudo systemctl restart telegram-retail-bot
    
    # Notificar por Telegram
    curl -X POST "https://api.telegram.org/bot$ADMIN_BOT_TOKEN/sendMessage" \
         -d chat_id="$ADMIN_CHAT_ID" \
         -d text="⚠️ Bot reiniciado automáticamente"
fi

# Verificar uso de memoria
MEMORY_USAGE=$(ps -p $(pgrep -f telegram-retail-bot.py) -o %mem --no-headers)
if (( $(echo "$MEMORY_USAGE > 80" | bc -l) )); then
    echo "Uso alto de memoria: $MEMORY_USAGE%"
    # Reiniciar si es necesario
fi

# Verificar espacio en disco
DISK_USAGE=$(df / | tail -1 | awk '{print $5}' | sed 's/%//')
if [ $DISK_USAGE -gt 90 ]; then
    echo "Espacio en disco bajo: $DISK_USAGE%"
    # Limpiar logs antiguos
    find logs/ -name "*.log" -mtime +7 -delete
fi
```

## Configuración de Cron

```bash
# Editar crontab
crontab -e

# Agregar estas líneas:

# Monitoreo cada 5 minutos
*/5 * * * * /path/to/project/monitor.sh

# Backup diario a las 2 AM
0 2 * * * /path/to/project/backup.sh

# Limpiar logs semanalmente
0 0 * * 0 find /path/to/project/logs -name "*.log" -mtime +30 -delete

# Restart semanal (domingo 3 AM)
0 3 * * 0 sudo systemctl restart telegram-retail-bot
```

## Configuración Docker

### Dockerfile
```dockerfile
FROM python:3.9-slim

# Instalar dependencias del sistema
RUN apt-get update && apt-get install -y \
    chromium \
    chromium-driver \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Crear usuario no-root
RUN useradd -m -u 1000 botuser

WORKDIR /app

# Copiar requirements e instalar dependencias Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código fuente
COPY . .

# Cambiar propietario
RUN chown -R botuser:botuser /app

USER botuser

# Crear directorio para datos
RUN mkdir -p /app/data /app/logs

VOLUME ["/app/data", "/app/logs"]

CMD ["python", "telegram-retail-bot.py"]
```

### docker-compose.yml
```yaml
version: '3.8'

services:
  telegram-bot:
    build: .
    container_name: retail-bot
    restart: unless-stopped
    environment:
      - TELEGRAM_BOT_TOKEN=${TELEGRAM_BOT_TOKEN}
      - DATABASE_PATH=/app/data/bot_database.db
      - LOG_LEVEL=INFO
    volumes:
      - ./data:/app/data
      - ./logs:/app/logs
      - ./config:/app/config:ro
    networks:
      - bot-network

  # Base de datos opcional (PostgreSQL)
  postgres:
    image: postgres:13
    container_name: retail-bot-db
    restart: unless-stopped
    environment:
      - POSTGRES_DB=retail_bot
      - POSTGRES_USER=bot_user
      - POSTGRES_PASSWORD=${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - bot-network

  # Redis para cache (opcional)
  redis:
    image: redis:6-alpine
    container_name: retail-bot-cache
    restart: unless-stopped
    networks:
      - bot-network

volumes:
  postgres_data:

networks:
  bot-network:
    driver: bridge
```

### .env (para Docker)
```bash
# Telegram
TELEGRAM_BOT_TOKEN=tu_token_aqui

# Base de datos
DB_PASSWORD=password_seguro

# Configuración del bot
CHECK_INTERVAL_MINUTES=30
PRICE_THRESHOLD_PERCENT=10
LOG_LEVEL=INFO

# Configuración de producción
SELENIUM_HEADLESS=true
DEBUG_MODE=false
```