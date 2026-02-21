# ⚡ Быстрая настройка приоритетов USDT TRC-20

## 🎯 Что это?

Специальные **усиленные проверки для USDT TRC-20** с приоритетами, учитывающими особенности сети Tron.

**Зачем?** TRC-20 - самая популярная сеть для мошенников из-за низких комиссий и высокой скорости.

---

## 🚀 Быстрая установка (10 минут)

### Шаг 1: Импортируйте улучшенный workflow

1. Откройте n8n: http://localhost:5678
2. **Workflows** → **"+"** → **"⋮"** → **Import from File**
3. Выберите: `workflows/AML_CHECK_TRC20_enhanced.json`
4. **Import**

### Шаг 2: Настройте credentials

Используйте уже созданные credentials:
- **PostgreSQL-AML** - для всех PostgreSQL узлов
- **Telegram Bot** - для алертов

### Шаг 3: Активируйте workflow

- Название: `AML Transaction Check (TRC-20 Enhanced)`
- **Save**
- **Active** → ON

### Шаг 4: Добавьте настройки в .env

```bash
nano .env

# Добавьте в конец файла:
# ========== TRC-20 SPECIFIC ==========
TRC20_VELOCITY_HOUR_LIMIT=20
TRC20_VELOCITY_DAY_LIMIT=100
TRC20_HIGH_AMOUNT=5000
TRC20_NEW_WALLET_DAYS=7

# TronGrid API (опционально)
TRONGRID_API_KEY=
TRONGRID_API_URL=https://api.trongrid.io
```

Сохраните и перезапустите:
```bash
docker-compose restart n8n
```

---

## ✅ Тест системы

### Тест 1: Нормальная транзакция TRC-20

```bash
curl -X POST http://localhost:5678/webhook/aml-check \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test_trc20_001",
    "wallet_address": "TYASr5UV6HEcXatwdFQfmLVUqQQQMUxHLS",
    "amount": 150.00,
    "currency": "USDT",
    "network": "TRC-20"
  }'
```

**Ожидаемый ответ:**
```json
{
  "decision": "APPROVE",
  "risk_score": 10,
  "risk_level": "VERY_LOW",
  "check_mode": "TRC20_ENHANCED"
}
```

### Тест 2: Подозрительная транзакция (ровная сумма)

```bash
curl -X POST http://localhost:5678/webhook/aml-check \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test_trc20_002",
    "wallet_address": "TNewWalletXXXXXXXXXXXXXXXXXXXXXXXX",
    "amount": 5000.00,
    "currency": "USDT",
    "network": "TRC-20"
  }'
```

**Ожидаемый ответ:**
```json
{
  "decision": "MANUAL_REVIEW",
  "risk_score": 75,
  "explanation": [
    "🔍 TRC-20 Enhanced Checks Applied",
    "⚠️ SUSPICIOUS ROUND AMOUNT: $5,000",
    "⚠️ NEW WALLET + HIGH AMOUNT"
  ]
}
```

✅ Если получили такие ответы - система работает правильно!

---

## 📊 Приоритеты (кратко)

### 🔴 P1: AUTO BLOCK (Risk +100)
- OFAC/Sanctions
- Known scam addresses
- Exchange blacklist
- Stolen funds

### 🟠 P2: MANUAL REVIEW (Risk +40-70)
- Velocity >20/h or >100/день
- Round amounts >$5k
- New wallet + >$3k
- Mixer connections

### 🟡 P3: FLAG & MONITOR (Risk +20-35)
- Volume >$50k/день
- Smurfing (>20 малых tx)
- Fresh wallet <7 дней

**Полные детали:** [docs/USDT_TRC20_PRIORITY.md](docs/USDT_TRC20_PRIORITY.md)

---

## 🎯 Что изменилось?

### Для USDT TRC-20 теперь:

| Параметр | Было (Standard) | Стало (TRC-20) |
|----------|-----------------|----------------|
| **Velocity/час** | 50 tx | 20 tx ⬇️ |
| **Velocity/день** | 200 tx | 100 tx ⬇️ |
| **High Amount** | $10k | $5k ⬇️ |
| **New Wallet Threshold** | $5k | $3k ⬇️ |
| **Risk Multiplier** | 1.0x | 1.5x ⬆️ |

