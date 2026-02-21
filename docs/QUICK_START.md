# ⚡ AML Risk Platform - Quick Start Guide

## 🎯 5-минутная установка

Этот гайд для тех, кто хочет запустить систему максимально быстро.

### Шаг 1: Подготовка (1 минута)

```bash
# Проверка требований
lsb_release -a    # Ubuntu 22.04+
free -h           # 8+ GB RAM
df -h             # 50+ GB свободно
```

### Шаг 2: Установка Docker (2 минуты)

```bash
# Если Docker уже установлен - пропустите этот шаг
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER
newgrp docker
```

### Шаг 3: Скачивание проекта (30 секунд)

```bash
# Клонирование
git clone <repository-url>
cd aml-platform

# ИЛИ скачивание архива
wget <archive-url> -O aml.tar.gz
tar -xzf aml.tar.gz && cd aml-platform
```

### Шаг 4: Запуск (1 минута)

```bash
# Автоматическая установка
chmod +x scripts/deploy.sh
sudo ./scripts/deploy.sh

# Ожидание готовности (3-5 минут)
```

### Шаг 5: Проверка (30 секунд)

```bash
# Проверка статуса
docker compose ps

# Должны быть запущены:
# ✓ aml-postgres
# ✓ aml-redis
# ✓ aml-n8n
# ✓ aml-grafana
# ✓ aml-prometheus
```

## 🎉 Готово!

Откройте в браузере:

- **n8n**: http://localhost:5678
- **Grafana**: http://localhost:3000

Учетные данные в файле `CREDENTIALS.txt`

## 📝 Следующие шаги

1. Войти в n8n и импортировать workflows из `workflows/`
2. Настроить credentials для PostgreSQL
3. Активировать workflows
4. Протестировать API:

```bash
curl -X POST http://localhost:5678/webhook/aml-check \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test_001",
    "wallet_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
    "amount": 100.50,
    "currency": "USDT"
  }'
```

## 🆘 Проблемы?

```bash
# Проверить логи
docker compose logs -f

# Проверить ресурсы
docker stats

# Перезапустить
docker compose restart

# Полная документация
cat DEPLOYMENT_GUIDE.md
```

## 🚀 Production?

Для production развертывания см. [DEPLOYMENT_GUIDE.md](../DEPLOYMENT_GUIDE.md)
