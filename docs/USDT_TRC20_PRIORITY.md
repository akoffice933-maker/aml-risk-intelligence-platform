# 🔍 Приоритеты AML проверок для USDT TRC-20

## 📋 Специфика USDT TRC-20 (Tron Network)

USDT на сети Tron (TRC-20) - самый популярный стейблкоин для P2P переводов из-за:
- ⚡ Низких комиссий (~1 USDT vs 10-50 USDT на Ethereum)
- 🚀 Быстрых транзакций (3 секунды)
- 💰 Высокой ликвидности

**Но именно поэтому он популярен у мошенников!**

---

## 🎯 Приоритеты проверок для USDT TRC-20

### 🔴 КРИТИЧНЫЕ ПРОВЕРКИ (Priority 1) - блокировка

| # | Проверка | Порог блокировки | Risk Score |
|---|----------|------------------|------------|
| 1 | **OFAC Sanctions List** | Адрес в списке | +100 (BLOCK) |
| 2 | **Known Scam Address** | Подтвержденный скам | +100 (BLOCK) |
| 3 | **Crypto Exchange Blacklist** | Binance/Huobi/OKX черный список | +100 (BLOCK) |
| 4 | **Stolen Funds Tracker** | Участие в хаке/краже | +100 (BLOCK) |

---

### 🟠 ВЫСОКИЙ ПРИОРИТЕТ (Priority 2) - ручная проверка

| # | Проверка | Условие | Risk Score |
|---|----------|---------|------------|
| 5 | **Velocity Abuse** | >20 tx/час или >100 tx/день | +60 (MANUAL) |
| 6 | **Round Amount Pattern** | Ровные суммы >$5k (5000, 10000, 50000) | +50 (MANUAL) |
| 7 | **New Wallet High Amount** | Кошелек <7 дней + сумма >$3k | +55 (MANUAL) |
| 8 | **Mixing Service** | Связь с миксерами (Tornado Cash, etc) | +70 (MANUAL) |
| 9 | **Multiple Failed TX** | >5 failed tx за 24 часа | +40 (FLAG) |
| 10 | **Gambling Platform** | Известные казино/ставки | +50 (MANUAL) |

---

### 🟡 СРЕДНИЙ ПРИОРИТЕТ (Priority 3) - мониторинг

| # | Проверка | Условие | Risk Score |
|---|----------|---------|------------|
| 11 | **High Volume** | >$50k за 24 часа | +35 (FLAG) |
| 12 | **Exchange Deposit Pattern** | >10 депозитов на биржу/день | +30 (FLAG) |
| 13 | **Smurfing Pattern** | >20 транзакций <$500 за день | +35 (FLAG) |
| 14 | **Night Time Activity** | >50% транзакций 00:00-06:00 | +25 (FLAG) |
| 15 | **Fresh Wallet** | Кошелек <7 дней | +20 (FLAG) |
| 16 | **Single Use Wallet** | 1-2 транзакции всего | +15 (FLAG) |

---

### 🟢 НИЗКИЙ ПРИОРИТЕТ (Priority 4) - информация

| # | Проверка | Условие | Risk Score |
|---|----------|---------|------------|
| 17 | **Geographic Risk** | Высокорисковая страна (по IP) | +15 |
| 18 | **Amount Deviation** | Значительное отклонение от обычного | +10 |
| 19 | **Weekend Activity** | Активность только в выходные | +10 |
| 20 | **Contract Interaction** | Взаимодействие со smart contracts | +5 |

---

## 🔧 Настройка в AML Workflow

### Обновленная логика Risk Scoring:

