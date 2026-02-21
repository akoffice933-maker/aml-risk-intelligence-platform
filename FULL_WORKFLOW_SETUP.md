# 🚀 Полный Workflow: Darknet + Exchange Freeze Risk

## ✅ Готовый workflow со ВСЕМИ функциями!

---

## 📦 Что включено:

✅ **Darknet Detection** - проверка связей с даркнетом  
✅ **TRC-20 Enhanced** - усиленные проверки для USDT TRC-20  
✅ **Exchange Freeze Risk** - предупреждения о блокировке на биржах ⭐ НОВОЕ!  
✅ **Critical Alerts** - уведомления в Telegram  
✅ **WORM Logging** - сохранение всех данных  

---

## 🚀 Быстрая установка (5 минут)

### Шаг 1: Создайте таблицы БД (если еще не сделали)

```bash
cd /opt/aml-platform

# Darknet tables
docker exec -i aml-postgres psql -U aml_admin -d aml_platform_prod < scripts/create-darknet-tables.sql

# Exchange Freeze tables
docker exec -i aml-postgres psql -U aml_admin -d aml_platform_prod < scripts/create-exchange-freeze-tables.sql
```

**Проверка:**
```bash
docker exec -it aml-postgres psql -U aml_admin -d aml_platform_prod

# В psql:
\dt aml.darknet*
\dt aml.exchange*

# Должны быть:
# - darknet_addresses
# - darknet_connections
# - mixer_services
# - exchange_freeze_thresholds

\q
```

✅ **Таблицы готовы!**

---

### Шаг 2: Импортируйте workflow в n8n (2 минуты)

1. **Откройте n8n**: http://localhost:5678

2. **Workflows** → **"+"** → **"⋮"** → **Import from File**

3. **Выберите файл**: `workflows/AML_CHECK_FULL.json`

4. **Import**

5. **Настройте credentials:**
   - Все PostgreSQL узлы → **PostgreSQL-AML**
   - Узел "Send Critical Alert" → **Telegram Bot**

6. **Save** и **Active** → ON

✅ **Workflow импортирован!**

---

### Шаг 3: Тестирование (3 минуты)

#### Тест 1: Clean address (должен показать SAFE)

```bash
curl -X POST http://localhost:5678/webhook-test/aml-check \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test_full_001",
    "wallet_address": "TYASr5UV6HEcXatwdFQfmLVUqQQQMUxHLS",
    "amount": 500.00,
    "currency": "USDT",
    "network": "TRC-20"
  }'
```

**Ожидается:**
```json
{
  "risk_score": 5,
  "decision": "APPROVE",
  "exchange_freeze_risk": {
    "warning_level": "NONE",
    "warning_message": "✅ БЕЗОПАСНО для вывода на биржи...",
    "safe_exchanges": ["Все биржи"]
  }
}
```

---

#### Тест 2: Mixer address (HIGH RISK)

```bash
curl -X POST http://localhost:5678/webhook-test/aml-check \
  -d '{
    "transaction_id": "test_full_002",
    "wallet_address": "0xSomeMixerAddress",
    "amount": 5000.00,
    "currency": "ETH",
    "network": "ethereum"
  }'
```

**Ожидается:**
```json
{
  "risk_score": 70,
  "decision": "MANUAL_REVIEW",
  "exchange_freeze_risk": {
    "warning_level": "HIGH",
    "warning_message": "⚠️ ВЫСОКИЙ РИСК блокировки...",
    "by_tier": {
      "tier1_strict": [
        {"exchange": "Coinbase", "probability": 85},
        {"exchange": "Kraken", "probability": 75}
      ]
    },
    "safe_exchanges": ["KuCoin", "MEXC", "HTX"]
  }
}
```

---

#### Тест 3: OFAC address (CRITICAL - 100% block)

```bash
curl -X POST http://localhost:5678/webhook-test/aml-check \
  -d '{
    "transaction_id": "test_full_003",
    "wallet_address": "0x722122dF12D4e14e13Ac3b6895a86e84145b6967",
    "amount": 1000.00,
    "currency": "ETH"
  }'
```

