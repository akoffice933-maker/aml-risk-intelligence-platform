# 🔧 AML Platform - Готовые Команды для Проверки

## 📋 Быстрая Проверка Компонентов

### 1️⃣ Проверка Docker контейнеров

```bash
# Статус всех сервисов
docker-compose ps

# Ожидаемый вывод:
# NAME              STATUS              PORTS
# aml-postgres      Up (healthy)        5432
# aml-redis         Up (healthy)        6379
# aml-n8n           Up                  5678
# aml-traefik       Up                  80, 443
# aml-prometheus    Up                  9090
# aml-grafana       Up                  3000
# aml-alertmanager  Up                  9093
```

### 2️⃣ Проверка PostgreSQL WORM таблиц

```bash
# Подключиться к БД
docker exec -it aml-postgres psql -U aml_admin -d aml_platform_prod

# Проверить, что WORM таблица создана
\dt aml.transaction_log

# Проверить структуру (WORM поля)
\d aml.transaction_log

# Выход
\q
```

**Ожидаемый вывод:**
```
                           Table "aml.transaction_log"
     Column      |              Type              | Collation | Nullable | Default
-----------------+--------------------------------+-----------+----------+---------
 id              | bigint                         |           | not null | nextval
 uuid            | uuid                           |           | not null | uuid_generate_v4()
 transaction_id  | character varying(255)         |           | not null |
 record_hash     | character varying(64)          |           | not null |
 previous_record_| character varying(64)          |           |          |
 retention_until | timestamp with time zone       |           |          | ...
 is_deleted      | boolean                        |           |          | false
 deletion_reason | text                           |           |          |
```

### 3️⃣ Проверка Redis

```bash
# Подключиться к Redis
docker exec -it aml-redis redis-cli -a $(grep REDIS_PASSWORD .env | cut -d= -f2)

# Проверить конфигурацию
CONFIG GET maxmemory
CONFIG GET maxmemory-policy

# Ожидаемый вывод:
# 1) "maxmemory"
# 2) "1073741824"        (1GB в байтах)
# 1) "maxmemory-policy"
# 2) "allkeys-lru"
```

### 4️⃣ Проверка n8n Workflows

```bash
# Проверить, что n8n запущен
docker logs aml-n8n | tail -20

# Ожидаемо видеть:
# ... n8n version X.X.X
# ... Server started. Press Ctrl+C to stop
# ... Editor base URL: http://localhost:5678
```

### 5️⃣ Проверка TronGrid Интеграции

```bash
# Проверить API ключ в логах
docker logs aml-n8n | grep -i trongrid

# Тест TronGrid API (если есть API key)
curl -X GET "https://api.trongrid.io/v1/accounts/TrWBaWolf7X7K6VYCU5PAoLBwusvzjYbW6/transactions/trc20" \
  -H "TRON-PRO-API-KEY: $(grep TRONGRID_API_KEY .env | cut -d= -f2)" | jq .
```

### 6️⃣ Проверка ChainAbuse API

```bash
# Проверить API ключ
grep CHAINABUSE_API_KEY .env

# Если ключ есть, тест:
API_KEY=$(grep CHAINABUSE_API_KEY .env | cut -d= -f2)
curl -X GET "https://api.chainabuse.com/v0/search?q=0x1234567890123456789012345678901234567890" \
  -H "Authorization: Bearer $API_KEY" | jq .
```

---

## 🧪 Тестирование Workflows

### Способ 1: Через n8n UI

```
1. Откройте http://localhost:5678
2. Перейдите на "Workflows"
3. Выберите "AML_CHECK_FULL"
4. Нажмите "Test workflow"
5. Введите пример данных:

{
  "transaction_id": "test-tx-001",
  "wallet_address": "0x1234567890123456789012345678901234567890",
  "amount": 1000,
  "currency": "USDT",
  "network": "ethereum"
}

6. Жмите "Execute"
7. Должен вернуться риск-скор (0-100)
```

### Способ 2: Через API (webhook)