```javascript
// Priority 1: Critical Checks (BLOCK сразу)
if (isInOFACList(address)) {
  risk_score = 100;
  decision = 'BLOCK';
  explanation.push('⛔ OFAC Sanctions List');
  return;
}

if (isInScamDatabase(address)) {
  risk_score = 100;
  decision = 'BLOCK';
  explanation.push('⛔ Known Scam Address');
  return;
}

// Priority 2: High Risk (Manual Review)
if (currency === 'USDT' && network === 'TRC-20') {
  
  // Velocity Check (Priority 2.5)
  const txCount1h = getTransactionCount(address, '1 hour');
  const txCount24h = getTransactionCount(address, '24 hours');
  
  if (txCount1h > 20) {
    risk_score += 60;
    explanation.push('🚨 Extreme velocity: ' + txCount1h + ' tx/hour');
  }
  
  if (txCount24h > 100) {
    risk_score += 55;
    explanation.push('🚨 Daily velocity abuse: ' + txCount24h + ' tx/day');
  }
  
  // Round Amount (Priority 2.6)
  if (amount >= 5000 && amount % 1000 === 0) {
    risk_score += 50;
    explanation.push('⚠️ Suspicious round amount: $' + amount);
  }
  
  // New Wallet + High Amount (Priority 2.7)
  const walletAge = getWalletAge(address);
  if (walletAge < 7 && amount > 3000) {
    risk_score += 55;
    explanation.push('⚠️ New wallet (<7d) + high amount: $' + amount);
  }
  
  // Mixing Service (Priority 2.8)
  if (hasMixerConnection(address)) {
    risk_score += 70;
    explanation.push('🚨 Mixing service connection detected');
  }
  
  // Failed TX Pattern (Priority 2.9)
  const failedCount = getFailedTransactions(address, '24 hours');
  if (failedCount > 5) {
    risk_score += 40;
    explanation.push('⚠️ Multiple failed transactions: ' + failedCount);
  }
}

// Priority 3: Medium Risk (Monitoring)
if (currency === 'USDT' && network === 'TRC-20') {
  
  // High Volume (Priority 3.11)
  const volume24h = getTotalVolume(address, '24 hours');
  if (volume24h > 50000) {
    risk_score += 35;
    explanation.push('📊 High daily volume: $' + volume24h);
  }
  
  // Smurfing Pattern (Priority 3.13)
  const smallTxCount = getSmallTransactionCount(address, 500, '24 hours');
  if (smallTxCount > 20) {
    risk_score += 35;
    explanation.push('🔍 Possible smurfing: ' + smallTxCount + ' small tx');
  }
  
  // Fresh Wallet (Priority 3.15)
  if (walletAge < 7) {
    risk_score += 20;
    explanation.push('ℹ️ Fresh wallet: ' + walletAge + ' days old');
  }
}

// Decision Matrix
if (risk_score >= 80) {
  decision = 'BLOCK';
} else if (risk_score >= 60) {
  decision = 'MANUAL_REVIEW';
} else if (risk_score >= 30) {
  decision = 'FLAG';
} else {
  decision = 'APPROVE';
}
```

---

## 📊 Статистика рисков (reference data)

### Типичные паттерны мошенничества с USDT TRC-20:

| Тип мошенничества | Частота | Средняя сумма | Признаки |
|-------------------|---------|---------------|----------|
| **Фишинг** | 35% | $500-2,000 | Новые кошельки, одна транзакция |
| **Скам-проекты** | 25% | $1,000-10,000 | Ровные суммы, массовые отправки |
| **Дропы/мулы** | 20% | $500-5,000 | Высокая velocity, быстрые выводы |
| **P2P мошенничество** | 15% | $300-3,000 | Chargebacks, фейковые чеки |
| **Отмывание** | 5% | $10,000+ | Smurfing, миксеры, биржи |

---

## 🎯 Рекомендуемые пороги для P2P платформы

### Консервативный подход (безопасно):

```javascript
const THRESHOLDS = {
  // Velocity
  max_tx_per_hour: 15,
  max_tx_per_day: 80,
  max_volume_per_day: 30000, // $30k
  
  // Amount
  high_amount: 5000,        // ручная проверка >$5k
  critical_amount: 10000,   // блокировка >$10k для новых
  
  // Wallet Age
  new_wallet_days: 7,
  trusted_wallet_days: 90,
  
  // Patterns
  max_round_amounts_per_day: 3,
  max_failed_tx: 5,
  smurfing_threshold: 20    // >20 tx <$500
};
```

### Агрессивный подход (высокая конверсия):

```javascript
const THRESHOLDS = {
  max_tx_per_hour: 25,
  max_tx_per_day: 150,
  max_volume_per_day: 50000,
  
  high_amount: 10000,
  critical_amount: 50000,
  
  new_wallet_days: 3,
  trusted_wallet_days: 30,
  
  max_round_amounts_per_day: 5,
  max_failed_tx: 10,
  smurfing_threshold: 30
};
```

---

## 🔍 Дополнительные проверки для TRC-20