**Ожидается:**
```json
{
  "risk_score": 100,
  "decision": "BLOCK",
  "darknet_flag": true,
  "exchange_freeze_risk": {
    "warning_level": "CRITICAL",
    "average_freeze_probability": 100,
    "warning_message": "⛔ Блокировка на ВСЕХ биржах: 100%"
  }
}
```

**+ Telegram alert должен прийти!**

✅ **Все работает!**

---

## 📊 Что показывает полный response:

```json
{
  // Базовая информация
  "transaction_id": "tx_123",
  "wallet_address": "0x...",
  "amount": 1000,
  "currency": "USDT",
  "network": "TRC-20",
  
  // AML Risk Score
  "risk_score": 45,
  "risk_level": "MEDIUM",
  "decision": "FLAG",
  
  // Объяснения
  "explanation": [
    "Risk Level: MEDIUM",
    "Risk Score: 45/100",
    "⚠️ High velocity: 35 tx/h"
  ],
  
  "triggered_rules": [
    "VELOCITY_HIGH",
    "TRC20_VELOCITY_EXTREME"
  ],
  
  // Darknet info
  "darknet_flag": false,
  "darknet_category": null,
  
  // ⭐ НОВОЕ: Exchange Freeze Risk
  "exchange_freeze_risk": {
    "average_freeze_probability": 35.5,
    "warning_level": "MEDIUM",
    "warning_message": "⚠️ УМЕРЕННЫЙ РИСК блокировки\n\nВероятность:\n- Coinbase: 45%\n- Binance: 25%\n- KuCoin: 5%\n\n✅ Безопасные биржи: KuCoin, MEXC, HTX",
    
    "by_tier": {
      "tier1_strict": [
        {"exchange": "Coinbase", "probability": 45, "recommendation": "🟡 Умеренный риск"},
        {"exchange": "Kraken", "probability": 32, "recommendation": "🟡 Умеренный риск"}
      ],
      "tier2_moderate": [
        {"exchange": "Binance", "probability": 25, "recommendation": "ℹ️ Возможна проверка"},
        {"exchange": "OKX", "probability": 15, "recommendation": "ℹ️ Возможна проверка"}
      ],
      "tier3_liberal": [
        {"exchange": "KuCoin", "probability": 5, "recommendation": "✅ Безопасно"},
        {"exchange": "MEXC", "probability": 3, "recommendation": "✅ Безопасно"}
      ]
    },
    
    "safe_exchanges": ["KuCoin", "MEXC", "HTX", "BingX", "Bitget"],
    "high_risk_exchanges": []
  },
  
  "avg_freeze_probability": 35.5,
  "freeze_warning_level": "MEDIUM",
  
  // Timing
  "processing_time_ms": 324,
  "timestamp": "2026-01-24T12:00:00Z"
}
```

---

## 📱 Telegram Alert (пример CRITICAL):

```
🚨 CRITICAL AML ALERT

Type: ⛔ EXCHANGE FREEZE
Transaction: tx_123
Address: 0x7221...
Network: ethereum
Amount: $5000

Risk Score: 85/100
Decision: BLOCK

Triggered Rules:
- MIXER_INTERACTION
- VELOCITY_HIGH
- HIGH_AMOUNT

━━━━━━━━━━━━━━━━━━━

⚠️ ПРЕДУПРЕЖДЕНИЕ О БИРЖАХ:

⚠️ ВЫСОКИЙ РИСК блокировки!

Tier 1 (строгие):
- Coinbase: 90%
- Kraken: 85%
- Gemini: 87%

✅ Безопасные биржи: KuCoin, MEXC

━━━━━━━━━━━━━━━━━━━
```

---

## 🎯 Архитектура workflow:

```
Webhook
  ↓
Validate Input
  ↓
[Параллельные проверки:]
  - Check Darknet Direct
  - Check Blacklist
  - Check Indirect Connections
  - Velocity Check
  - Wallet Profile
  ↓
Calculate Risk Score
  ↓
Get Exchange Freeze Risk (PostgreSQL)
  ↓
Process Exchange Risk (JavaScript)
  ↓
Save to WORM (PostgreSQL)
  ↓
Send Response
  ↓
Is Critical Risk? (IF)
  ↓
Send Critical Alert (Telegram)
```

