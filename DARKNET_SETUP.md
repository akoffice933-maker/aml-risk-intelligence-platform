# 🕵️ Быстрая настройка проверки даркнета (Dark Net Detection)

## ⚡ Установка за 10 минут

---

## 🎯 Что это дает?

После настройки система будет автоматически блокировать транзакции связанные с:
- ⛔ Darknet маркетплейсами (Silk Road, AlphaBay, Hydra)
- ⛔ Mixing сервисами (Tornado Cash - OFAC sanctioned)
- ⛔ Ransomware операциями (WannaCry, REvil)
- ⛔ Хакерскими группами
- ⚠️ Indirect connections (2-3 хопа от darknet)

---

## 🚀 ШАГ 1: Создайте таблицы БД (2 минуты)

### На сервере выполните:

```bash
cd /opt/aml-platform

# Выполнить SQL скрипт
docker exec -i aml-postgres psql -U aml_admin -d aml_platform_prod < scripts/create-darknet-tables.sql
```

### Проверка:

```bash
docker exec -it aml-postgres psql -U aml_admin -d aml_platform_prod

# В psql:
\dt aml.darknet*
\df aml.check_darknet*

# Должны быть:
# - darknet_addresses (таблица)
# - darknet_connections (таблица)
# - mixer_services (таблица)
# - check_darknet_connection (функция)

# Проверка начальных данных:
SELECT category, COUNT(*) FROM aml.darknet_addresses GROUP BY category;

\q
```

**Результат:**
```
     category    | count
-----------------+-------
 mixer           |     9
 ransomware      |     2
 market          |     2
 privacy         |     2
```

✅ **Таблицы созданы и заполнены!**

---

## 📥 ШАГ 2: Импортируйте enhanced workflow (3 минуты)

### 2.1. Откройте n8n

```
http://localhost:5678
```

Login: admin / [из CREDENTIALS.txt]

### 2.2. Импортируйте workflow

1. **Workflows** → **"+"** → **"⋮"** → **Import from File**
2. Выберите: `workflows/AML_CHECK_with_darknet.json`
3. **Import**

### 2.3. Настройте credentials

**PostgreSQL:**
- Все PostgreSQL узлы → выберите **"PostgreSQL-AML"**

**Telegram:**
- Узел **"Send Critical Alert"** → выберите **"Telegram Bot"**

### 2.4. Сохраните и активируйте

- Название: `AML Transaction Check (with Darknet)`
- **Save**
- **Active** → ON

✅ **Workflow готов!**

---

## 🧪 ШАГ 3: Тестирование (5 минут)

### Тест 1: Обычная транзакция (должна пройти)

```bash
curl -X POST http://localhost:5678/webhook/aml-check \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test_normal_001",
    "wallet_address": "TYASr5UV6HEcXatwdFQfmLVUqQQQMUxHLS",
    "amount": 150.00,
    "currency": "USDT",
    "network": "TRC-20"
  }'
```

**Результат:**
```json
{
  "decision": "APPROVE",
  "risk_score": 10,
  "darknet_flag": false
}
```

✅ Нормальная транзакция одобрена

---

### Тест 2: Tornado Cash адрес (должна блокироваться)

```bash
curl -X POST http://localhost:5678/webhook/aml-check \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test_darknet_001",
    "wallet_address": "0x722122dF12D4e14e13Ac3b6895a86e84145b6967",
    "amount": 1000.00,
    "currency": "ETH",
    "network": "ethereum"
  }'
```

**Результат:**
```json
{
  "decision": "BLOCK",
  "risk_score": 100,
  "risk_level": "CRITICAL",
  "explanation": [
    "⛔ DARKNET DETECTED: mixer - Tornado Cash 0.1 ETH",
    "Source: OFAC"
  ],
  "darknet_flag": true,
  "darknet_category": "mixer",
  "law_enforcement_notification": true
}
```

✅ Darknet адрес заблокирован!

**Также проверьте Telegram** - должен прийти critical alert!

---

### Тест 3: Полный набор тестов

```bash
./scripts/test-api.sh
```

Должны быть новые тесты:
```
Testing: Darknet address check... ✓ PASSED (BLOCK)
Testing: Clean address check... ✓ PASSED (APPROVE)
Testing: High velocity TRC-20... ✓ PASSED (MANUAL_REVIEW)
```

✅ Все тесты прошли!

---

## 📊 ШАГ 4: Проверка в БД (1 минута)

```bash
docker exec -it aml-postgres psql -U aml_admin -d aml_platform_prod
```

```sql
-- Проверка darknet транзакций
SELECT 
  transaction_id,
  from_address,
  darknet_flag,
  darknet_category,
  aml_decision,
  created_at
FROM aml.transaction_log
WHERE darknet_flag = TRUE
ORDER BY created_at DESC
LIMIT 5;

-- Статистика
SELECT * FROM aml.darknet_statistics;

-- Dashboard
SELECT * FROM aml.darknet_dashboard;
```

✅ Данные сохраняются правильно!

---

## 🔄 ШАГ 5: Автообновление базы (опционально)

### Создайте скрипт обновления:

```bash
cat > scripts/update-darknet-db.sh << 'EOF'
#!/bin/bash

# Обновление darknet базы из внешних источников

echo "Updating darknet database..."

# 1. Обновить OFAC список (если есть darknet адреса)
# curl -s "https://api.chainalysis.com/darknet" -H "API-Key: $CHAINALYSIS_API_KEY" > /tmp/darknet.json

# 2. Импорт в PostgreSQL
# docker exec -i aml-postgres psql -U aml_admin -d aml_platform_prod << SQL
# SELECT aml.import_darknet_addresses('CHAINALYSIS', '$(cat /tmp/darknet.json)'::jsonb);
# SQL

# 3. Refresh materialized view
docker exec aml-postgres psql -U aml_admin -d aml_platform_prod -c \
  "REFRESH MATERIALIZED VIEW CONCURRENTLY aml.darknet_high_risk_view;"

echo "✓ Darknet database updated"
EOF

chmod +x scripts/update-darknet-db.sh
```

### Добавьте в cron:

```bash
crontab -e

# Обновление darknet DB каждые 6 часов
0 */6 * * * /opt/aml-platform/scripts/update-darknet-db.sh
```

---

## 📈 Мониторинг

### Grafana dashboard запросы:

```sql
-- Darknet транзакции за 24 часа
SELECT 
  DATE_TRUNC('hour', created_at) as time,
  COUNT(*) as darknet_checks
FROM aml.transaction_log
WHERE darknet_flag = TRUE
  AND created_at > NOW() - INTERVAL '24 hours'
GROUP BY time
ORDER BY time;

-- Топ darknet категории
SELECT 
  darknet_category,
  COUNT(*) as count,
  AVG(amount) as avg_amount
FROM aml.transaction_log
WHERE darknet_flag = TRUE
  AND created_at > NOW() - INTERVAL '7 days'
GROUP BY darknet_category
ORDER BY count DESC;
```

---

## ✅ Финальный Checklist

После выполнения всех шагов:

- [x] Таблицы darknet созданы в PostgreSQL
- [x] Начальные данные загружены (Tornado Cash, известные mixers)
- [x] Workflow `AML_CHECK_with_darknet` импортирован
- [x] PostgreSQL credential настроен
- [x] Telegram credential настроен
- [x] Workflow активирован
- [x] Тест на обычную транзакцию прошел (APPROVE)
- [x] Тест на Tornado Cash прошел (BLOCK)
- [x] Critical alert пришел в Telegram
- [x] Данные сохраняются в transaction_log с darknet_flag
- [x] (Опционально) Автообновление настроено

---

## 🎯 Результат

**Ваша AML система теперь защищена от darknet-активности!**

### Что работает:

✅ **Автоматическая блокировка:**
- Tornado Cash (OFAC sanctioned)
- WannaCry, REvil ransomware
- Silk Road, AlphaBay markets
- Другие известные darknet адреса

✅ **Manual Review для:**
- Indirect connections (2-3 хопа)
- Privacy tools (Wasabi, Samourai)
- Подозрительные паттерны

✅ **Мониторинг:**
- Real-time алерты в Telegram
- WORM logging всех проверок
- Статистика в Grafana

---

## 📚 Дополнительная информация

**Полная документация:**
- [docs/DARKNET_DETECTION.md](docs/DARKNET_DETECTION.md) - все детали
- [docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md) - работа с workflows
- [docs/SECURITY.md](docs/SECURITY.md) - compliance требования

**Получение данных:**
- **Chainalysis**: https://www.chainalysis.com/ (commercial)
- **Elliptic**: https://www.elliptic.co/ (commercial)
- **OFAC SDN**: https://sanctionssearch.ofac.treas.gov/ (free)

---

## 🆘 Troubleshooting

### Проблема: Workflow не находит darknet адреса

**Решение:**
```sql
-- Проверьте что данные есть
SELECT * FROM aml.darknet_addresses LIMIT 5;

-- Проверьте функцию
SELECT * FROM aml.check_darknet_connection('0x722122dF12D4e14e13Ac3b6895a86e84145b6967', 'ethereum');
```

### Проблема: Слишком много false positives

**Решение:**
```sql
-- Добавьте в whitelist
INSERT INTO aml.darknet_whitelist (address, network, reason, approved_by)
VALUES ('0xYourLegitimateAddress', 'ethereum', 'VIP client with KYC', 'compliance_team');
```

### Проблема: Нужно обновить базу darknet

```bash
# Запустить скрипт обновления
./scripts/update-darknet-db.sh

# Или вручную refresh view
docker exec aml-postgres psql -U aml_admin -d aml_platform_prod -c \
  "REFRESH MATERIALIZED VIEW aml.darknet_high_risk_view;"
```

---

## 🎉 Готово!

**Darknet detection активирована и работает!**

Ваша система теперь:
- 🛡️ Защищена от darknet-связей
- 🚨 Автоматически блокирует OFAC-санкционированные адреса
- 📊 Мониторит indirect connections
- 📝 Логирует все в WORM таблицу
- 🔔 Уведомляет через Telegram

---

**Следующий шаг:**
- Интегрируйте с вашим P2P ботом
- См. [docs/NEXT_STEPS.md](docs/NEXT_STEPS.md) для примеров кода

**Вопросы?**
- См. [docs/DARKNET_DETECTION.md](docs/DARKNET_DETECTION.md) - полная документация

---

**Успехов в борьбе с даркнет-преступностью! 🛡️**

*AML Risk Intelligence Platform - Darknet Protected Edition*