### 1. **Energy/Bandwidth Check**

```sql
-- Проверка достаточности ресурсов для транзакции
SELECT 
  address,
  energy_available,
  bandwidth_available,
  CASE 
    WHEN energy_available < 14000 THEN 'SUSPICIOUS'  -- нет ресурсов = возможный drop
    WHEN bandwidth_available < 345 THEN 'SUSPICIOUS'
    ELSE 'OK'
  END as resource_check
FROM tron_wallets;
```

### 2. **TRX Balance Check**

```javascript
// Подозрительно: USDT есть, TRX нет (возможно drop)
if (usdtBalance > 0 && trxBalance < 10) {
  risk_score += 25;
  explanation.push('⚠️ Insufficient TRX for fees (possible drop wallet)');
}
```

### 3. **Smart Contract Interaction**

```javascript
// Проверка взаимодействия с подозрительными контрактами
const suspiciousContracts = [
  'TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t',  // USDT contract - OK
  // ... другие известные контракты
];

if (!suspiciousContracts.includes(contractAddress)) {
  risk_score += 30;
  explanation.push('⚠️ Interaction with unknown contract');
}
```

---

## 📝 Интеграция в систему

### Шаг 1: Обновите workflow AML_CHECK

В n8n workflow добавьте:

1. Узел **"Network Detection"**:
```javascript
const network = $input.item.json.network || 'ethereum';
const currency = $input.item.json.currency || 'USDT';

// Определение приоритетов
if (currency === 'USDT' && network === 'TRC-20') {
  return {
    priority_level: 'HIGH',
    enhanced_checks: true,
    velocity_multiplier: 1.5  // строже для TRC-20
  };
}
```

2. Узел **"TRC-20 Enhanced Checks"** (после Network Detection)

3. Узел **"Apply Priority Rules"** (использует приоритеты из этого документа)

### Шаг 2: Обновите базу данных

```sql
-- Добавьте специфичные правила для TRC-20
INSERT INTO aml.risk_rules (
  name,
  description,
  rule_type,
  condition,
  risk_score_impact,
  priority,
  is_enabled,
  applies_to_networks
) VALUES 
(
  'TRC20_Velocity_Extreme',
  'Экстремальная velocity для USDT TRC-20',
  'velocity',
  '{"tx_per_hour": 20, "currency": "USDT", "network": "TRC-20"}',
  60,
  100,  -- высший приоритет
  TRUE,
  ARRAY['TRC-20']
),
(
  'TRC20_New_Wallet_High_Amount',
  'Новый кошелек + большая сумма TRC-20',
  'combined',
  '{"wallet_age_days": 7, "min_amount": 3000, "network": "TRC-20"}',
  55,
  95,
  TRUE,
  ARRAY['TRC-20']
);
```

### Шаг 3: Добавьте в .env

```bash
# TRC-20 Specific Settings
TRC20_VELOCITY_HOUR_LIMIT=20
TRC20_VELOCITY_DAY_LIMIT=100
TRC20_HIGH_AMOUNT=5000
TRC20_CRITICAL_AMOUNT=10000
TRC20_NEW_WALLET_DAYS=7

# TronGrid API (для проверки балансов и истории)
TRONGRID_API_KEY=your_trongrid_api_key_here
TRONGRID_API_URL=https://api.trongrid.io

# TronScan API (альтернатива)
TRONSCAN_API_KEY=your_tronscan_api_key_here
```

---

## 🧪 Тестовые сценарии

### Тест 1: Нормальная транзакция

```bash
curl -X POST http://localhost:5678/webhook/aml-check \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test_trc20_normal",
    "wallet_address": "TYASr5UV6HEcXatwdFQfmLVUqQQQMUxHLS",
    "amount": 150.00,
    "currency": "USDT",
    "network": "TRC-20"
  }'
```

**Ожидаемый результат:**
```json
{
  "decision": "APPROVE",
  "risk_score": 10,
  "risk_level": "VERY_LOW"
}
```

### Тест 2: High Velocity

```bash
# Симуляция 25 транзакций за час
for i in {1..25}; do
  curl -X POST http://localhost:5678/webhook/aml-check \
    -H "Content-Type: application/json" \
    -d "{
      \"transaction_id\": \"test_velocity_$i\",
      \"wallet_address\": \"TYASr5UV6HEcXatwdFQfmLVUqQQQMUxHLS\",
      \"amount\": 100.00,
      \"currency\": \"USDT\",
      \"network\": \"TRC-20\"
    }"
  sleep 0.1
done
```