---

## ✅ Checklist

После импорта:

- [x] Таблицы `darknet_addresses` созданы
- [x] Таблицы `exchange_freeze_thresholds` созданы
- [x] Workflow `AML_CHECK_FULL` импортирован
- [x] PostgreSQL credentials настроены
- [x] Telegram credentials настроены
- [x] Workflow активирован
- [x] Тест 1 (clean) прошел
- [x] Тест 2 (mixer) прошел
- [x] Тест 3 (OFAC) прошел
- [x] Telegram alert получен

---

## 🔄 Обновление с предыдущего workflow

Если у вас уже есть `AML_CHECK_with_darknet`:

**Вариант 1: Замените полностью**
- Деактивируйте старый workflow
- Импортируйте `AML_CHECK_FULL.json`
- Удалите старый

**Вариант 2: Используйте оба**
- Старый: `/webhook/aml-check`
- Новый: `/webhook-test/aml-check`
- Протестируйте новый
- Когда готово - переключите

---

## 📊 Мониторинг

### Grafana queries:

```sql
-- Распределение Exchange Freeze warnings
SELECT 
  freeze_warning_level,
  COUNT(*) as count,
  AVG(avg_freeze_probability) as avg_prob
FROM aml.transaction_log
WHERE created_at > NOW() - INTERVAL '7 days'
  AND freeze_warning_level IS NOT NULL
GROUP BY freeze_warning_level
ORDER BY 
  CASE freeze_warning_level
    WHEN 'CRITICAL' THEN 1
    WHEN 'HIGH' THEN 2
    WHEN 'MEDIUM' THEN 3
    ELSE 4
  END;

-- Топ опасных адресов для бирж
SELECT 
  from_address,
  AVG(avg_freeze_probability) as avg_freeze,
  MAX(freeze_warning_level) as max_warning,
  COUNT(*) as check_count
FROM aml.transaction_log
WHERE created_at > NOW() - INTERVAL '30 days'
  AND avg_freeze_probability > 50
GROUP BY from_address
ORDER BY avg_freeze DESC
LIMIT 20;
```

---

## 🆘 Troubleshooting

### Проблема: Exchange freeze risk = null

**Решение:**
```sql
-- Проверьте что таблица есть
SELECT COUNT(*) FROM aml.exchange_freeze_thresholds;

-- Должно быть 17 бирж
```

### Проблема: Все вероятности = 0

**Решение:**
```sql
-- Протестируйте функцию напрямую
SELECT * FROM aml.calculate_freeze_probability(45, FALSE, FALSE, FALSE, FALSE);

-- Должны быть probability > 0
```

### Проблема: Telegram alert не приходит

**Решение:**
1. Проверьте credentials Telegram Bot
2. Проверьте условие "Is Critical Risk?"
3. Протестируйте с risk_score = 100

---

## 🎉 Готово!

**У вас теперь ПОЛНАЯ AML система с:**

✅ Darknet Detection (15+ известных адресов)  
✅ TRC-20 Enhanced checks  
✅ Exchange Freeze Risk (17 бирж) ⭐  
✅ Critical Telegram Alerts  
✅ WORM Audit Logging  
✅ Production-Ready  

**Статус:** 🏆 **Enterprise-Grade AML Platform**

---

## 📚 Дополнительная документация:

- [docs/DARKNET_DETECTION.md](docs/DARKNET_DETECTION.md) - Darknet checks
- [docs/EXCHANGE_FREEZE_RISK.md](docs/EXCHANGE_FREEZE_RISK.md) - Exchange freeze
- [docs/USDT_TRC20_PRIORITY.md](docs/USDT_TRC20_PRIORITY.md) - TRC-20 priorities
- [docs/NEXT_STEPS.md](docs/NEXT_STEPS.md) - Интеграция с ботом

---

**🚀 Успехов! Ваша AML система готова к production!**

*AML Risk Intelligence Platform v3.2.0 - Full Edition*