```bash
# Получить webhook URL из n8n
curl -X POST http://localhost:5678/webhook/aml-check \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test-tx-002",
    "wallet_address": "0x" + hex(random(10^40)),
    "amount": 5000,
    "currency": "USDT",
    "network": "tron"
  }' | jq .
```

### Способ 3: Прямое тестирование БД

```bash
# Проверить, что данные пишутся в WORM таблицу
docker exec -it aml-postgres psql -U aml_admin -d aml_platform_prod << EOF
SELECT COUNT(*) as transaction_count FROM aml.transaction_log;

-- Последние 5 проверок
SELECT 
  transaction_id,
  aml_risk_score,
  aml_risk_level,
  created_at
FROM aml.transaction_log
ORDER BY created_at DESC
LIMIT 5;
EOF
```

---

## ⚙️ Настройка Telegram Алертов

### Шаг 1: Создать Telegram Bot

```bash
# 1. Откройте Telegram и найдите @BotFather
# 2. Отправьте /newbot
# 3. Введите имя: AML Risk Platform Bot
# 4. Введите username: aml_risk_platform_bot

# Получите токен в формате:
# 123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567

# Сохраните в .env:
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567
```

### Шаг 2: Получить Chat ID

```bash
# 1. Найдите в Telegram @userinfobot
# 2. Отправьте ему любое сообщение
# 3. Получите Chat ID (например: 123456789)

# Сохраните в .env:
TELEGRAM_ALERTS_CHAT_ID=123456789
```

### Шаг 3: Тест бота

```bash
# Тестовое сообщение
BOT_TOKEN=$(grep TELEGRAM_BOT_TOKEN .env | cut -d= -f2)
CHAT_ID=$(grep TELEGRAM_ALERTS_CHAT_ID .env | cut -d= -f2)

curl -X POST "https://api.telegram.org/bot${BOT_TOKEN}/sendMessage" \
  -d "chat_id=${CHAT_ID}" \
  -d "text=✅ AML Platform готов к работе!"
```

**Ожидаемый результат:** Получите сообщение в Telegram

---

## 📊 Мониторинг Системы

### Prometheus metrics

```bash
# Открыть Prometheus
http://localhost:9090

# Полезные queries:
# CPU usage
node_cpu_seconds_total
rate(container_cpu_usage_seconds_total[5m])

# Memory usage
node_memory_MemAvailable_bytes
container_memory_usage_bytes

# PostgreSQL connections
pg_stat_activity_count

# n8n workflow executions
n8n_workflow_execution_duration_seconds
```

### Grafana dashboards

```bash
# Открыть Grafana
http://localhost:3000

# Логин
Username: admin
Password: admin (или из CREDENTIALS.txt)

# Доступные dashboards:
- AML Platform Overview
- Transaction Analysis
- Risk Assessment Trends
- System Health
- Database Performance
```

### Loki логи

```bash
# Просмотр логов в Grafana
- Откройте http://localhost:3000
- Перейдите на Explore
- Выберите Loki data source
- Запрос:
{job="aml-platform"} | json | aml_risk_score > 80
```

---

## 🔍 Диагностика Проблем

### Если PostgreSQL не содает

```bash
# Проверить логи
docker logs aml-postgres | tail -100

# Проверить конфигурацию
docker exec aml-postgres cat /etc/postgresql/postgresql.conf | grep -i "max_connections"

# Проверить диск
docker exec aml-postgres df -h

# Перезагрузить
docker-compose restart postgres
```

### Если n8n workflows не работают

```bash
# Проверить credentials
curl -H "X-N8N-API-KEY: $N8N_API_KEY" \
  http://localhost:5678/api/v1/credentials

# Проверить executions
curl http://localhost:5678/rest/executions | jq '.data[] | {id, status, error}'

# Очистить старые выполнения
docker exec aml-n8n n8n prune:executions --keep="100" --deleteExecutionsByStatus="failed"
```

### Если Redis выступает лимит памяти