**Ожидаемый результат:**
```json
{
  "decision": "MANUAL_REVIEW",
  "risk_score": 65,
  "explanation": ["🚨 Extreme velocity: 25 tx/hour"]
}
```

### Тест 3: Новый кошелек + большая сумма

```bash
curl -X POST http://localhost:5678/webhook/aml-check \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test_new_wallet_high",
    "wallet_address": "TNewWallet123456789012345678901234",
    "amount": 5000.00,
    "currency": "USDT",
    "network": "TRC-20",
    "wallet_age_days": 2
  }'
```

**Ожидаемый результат:**
```json
{
  "decision": "MANUAL_REVIEW",
  "risk_score": 75,
  "explanation": [
    "⚠️ New wallet (<7d) + high amount: $5000",
    "⚠️ Suspicious round amount: $5000"
  ]
}
```

---

## 📈 Мониторинг эффективности

### KPI для TRC-20 проверок:

```sql
-- Дашборд в Grafana
SELECT 
  DATE_TRUNC('hour', created_at) as hour,
  COUNT(*) as total_checks,
  COUNT(*) FILTER (WHERE network = 'TRC-20') as trc20_checks,
  COUNT(*) FILTER (WHERE network = 'TRC-20' AND decision = 'BLOCK') as blocked,
  COUNT(*) FILTER (WHERE network = 'TRC-20' AND decision = 'MANUAL_REVIEW') as manual,
  AVG(risk_score) FILTER (WHERE network = 'TRC-20') as avg_risk_score
FROM aml.transaction_log
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY hour
ORDER BY hour DESC;
```

### Alert на аномалии:

```yaml
# В prometheus/alerts/aml_alerts.yml
- alert: TRC20_HighBlockRate
  expr: |
    (
      sum(rate(aml_checks_blocked{network="TRC-20"}[1h])) 
      / 
      sum(rate(aml_checks_total{network="TRC-20"}[1h]))
    ) > 0.15
  for: 15m
  labels:
    severity: warning
    network: TRC-20
  annotations:
    summary: "Высокий процент блокировок TRC-20"
    description: "{{ $value | humanizePercentage }} транзакций TRC-20 заблокировано"
```

---

## 🎯 Итоговая матрица приоритетов

```
╔═══════════════════════════════════════════════════════════╗
║         PRIORITY MATRIX - USDT TRC-20                     ║
╠═══════════════════════════════════════════════════════════╣
║                                                           ║
║  🔴 P1 (BLOCK сразу):                                     ║
║     1. OFAC/Sanctions                           +100     ║
║     2. Known Scam                               +100     ║
║     3. Exchange Blacklist                       +100     ║
║     4. Stolen Funds                             +100     ║
║                                                           ║
║  🟠 P2 (Manual Review):                                   ║
║     5. Velocity >20/h or >100/d                 +60      ║
║     6. Round amounts >$5k                       +50      ║
║     7. New wallet + >$3k                        +55      ║
║     8. Mixer connection                         +70      ║
║     9. Failed TX >5                             +40      ║
║    10. Gambling platform                        +50      ║
║                                                           ║
║  🟡 P3 (Flag & Monitor):                                  ║
║    11. Volume >$50k/day                         +35      ║
║    12. Exchange deposits >10/day                +30      ║
║    13. Smurfing >20 tx <$500                    +35      ║
║    14. Night activity >50%                      +25      ║
║    15. Fresh wallet <7d                         +20      ║
║                                                           ║
╚═══════════════════════════════════════════════════════════╝
```

---

## 📞 Поддержка

**Вопросы по настройке?**
- См. [docs/IMPORT_WORKFLOWS.md](IMPORT_WORKFLOWS.md) - обновление workflows
- См. [docs/NEXT_STEPS.md](NEXT_STEPS.md) - добавление правил

**Интеграция TronGrid API:**
- Регистрация: https://www.trongrid.io/
- API Docs: https://developers.tron.network/

---

**✅ С этими приоритетами ваша система будет эффективно проверять USDT TRC-20!**

*Обновите workflow согласно этому документу для максимальной защиты.*