**Итог:** Проверки в 1.5 раза строже для TRC-20!

---

## 🔧 Настройка под себя

### Если хотите еще строже:

```bash
# В .env измените на:
TRC20_VELOCITY_HOUR_LIMIT=15    # было 20
TRC20_VELOCITY_DAY_LIMIT=80     # было 100
TRC20_HIGH_AMOUNT=3000          # было 5000
```

### Если хотите мягче (больше конверсия):

```bash
TRC20_VELOCITY_HOUR_LIMIT=30    # было 20
TRC20_VELOCITY_DAY_LIMIT=150    # было 100
TRC20_HIGH_AMOUNT=7000          # было 5000
```

---

## 📈 Мониторинг

### Проверка статистики TRC-20:

```sql
-- В PostgreSQL
SELECT 
  network,
  COUNT(*) as total,
  COUNT(*) FILTER (WHERE decision = 'BLOCK') as blocked,
  COUNT(*) FILTER (WHERE decision = 'MANUAL_REVIEW') as manual,
  ROUND(AVG(risk_score), 2) as avg_risk
FROM aml.transaction_log
WHERE created_at > NOW() - INTERVAL '24 hours'
  AND network = 'TRC-20'
GROUP BY network;
```

### Топ заблокированных адресов:

```sql
SELECT 
  from_address,
  COUNT(*) as block_count,
  MAX(risk_score) as max_risk,
  array_agg(DISTINCT unnest(aml_triggered_rules)) as rules
FROM aml.transaction_log
WHERE network = 'TRC-20'
  AND decision = 'BLOCK'
  AND created_at > NOW() - INTERVAL '7 days'
GROUP BY from_address
ORDER BY block_count DESC
LIMIT 10;
```

---

## 🆘 Troubleshooting

### Проблема: Слишком много блокировок

**Решение:** Увеличьте пороги в .env:
```bash
TRC20_VELOCITY_HOUR_LIMIT=25
TRC20_HIGH_AMOUNT=7000
```

### Проблема: Пропускает мошенников

**Решение:** Ужесточите проверки:
```bash
TRC20_VELOCITY_HOUR_LIMIT=15
TRC20_VELOCITY_DAY_LIMIT=70
TRC20_HIGH_AMOUNT=3000
```

### Проблема: Workflow не работает

**Проверьте:**
1. Credentials настроены
2. Workflow активирован (синий переключатель)
3. В запросе указан `"network": "TRC-20"`
4. PostgreSQL доступен: `docker ps | grep postgres`

---

## 📚 Дополнительная информация

**Полная документация:**
- [docs/USDT_TRC20_PRIORITY.md](docs/USDT_TRC20_PRIORITY.md) - все приоритеты
- [docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md) - импорт workflows
- [docs/NEXT_STEPS.md](docs/NEXT_STEPS.md) - интеграция

**Интеграция с ботом:**
```python
# Python пример
response = requests.post(
    "http://localhost:5678/webhook/aml-check",
    json={
        "transaction_id": tx_id,
        "wallet_address": wallet,
        "amount": amount,
        "currency": "USDT",
        "network": "TRC-20"  # <-- Важно указать!
    }
)

if response.json()['decision'] == 'BLOCK':
    reject_transaction()
```

---

## ✅ Checklist

После настройки у вас должно быть:

- [x] Workflow `AML_CHECK_TRC20_enhanced` импортирован
- [x] Credentials настроены (PostgreSQL, Telegram)
- [x] Workflow активирован
- [x] TRC-20 переменные добавлены в .env
- [x] n8n перезапущен
- [x] Тесты прошли успешно
- [x] В Telegram приходят алерты о high-risk TRC-20

---

## 🎉 Готово!

**Ваша система теперь специально защищена от мошенничества с USDT TRC-20!**

Система автоматически определит TRC-20 транзакции и применит усиленные проверки.

---

**Вопросы?** См. [docs/USDT_TRC20_PRIORITY.md](docs/USDT_TRC20_PRIORITY.md)

*AML Risk Intelligence Platform - TRC-20 Enhanced Edition*
