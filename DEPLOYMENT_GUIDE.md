# 🚀 AML Risk Platform 2026 - Полное руководство по развертыванию

## 📋 Оглавление

1. [Введение](#введение)
2. [Предварительные требования](#предварительные-требования)
3. [Быстрый старт](#быстрый-старт)
4. [Пошаговая установка](#пошаговая-установка)
5. [Конфигурация](#конфигурация)
6. [Проверка установки](#проверка-установки)
7. [Импорт workflows](#импорт-workflows)
8. [Настройка мониторинга](#настройка-мониторинга)
9. [Production настройки](#production-настройки)
10. [Troubleshooting](#troubleshooting)

---

## 🎯 Введение

Это руководство проведет вас через полный процесс установки **AML Risk Intelligence Platform 2026** - enterprise-grade системы для мониторинга рисков P2P транзакций.

**Что вы получите после установки:**
- ✅ Полнофункциональную AML платформу с AI
- ✅ WORM-логирование для compliance
- ✅ Автоматическую проверку blacklist (OFAC, Chainabuse)
- ✅ Velocity checking и fraud detection
- ✅ Мониторинг в реальном времени (Grafana + Prometheus)
- ✅ Алерты в Telegram/Email
- ✅ API для интеграции с ботами

**Время установки:** 30-60 минут

---

## 📋 Предварительные требования

### Аппаратные требования

**Минимальные (development):**
- 4 CPU cores
- 8 GB RAM
- 100 GB SSD
- Ubuntu 22.04 LTS

**Рекомендуемые (production):**
- 8+ CPU cores
- 16+ GB RAM
- 200+ GB NVMe SSD
- Ubuntu 22.04/24.04 LTS
- Dedicated 1 Gbps network

### Программные требования

- **OS**: Ubuntu 22.04 LTS или 24.04 LTS
- **Docker**: 24.0+
- **Docker Compose**: 2.20+
- **Git**: 2.40+
- **OpenSSL**: 3.0+
- (Опционально) Домен с DNS для SSL

### Доступы и ключи

Подготовьте следующие данные (опционально, можно настроить позже):

```bash
# Telegram Bot (для алертов)
TELEGRAM_BOT_TOKEN=your_bot_token
TELEGRAM_ALERTS_CHAT_ID=your_chat_id

# Email SMTP (для уведомлений)
SMTP_HOST=smtp.gmail.com
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password

# Blockchain Intelligence APIs (опционально)
ARKHAM_API_KEY=your_key
CHAINABUSE_API_KEY=your_key
```

---

## ⚡ Быстрый старт

Для тех, кто хочет запустить систему максимально быстро:

```bash
# 1. Клонировать репозиторий
git clone <repository-url>
cd aml-platform

# 2. Запустить автоматическую установку
chmod +x scripts/deploy.sh
sudo ./scripts/deploy.sh

# 3. Дождаться завершения (5-10 минут)
# 4. Открыть n8n: http://localhost:5678
# 5. Использовать учетные данные из CREDENTIALS.txt
```

**Вот и все!** Платформа готова к работе.

Для production развертывания продолжите чтение.

---

## 🛠️ Пошаговая установка

### Шаг 1: Подготовка сервера

```bash
# Обновление системы
sudo apt update && sudo apt upgrade -y

# Установка базовых утилит
sudo apt install -y curl wget git htop nano tmux ufw fail2ban

# Настройка firewall
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw --force enable

# Создание пользователя для AML Platform
sudo useradd -m -s /bin/bash amluser
sudo usermod -aG sudo amluser
echo "amluser:$(openssl rand -base64 32)" | sudo chpasswd

# Переключение на нового пользователя
sudo su - amluser
```

### Шаг 2: Установка Docker

```bash
# Удаление старых версий
sudo apt remove -y docker docker-engine docker.io containerd runc

# Установка зависимостей
sudo apt install -y apt-transport-https ca-certificates curl software-properties-common

# Добавление GPG ключа Docker
sudo mkdir -p /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | \
  sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg

# Добавление репозитория
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] \
  https://download.docker.com/linux/ubuntu $(lsb_release -cs) stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# Установка Docker
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# Добавление пользователя в группу docker
sudo usermod -aG docker $USER
newgrp docker

# Проверка установки
docker --version
docker compose version
```

### Шаг 3: Клонирование проекта

```bash
# Создание рабочей директории
sudo mkdir -p /opt/aml-platform
sudo chown -R $USER:$USER /opt/aml-platform
cd /opt/aml-platform

# Клонирование репозитория
git clone <repository-url> .

# Или скачивание архива
# wget <archive-url> -O aml-platform.tar.gz
# tar -xzf aml-platform.tar.gz

# Проверка структуры
ls -la
```

### Шаг 4: Генерация секретов

```bash
# Копирование примера конфигурации
cp env.example .env

# Генерация случайных паролей
cat > .env << EOF
# Базовые настройки
AML_VERSION=3.0.0
DEPLOY_ENV=production
TIMEZONE=Europe/Moscow

# PostgreSQL
DB_NAME=aml_platform_prod
DB_USER=aml_admin
DB_PASSWORD=$(openssl rand -base64 32 | tr -dc 'a-zA-Z0-9' | head -c 32)
POSTGRES_PORT=5432

# Redis
REDIS_PASSWORD=$(openssl rand -base64 32 | tr -dc 'a-zA-Z0-9' | head -c 32)
REDIS_PORT=6379

# n8n
N8N_USER=admin
N8N_PASSWORD=$(openssl rand -base64 24 | tr -dc 'a-zA-Z0-9' | head -c 24)
N8N_PORT=5678
N8N_PROTOCOL=http
N8N_HOST=localhost
WEBHOOK_URL=http://localhost:5678

# Grafana
GRAFANA_ADMIN_USER=admin
GRAFANA_ADMIN_PASSWORD=$(openssl rand -base64 24 | tr -dc 'a-zA-Z0-9' | head -c 24)
GRAFANA_SECRET_KEY=$(openssl rand -base64 32)

# Безопасность
ENCRYPTION_KEY=$(openssl rand -base64 48)
AML_SECRET_SALT=$(openssl rand -base64 64)

# Остальные настройки по умолчанию
EOF

# Защита файла
chmod 600 .env

echo "✅ Секреты сгенерированы!"
echo "Учетные данные сохранены в .env"
```

### Шаг 5: Запуск платформы

```bash
# Запуск всех сервисов
docker compose up -d

# Проверка статуса
docker compose ps

# Ожидание готовности (1-2 минуты)
sleep 120

# Проверка логов
docker compose logs -f --tail=50
```

### Шаг 6: Проверка установки

```bash
# Запуск скрипта мониторинга
chmod +x scripts/monitor.sh
./scripts/monitor.sh
```

Вы должны увидеть все сервисы в статусе "Running" и "Healthy".

---

## ⚙️ Конфигурация

### Настройка для production

#### 1. SSL сертификаты

Для production обязательно настройте SSL:

```bash
# Обновить .env
nano .env

# Изменить следующие параметры:
N8N_PROTOCOL=https
N8N_HOST=aml.yourdomain.com
WEBHOOK_URL=https://aml.yourdomain.com
DOMAIN=aml.yourdomain.com
ACME_EMAIL=admin@yourdomain.com
```

#### 2. Запуск с Traefik

```bash
# Запуск с production профилем
docker compose --profile production up -d

# Traefik автоматически получит SSL сертификат от Let's Encrypt
```

#### 3. Настройка алертов

```bash
# Редактирование .env
nano .env

# Добавить Telegram конфигурацию
TELEGRAM_BOT_TOKEN=123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11
TELEGRAM_ALERTS_CHAT_ID=-1001234567890

# Добавить SMTP конфигурацию
SMTP_ENABLED=true
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
SMTP_FROM=noreply@aml-platform.com
SMTP_TO=admin@yourdomain.com
```

#### 4. Настройка внешних API

```bash
# Редактирование .env
nano .env

# Добавить API ключи
ARKHAM_API_KEY=your_arkham_key
NANSEN_API_KEY=your_nansen_key
CHAINABUSE_API_KEY=your_chainabuse_key
COVALENT_API_KEY=your_covalent_key
```

### Оптимизация производительности

Для обработки высоких нагрузок (> 10,000 транзакций/час):

```bash
# Редактирование .env
nano .env

# Увеличение ресурсов PostgreSQL
POSTGRES_MAX_CONNECTIONS=300
POSTGRES_SHARED_BUFFERS=4GB
POSTGRES_EFFECTIVE_CACHE_SIZE=12GB

# Увеличение Redis памяти
REDIS_MAX_MEMORY=2gb

# Масштабирование n8n
# (в docker-compose.yml изменить replicas для n8n)

# Перезапуск с новыми настройками
docker compose down
docker compose up -d
```

---

## ✅ Проверка установки

### 1. Health Check всех сервисов

```bash
./scripts/monitor.sh
```

Ожидаемый результат:
```
━━━ Container Status ━━━

PostgreSQL:         ✓ Running | ✓ Healthy
Redis:              ✓ Running | ✓ Healthy
n8n:                ✓ Running | ✓ Healthy
Traefik:            ✓ Running
Prometheus:         ✓ Running
Grafana:            ✓ Running
Alertmanager:       ✓ Running

All core services are running
```

### 2. Доступ к интерфейсам

Откройте в браузере:

| Сервис | URL | Учетные данные |
|--------|-----|----------------|
| n8n | http://localhost:5678 | См. CREDENTIALS.txt |
| Grafana | http://localhost:3000 | См. CREDENTIALS.txt |
| Prometheus | http://localhost:9090 | Нет авторизации |
| Traefik | http://localhost:8080 | Нет авторизации |

### 3. Тест API

```bash
# Запуск тестового набора
chmod +x scripts/test-api.sh
./scripts/test-api.sh
```

Ожидаемый результат: все тесты пройдены.

### 4. Проверка базы данных

```bash
# Подключение к PostgreSQL
docker exec -it aml-postgres psql -U aml_admin -d aml_platform_prod

# Проверка таблиц
\dt aml.*

# Должны быть созданы таблицы:
# - wallets
# - blacklist
# - risk_rules
# - transaction_log (WORM)
# - risk_assessments
# - fraud_signatures
# - system_config
# - audit_log

# Выход
\q
```

---

## 📥 Импорт workflows

### 1. Вход в n8n

Откройте http://localhost:5678 и войдите с учетными данными из `CREDENTIALS.txt`.

### 2. Импорт AML_CHECK workflow

1. Нажмите **Settings** → **Import from File**
2. Выберите файл `workflows/AML_CHECK_example.json`
3. Нажмите **Import**
4. Активируйте workflow (переключатель в правом верхнем углу)

### 3. Настройка credentials

1. Откройте импортированный workflow
2. Для каждого узла PostgreSQL:
   - Нажмите **Credentials** → **Create New**
   - Заполните данные из `.env`:
     ```
     Host: postgres
     Port: 5432
     Database: aml_platform_prod
     User: aml_admin
     Password: <из .env>
     ```
3. Сохраните workflow

### 4. Тест workflow

```bash
# Отправка тестового запроса
curl -X POST http://localhost:5678/webhook/aml-check \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test_001",
    "wallet_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
    "amount": 100.50,
    "currency": "USDT",
    "network": "ethereum"
  }'
```

Ожидаемый ответ:
```json
{
  "transaction_id": "test_001",
  "risk_score": 15,
  "risk_level": "VERY_LOW",
  "decision": "APPROVE",
  "explanation": [...],
  "processing_time_ms": 324
}
```

---

## 📊 Настройка мониторинга

### 1. Вход в Grafana

Откройте http://localhost:3000 и войдите с учетными данными из `CREDENTIALS.txt`.

### 2. Проверка Datasources

1. Перейдите в **Configuration** → **Data sources**
2. Должны быть настроены:
   - Prometheus (default)
   - PostgreSQL-AML
   - Alertmanager

### 3. Импорт дашбордов

Доступны готовые дашборды в директории `config/grafana/dashboards/`.

**Альтернатива:** Использовать официальные дашборды:

1. Перейдите в **Dashboards** → **Import**
2. Введите ID дашборда:
   - PostgreSQL: **9628**
   - Redis: **11835**
   - Docker: **893**
3. Нажмите **Load** и **Import**

### 4. Настройка алертов

Алерты уже настроены в Prometheus. Проверка:

```bash
# Открыть Prometheus
open http://localhost:9090/alerts

# Должны быть загружены все правила из config/prometheus/alerts/
```

---

## 🏭 Production настройки

### Checklist перед запуском в production

- [ ] SSL сертификаты настроены
- [ ] Firewall настроен (только 22, 80, 443)
- [ ] Все пароли изменены на сложные
- [ ] Telegram/Email алерты настроены
- [ ] Бэкапы настроены (cron)
- [ ] Мониторинг работает
- [ ] API тесты проходят
- [ ] Логи ротируются
- [ ] Retention policy настроена
- [ ] Документация обновлена

### Настройка автоматических бэкапов

```bash
# Добавить в crontab
crontab -e

# Добавить строку (бэкап каждый день в 02:00)
0 2 * * * /opt/aml-platform/scripts/backup.sh >> /var/log/aml-backup.log 2>&1
```

### Настройка логротации

```bash
# Создать конфигурацию logrotate
sudo nano /etc/logrotate.d/aml-platform

# Добавить
/opt/aml-platform/logs/*.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    create 0640 amluser amluser
}
```

### Мониторинг доступности

```bash
# Добавить в crontab проверку каждые 5 минут
*/5 * * * * /opt/aml-platform/scripts/monitor.sh --json > /dev/null || echo "AML Platform DOWN" | mail -s "ALERT" admin@yourdomain.com
```

---

## 🔧 Troubleshooting

### Проблема: Контейнер не запускается

```bash
# Проверить логи
docker logs aml-<service>

# Пересоздать контейнер
docker compose up -d --force-recreate <service>

# Проверить ресурсы
docker stats
```

### Проблема: n8n не отвечает

```bash
# Проверить статус
docker ps | grep n8n

# Проверить логи
docker logs aml-n8n --tail 100

# Перезапустить
docker compose restart n8n

# Проверить подключение к БД
docker exec aml-postgres pg_isready
```

### Проблема: PostgreSQL медленно работает

```bash
# Проверить активные соединения
docker exec aml-postgres psql -U aml_admin -d aml_platform_prod -c \
  "SELECT count(*) FROM pg_stat_activity;"

# Проверить slow queries
docker exec aml-postgres psql -U aml_admin -d aml_platform_prod -c \
  "SELECT pid, now() - pg_stat_activity.query_start AS duration, query 
   FROM pg_stat_activity 
   WHERE (now() - pg_stat_activity.query_start) > interval '5 minutes';"

# Оптимизировать (см. config/postgres/postgresql.conf)
```

### Проблема: Нет свободного места

```bash
# Проверить использование диска
df -h

# Очистить старые Docker образы
docker system prune -a --volumes

# Очистить старые бэкапы
find /opt/aml-platform/backups -mtime +90 -delete

# Очистить логи
find /opt/aml-platform/logs -name "*.log" -mtime +30 -delete
```

### Проблема: SSL сертификат не обновляется

```bash
# Проверить логи Traefik
docker logs aml-traefik | grep acme

# Удалить старый сертификат
rm /opt/aml-platform/data/traefik/acme.json

# Перезапустить Traefik
docker compose restart traefik
```

---

## 📚 Дополнительные ресурсы

- [Официальная документация n8n](https://docs.n8n.io/)
- [PostgreSQL Performance Tuning](https://wiki.postgresql.org/wiki/Performance_Optimization)
- [Prometheus Best Practices](https://prometheus.io/docs/practices/)
- [Traefik Documentation](https://doc.traefik.io/traefik/)

---

## 🆘 Поддержка

Если возникли проблемы:

1. Проверьте [FAQ](docs/FAQ.md)
2. Изучите логи: `docker compose logs -f`
3. Запустите диагностику: `./scripts/monitor.sh`
4. Создайте issue в репозитории
5. Свяжитесь с поддержкой: support@aml-platform.com

---

**🎉 Поздравляем! AML Risk Platform успешно установлена!**

Следующие шаги:
1. Настройте интеграцию с вашим P2P ботом
2. Импортируйте актуальные blacklist списки
3. Настройте правила AML под ваши требования
4. Обучите команду работе с платформой
5. Настройте регулярные проверки compliance

**Успешной работы! 🚀**
