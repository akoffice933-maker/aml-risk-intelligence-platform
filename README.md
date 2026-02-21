# 🚀 AML Risk Intelligence Platform 2026

**Enterprise-grade система мониторинга рисков для P2P транзакций с AI и self-learning**

## 📋 Оглавление

- [Архитектура](#архитектура)
- [Быстрый старт](#быстрый-старт)
- [Требования](#требования)
- [Установка](#установка)
- [Конфигурация](#конфигурация)
- [Мониторинг](#мониторинг)
- [API документация](#api-документация)
- [Безопасность](#безопасность)
- [Troubleshooting](#troubleshooting)

## 🏗️ Архитектура

### Компоненты системы

```
┌─────────────────────────────────────────────────────────────┐
│                     Traefik 3.6.7 (SSL/TLS)                 │
│          Rate Limiting | Security Headers | Let's Encrypt    │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
        ▼                     ▼                     ▼
┌──────────────┐      ┌──────────────┐     ┌──────────────┐
│   n8n 2.4.6  │      │  Grafana     │     │  Prometheus  │
│  Orchestrator│◄─────┤  11.7.2      │◄────┤   3.5.1      │
└──────────────┘      │  Dashboards  │     │   Metrics    │
        │             └──────────────┘     └──────────────┘
        │                                          │
        ▼                                          ▼
┌──────────────────────────────┐         ┌───────────────┐
│   PostgreSQL 17.7            │         │ Alertmanager  │
│   - AML Rules Engine         │         │  Telegram     │
│   - WORM Transaction Log     │         └───────────────┘
│   - Blacklist/Whitelist DB   │
│   - Risk Signatures          │
└──────────────────────────────┘
        │
        ▼
┌──────────────┐
│  Redis 7.4.2 │
│  Cache/Queue │
└──────────────┘
```

### Технологический стек

| Компонент | Версия | Назначение |
|-----------|--------|-----------|
| PostgreSQL | 17.7 | Основная БД с WORM-логированием |
| Redis | 7.4.2 | Кэш и очереди задач |
| n8n | 2.4.6 | Оркестратор workflow и API |
| Traefik | 3.6.7 | Reverse proxy с SSL |
| Prometheus | 3.5.1 | Сбор метрик системы |
| Grafana | 11.7.2 | Визуализация метрик |
| Alertmanager | 0.27.0 | Система алертов |

## ⚡ Быстрый старт

### Минимальная установка (5 минут)

```bash
# 1. Клонировать репозиторий
git clone <repository-url>
cd aml-platform

# 2. Запустить мастер установки
chmod +x scripts/deploy.sh
sudo ./scripts/deploy.sh

# 3. Проверить статус
docker ps
./scripts/monitor.sh
```

### ⭐ ПОЛНЫЙ WORKFLOW (Darknet + Exchange Freeze)

➡️ **[FULL_WORKFLOW_SETUP.md](FULL_WORKFLOW_SETUP.md)** - готовый workflow за 5 минут!

**Workflow:** `workflows/AML_CHECK_FULL.json` - импортируйте в n8n

**Что включено:**
- ✅ Darknet Detection
- ✅ TRC-20 Enhanced
- ✅ **Exchange Freeze Risk** (17 бирж) ⭐ НОВОЕ!
- ✅ Critical Telegram Alerts

### 🔥 Приоритеты для USDT TRC-20 (НОВОЕ!)

Усиленные проверки специально для Tron network:

➡️ **[TRC20_QUICK_SETUP.md](TRC20_QUICK_SETUP.md)** - быстрая настройка (10 мин)  
➡️ **[docs/USDT_TRC20_PRIORITY.md](docs/USDT_TRC20_PRIORITY.md)** - полная документация

**Что включено:**
- ✅ Приоритизированные проверки (20 правил)
- ✅ Строже velocity limits (20 tx/час vs 50)
- ✅ Ниже пороги amount ($3k vs $5k)
- ✅ Специфичные для TRC-20 паттерны
- ✅ Готовый enhanced workflow

### 🎯 Следующие шаги после установки:

**➡️ [INSTALLATION.md](INSTALLATION.md)** - Полное руководство по установке + настройке API + импорту workflows

Или пошагово:
1. **[docs/SETUP_API_KEYS.md](docs/SETUP_API_KEYS.md)** - Настройка Telegram и других API
2. **[docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md)** - Импорт workflows в n8n
3. **[docs/NEXT_STEPS.md](docs/NEXT_STEPS.md)** - Интеграция с вашим ботом

### Доступ к интерфейсам

После успешного развертывания:

- **n8n Dashboard**: http://localhost:5678 (admin / <generated_password>)
- **Grafana**: http://localhost:3000 (admin / <generated_password>)
- **Prometheus**: http://localhost:9090
- **Traefik Dashboard**: http://localhost:8080

**Пароли в файле**: `CREDENTIALS.txt` (создается автоматически)

## 📋 Требования

### Аппаратные требования

**Минимальные:**
- 4 CPU cores
- 8 GB RAM
- 100 GB SSD
- Ubuntu 22.04 LTS

**Рекомендуемые (Production):**
- 8+ CPU cores
- 16+ GB RAM
- 200+ GB NVMe SSD
- Ubuntu 24.04 LTS
- Dedicated network

### Программные требования

- Docker 24.0+
- Docker Compose 2.20+
- Git 2.40+
- OpenSSL 3.0+
- (Опционально) Домен с DNS для SSL

## 🚀 Установка

### Автоматическая установка (рекомендуется)

```bash
# Скачать и запустить установщик
curl -fsSL https://raw.githubusercontent.com/<repo>/install.sh | sudo bash
```

### Ручная установка

#### Шаг 1: Подготовка сервера

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка зависимостей
sudo apt install -y curl git htop ufw fail2ban

# Создание пользователя
sudo useradd -m -s /bin/bash amluser
sudo usermod -aG sudo amluser
```

#### Шаг 2: Установка Docker

```bash
# Установка Docker
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker $USER

# Установка Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.24.5/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

#### Шаг 3: Развертывание платформы

```bash
# Создание структуры
sudo mkdir -p /opt/aml-platform
sudo chown -R amluser:amluser /opt/aml-platform
cd /opt/aml-platform

# Клонирование репозитория
git clone <repository-url> .

# Генерация секретов
./scripts/generate-secrets.sh

# Запуск всех сервисов
docker-compose up -d

# Проверка статуса
docker-compose ps
./scripts/monitor.sh
```

## ⚙️ Конфигурация

### Переменные окружения (.env)

Основные настройки в файле `.env`:

```bash
# Базовые настройки
AML_VERSION=3.0.0
DEPLOY_ENV=production
TIMEZONE=Europe/Moscow

# PostgreSQL
DB_NAME=aml_platform_prod
DB_USER=aml_admin
DB_PASSWORD=<auto-generated>

# Redis
REDIS_PASSWORD=<auto-generated>

# n8n
N8N_USER=admin
N8N_PASSWORD=<auto-generated>
WEBHOOK_URL=https://aml.yourdomain.com

# SSL
ACME_EMAIL=admin@yourdomain.com
DOMAIN=aml.yourdomain.com
```

### Профили развертывания

Система поддерживает 3 профиля:

1. **development** - локальная разработка
```bash
docker-compose --profile dev up -d
```

2. **staging** - тестовая среда
```bash
docker-compose --profile staging up -d
```

3. **production** - боевая среда
```bash
docker-compose --profile production up -d
```

## 📊 Мониторинг

### Health Check всех сервисов

```bash
# Автоматическая проверка
./scripts/monitor.sh

# Ручная проверка
curl http://localhost:5678/healthz  # n8n
curl http://localhost:9090/-/healthy # Prometheus
```

### Grafana Dashboards

Доступные дашборды:

1. **AML Platform Overview** - общее состояние системы
2. **Transaction Risk Analysis** - анализ транзакций в реальном времени
3. **System Health** - метрики производительности
4. **Postgres Performance** - состояние базы данных

### Алерты

Настроенные алерты через Alertmanager:

- 🔴 **Critical**: Сервис недоступен > 5 минут
- 🟠 **Warning**: CPU > 80%, RAM > 90%
- 🟡 **Info**: Высокая нагрузка на БД

Каналы уведомлений:
- Telegram бот
- Email
- Webhook (опционально)

## 📡 API Документация

### AML Check API

**Endpoint**: `POST /webhook/aml-check`

**Request:**
```json
{
  "transaction_id": "tx_123456",
  "wallet_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
  "amount": 1500.50,
  "currency": "USDT",
  "network": "ethereum",
  "counterparty": "0x8626f6940E2eb28930eFb4CeF49B2d1F2C9C1199",
  "timestamp": "2026-01-24T12:00:00Z"
}
```

**Response:**
```json
{
  "risk_score": 75,
  "risk_level": "HIGH",
  "decision": "BLOCK",
  "explanation": [
    "Адрес находится в OFAC санкционном списке",
    "Обнаружена связь со scam проектом (ChainAbuse ID: 12345)",
    "Velocity rule: >10 транзакций за последний час"
  ],
  "evidence": {
    "blacklist_match": true,
    "blacklist_source": "OFAC_SDN",
    "scam_reports": 3,
    "velocity_count": 12,
    "wallet_age_days": 5
  },
  "recommendations": [
    "Заблокировать транзакцию",
    "Провести ручную проверку",
    "Уведомить комплаенс отдел"
  ],
  "transaction_log_id": "log_789012",
  "processing_time_ms": 324
}
```

### Поддерживаемые эндпоинты

| Метод | Эндпоинт | Описание |
|-------|----------|----------|
| POST | `/webhook/aml-check` | Основная проверка транзакции |
| POST | `/webhook/update-blacklist` | Обновление blacklist |
| GET | `/webhook/risk-profile/:address` | Получить профиль риска адреса |
| GET | `/healthz` | Health check |
| GET | `/metrics` | Prometheus метрики |

## 🔒 Безопасность

### Основные принципы

1. **Zero Trust Architecture** - все внутренние подключения авторизуются
2. **Secrets Management** - все пароли через Docker Secrets
3. **Network Isolation** - внутренняя сеть Docker без внешнего доступа
4. **WORM Logging** - неизменяемый аудит-лог всех транзакций
5. **SSL/TLS** - обязательное шифрование в production

### Docker Secrets

Все чувствительные данные хранятся в `/opt/aml-platform/secrets/`:

```
secrets/
├── db_password.txt          # PostgreSQL пароль
├── redis_password.txt       # Redis пароль
├── n8n_encryption_key.txt   # n8n encryption key
├── grafana_admin_password.txt
└── telegram_bot_token.txt
```

**⚠️ ВАЖНО**: Директория `secrets/` НЕ должна попадать в git!

### Rate Limiting

Traefik настроен с лимитами:

- **API эндпоинты**: 100 requests/minute на IP
- **Dashboard**: 20 requests/minute на IP
- **Webhook**: 1000 requests/minute (burst)

### Firewall правила

```bash
# Только необходимые порты открыты
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP (redirect)
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

## 🔧 Troubleshooting

### Частые проблемы

#### 1. n8n не запускается

**Симптомы**: Контейнер n8n в состоянии "restarting"

**Решение**:
```bash
# Проверить логи
docker logs aml-n8n

# Проверить подключение к БД
docker exec aml-postgres pg_isready

# Пересоздать контейнер
docker-compose restart n8n
```

#### 2. PostgreSQL медленно работает

**Симптомы**: Запросы выполняются > 1 секунды

**Решение**:
```bash
# Проверить активные соединения
docker exec aml-postgres psql -U aml_admin -d aml_platform_prod -c "SELECT count(*) FROM pg_stat_activity;"

# Оптимизировать конфигурацию
./scripts/optimize-postgres.sh

# Создать индексы
./scripts/create-indexes.sh
```

#### 3. Закончилось место на диске

**Симптомы**: Ошибки "no space left on device"

**Решение**:
```bash
# Очистить старые логи Docker
docker system prune -a --volumes

# Очистить логи n8n (старше 30 дней)
./scripts/cleanup-logs.sh

# Архивировать старые бэкапы
./scripts/archive-backups.sh
```

#### 4. SSL сертификат не обновляется

**Симптомы**: Ошибка "certificate expired"

**Решение**:
```bash
# Проверить статус сертификата
docker logs aml-traefik | grep acme

# Удалить старый сертификат
rm data/traefik/acme.json

# Перезапустить Traefik
docker-compose restart traefik
```

### Диагностические команды

```bash
# Проверка всех сервисов
./scripts/monitor.sh

# Проверка логов
docker-compose logs -f --tail=100

# Проверка производительности
docker stats

# Проверка сетевого подключения
docker network inspect aml-network

# Тест AML API
./scripts/test-api.sh
```

### Получение помощи

1. Проверьте [FAQ](docs/FAQ.md)
2. Просмотрите [Issues](https://github.com/<repo>/issues)
3. Обратитесь в [Telegram канал поддержки](https://t.me/aml_platform_support)

## 📦 Бэкапы

### Автоматические бэкапы

Настроены ежедневные бэкапы через cron:

```bash
# PostgreSQL - каждый день в 02:00
0 2 * * * /opt/aml-platform/scripts/backup.sh

# Retention policy
- Daily: 7 дней
- Weekly: 4 недели
- Monthly: 12 месяцев
```

### Ручной бэкап

```bash
# Создать бэкап
./scripts/backup.sh

# Восстановить из бэкапа
./scripts/restore.sh backups/aml_platform_2026-01-24.sql.gz
```

## 🔄 Обновление

### Обновление всей системы

```bash
# Автоматическое обновление
./scripts/update.sh

# С созданием бэкапа
./scripts/update.sh --with-backup
```

### Обновление отдельного компонента

```bash
# Обновить только n8n
docker-compose pull n8n
docker-compose up -d n8n

# Обновить все образы
docker-compose pull
docker-compose up -d
```

## 📈 Производительность

### Оптимизация для высоких нагрузок

Для обработки > 10,000 транзакций/час:

1. **Увеличить PostgreSQL connections pool**:
```bash
# В config/postgres/postgresql.conf
max_connections = 300
shared_buffers = 4GB
effective_cache_size = 12GB
```

2. **Включить Redis cluster**:
```bash
# Запустить с репликацией
docker-compose --profile redis-cluster up -d
```

3. **Масштабировать n8n**:
```bash
# Запустить 3 инстанса n8n
docker-compose up -d --scale n8n=3
```

## 📚 Полная документация

### 🌟 Начните здесь:
- **[START_HERE.md](START_HERE.md)** - Навигация по всей документации
- **[INSTALLATION.md](INSTALLATION.md)** - Полное руководство: установка + API + workflows

### 📖 По этапам:
1. [docs/QUICK_START.md](docs/QUICK_START.md) - Быстрый старт (5 мин)
2. [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - Детальная установка
3. [docs/SETUP_API_KEYS.md](docs/SETUP_API_KEYS.md) - Настройка API ключей
4. [docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md) - Импорт n8n workflows
5. [docs/NEXT_STEPS.md](docs/NEXT_STEPS.md) - Интеграция и кастомизация

### 📡 Справочники:
- [docs/API.md](docs/API.md) - API документация с примерами
- [docs/SECURITY.md](docs/SECURITY.md) - Security best practices
- [docs/USDT_TRC20_PRIORITY.md](docs/USDT_TRC20_PRIORITY.md) - Приоритеты для USDT TRC-20
- [docs/DARKNET_DETECTION.md](docs/DARKNET_DETECTION.md) - **Проверка даркнета** 🕵️
- [docs/EXCHANGE_FREEZE_RISK.md](docs/EXCHANGE_FREEZE_RISK.md) - **Риск блокировки на биржах** ⚠️ НОВОЕ!
- [DARKNET_SETUP.md](DARKNET_SETUP.md) - Быстрая настройка даркнета (10 мин)
- [EXCHANGE_FREEZE_SETUP.md](EXCHANGE_FREEZE_SETUP.md) - Настройка предупреждений о биржах (5 мин) ⭐
- [INDEX.md](INDEX.md) - Полный индекс всех файлов

## 📄 Лицензия

Copyright © 2026 AML Risk Intelligence Platform

## 🤝 Контрибьюторы

Спасибо всем, кто участвует в развитии проекта!

## 📞 Контакты

- **Email**: support@aml-platform.com
- **Telegram**: @aml_platform_support
- **Documentation**: https://docs.aml-platform.com

---

**Версия**: 3.0.0  
**Дата**: 24 января 2026  
**Статус**: ✅ Production Ready