```bash
# Проверить использованию память
docker exec aml-redis redis-cli -a $REDIS_PASSWORD info memory

# Очистить кэш
docker exec aml-redis redis-cli -a $REDIS_PASSWORD FLUSHDB

# Увеличить лимит в .env
# Отредактируйте: REDIS_MAX_MEMORY=2gb
docker-compose restart redis
```

---

## 📈 Нагрузочное Тестирование

### Тест 1: Высокая нагрузка на TronGrid API

```bash
#!/bin/bash
# test-trongrid-load.sh

# 100 запросов к разным адресам
for i in {1..100}; do
  ADDR="0x$(printf '%040x' $RANDOM)"
  curl -s "https://api.trongrid.io/v1/accounts/${ADDR}/transactions/trc20" \
    -H "TRON-PRO-API-KEY: $TRONGRID_API_KEY" \
    -o /dev/null &
done

wait
echo "✅ 100 параллельных запросов завершены"
```

### Тест 2: Load test workflow через n8n

```bash
#!/bin/bash
# test-workflow-load.sh

for i in {1..50}; do
  curl -X POST http://localhost:5678/webhook/aml-check \
    -H "Content-Type: application/json" \
    -d "{
      \"transaction_id\": \"test-$(date +%s%N)\",
      \"wallet_address\": \"0x$(head -c 32 /dev/urandom | xxd -p)\",
      \"amount\": $((RANDOM % 10000 + 100)),
      \"currency\": \"USDT\",
      \"network\": \"ethereum\"
    }" \
    -o /dev/null &
done

wait
echo "✅ 50 параллельных workflow запусков завершены"

# Проверить результаты
docker exec -it aml-postgres psql -U aml_admin -d aml_platform_prod -c \
  "SELECT COUNT(*) FROM aml.transaction_log WHERE created_at > NOW() - INTERVAL '1 minute';"
```

---

## 🚀 Оптимизация для Production

### 1. PostgreSQL Optimization

```bash
# Увеличить работоспособность для OLTP
docker exec aml-postgres psql -U aml_admin -d aml_platform_prod << EOF
ALTER SYSTEM SET shared_buffers = '4GB';
ALTER SYSTEM SET effective_cache_size = '12GB';
ALTER SYSTEM SET work_mem = '20MB';
ALTER SYSTEM SET maintenance_work_mem = '1GB';
ALTER SYSTEM SET random_page_cost = 1.1;
EOF

# Перезагрузить PostgreSQL
docker-compose restart postgres
```

### 2. Redis Optimization для High Volume

```bash
# Если система обрабатывает > 1000 TPS
# Отредактируйте docker-compose.yml:

redis:
  command: >
    redis-server
    --maxmemory 4gb
    --maxmemory-policy allkeys-lfu  # Вместо lru - более умное вытеснение
    --tcp-backlog 8192
    --tcp-keepalive 60
```

### 3. n8n Performance

```bash
# Отредактируйте .env:
N8N_EXECUTIONS_DATA_PRUNE_MAX_AGE=168  # 7 дней
N8N_EXECUTIONS_DATA_PRUNE_MAX_COUNT=10000

# Используйте ExternalStore вместо встроенной БД для больших объемов
N8N_EXECUTION_MODE=queue  # Очередь вместо сразу
```

---

## 📋 Чек-лист перед Production

- [ ] Telegram Bot настроен и работает
- [ ] Все 6 workflows импортированы в n8n
- [ ] Credentials для PostgreSQL проверены
- [ ] Credentials для Telegram проверены
- [ ] TronGrid API ключ действительный
- [ ] ChainAbuse API ключ действительный
- [ ] Scorechain API ключ действительный
- [ ] Redis maxmemory установлено правильно
- [ ] PostgreSQL WORM таблица содержит записи
- [ ] Backup стратегия настроена
- [ ] SSL сертификаты валидны
- [ ] Firewall правила настроены
- [ ] Мониторинг (Prometheus/Grafana) работает
- [ ] Логирование (Loki) собирает логи
- [ ] Алерты в AlertManager настроены

---

**Создано:** February 4, 2026
**Версия:** 3.0.0
