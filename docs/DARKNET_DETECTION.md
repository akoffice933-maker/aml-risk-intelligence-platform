# 🕵️ Проверка связей с даркнетом (Dark Net Detection)

## 🎯 Что такое даркнет-проверка?

**Darknet Detection** - выявление связей криптовалютных адресов с:
- 🌑 Darknet маркетплейсами (Silk Road, AlphaBay, etc)
- 🔀 Mixing/Tumbler сервисами (Tornado Cash, CoinJoin)
- 💊 Нелегальными товарами и услугами
- 🎰 Подпольными казино
- 🔫 Торговлей оружием
- 💰 Ransomware операциями
- 🏴‍☠️ Хакерскими группировками

---

## 🚨 Почему это критично?

### Статистика:

| Категория | % от криминала | Типичная сумма |
|-----------|----------------|----------------|
| **Darknet markets** | 35% | $500-50,000 |
| **Mixing services** | 25% | $1,000-100,000 |
| **Ransomware** | 20% | $10,000-5,000,000 |
| **Scam projects** | 15% | $100-10,000 |
| **Другое** | 5% | varies |

**Итого**: ~$10 млрд в год проходит через даркнет-связанные адреса.

---

## 🎯 Приоритеты проверок

### 🔴 P1: КРИТИЧЕСКИЕ (AUTO BLOCK) - Risk Score +100

| # | Категория | Описание | Примеры |
|---|-----------|----------|---------|
| 1 | **Известные Darknet маркеты** | Прямые адреса маркетплейсов | Silk Road, AlphaBay, Hydra |
| 2 | **Ransomware wallets** | Адреса для выкупа | WannaCry, REvil, Conti |
| 3 | **OFAC SDN Darknet** | Санкционированные даркнет-операторы | Lazarus Group, Evil Corp |
| 4 | **Child exploitation** | Связь с CSAM | Немедленная блокировка + отчет |

**Действие**: Мгновенная блокировка + уведомление правоохранительных органов

---

### 🟠 P2: ВЫСОКИЙ РИСК (MANUAL REVIEW) - Risk Score +60-80

| # | Категория | Risk Score | Признаки |
|---|-----------|------------|----------|
| 5 | **Mixing services** | +70 | Tornado Cash, Blender.io, CoinJoin |
| 6 | **Privacy coin exchange** | +60 | Обмен USDT → Monero/ZCash |
| 7 | **Multiple mixer hops** | +80 | >2 прохода через миксеры |
| 8 | **Darknet exit wallets** | +65 | Вывод с известных даркнет-адресов |
| 9 | **Gambling platforms** | +60 | Подпольные казино |
| 10 | **Suspicious onion services** | +55 | Взаимодействие с .onion |

---

### 🟡 P3: СРЕДНИЙ РИСК (FLAG) - Risk Score +30-50

| # | Категория | Risk Score | Описание |
|---|-----------|------------|----------|
| 11 | **Indirect darknet link** | +40 | 2-3 хопа от известного даркнет-адреса |
| 12 | **VPN/Tor usage pattern** | +30 | Множество транзакций через Tor |
| 13 | **High privacy settings** | +35 | Использование privacy-focused кошельков |
| 14 | **P2P platform abuse** | +40 | Паттерны обхода KYC |

---

## 🔍 Методы детекции

### 1. **Direct Address Matching**

Проверка адреса в базах известных даркнет-кошельков:

```sql
-- Проверка прямого совпадения
SELECT 
  address,
  category,
  subcategory,
  risk_level,
  last_activity,
  source
FROM aml.darknet_addresses
WHERE address = $1
  AND is_active = TRUE;
```

**Базы данных:**
- Chainalysis Reactor
- Elliptic
- CipherTrace
- Crystal Blockchain
- Собственная база (crowd-sourced)

---

### 2. **Transaction Graph Analysis**

Анализ связей адреса (до 3 хопов):

```
Проверяемый адрес
    ↓ [1 hop]
Intermediate wallet
    ↓ [2 hops]
Known mixer
    ↓ [3 hops]
Darknet market
```

**Scoring:**
- 1 hop от darknet: Risk +70
- 2 hops: Risk +50
- 3 hops: Risk +30
- 4+ hops: Risk +10 (слабая связь)

---

### 3. **Behavioral Pattern Matching**

Типичные паттерны даркнет-активности:

#### Pattern A: "Smurfing через mixer"
```
1. Получение большой суммы
2. Разбивка на множество мелких (10-50 tx)
3. Отправка через mixer
4. Вывод на множество адресов
```

#### Pattern B: "Ransomware collection"
```
1. Множество входящих от разных адресов
2. Одинаковые суммы (выкуп)
3. Быстрая консолидация
4. Вывод через mixer на биржу
```

#### Pattern C: "Darknet vendor"
```
1. Регулярные депозиты на escrow
2. Паттерн "маленький вход → большой выход"
3. Использование fresh wallets
4. Связь с известными маркетами
```

---

### 4. **Mixing Service Detection**

Известные mixer-сервисы:

| Mixer | Network | Status | Risk Score |
|-------|---------|--------|------------|
| **Tornado Cash** | Ethereum | Санкционирован | +100 |
| **Blender.io** | Bitcoin | Закрыт | +100 |
| **ChipMixer** | Bitcoin | Закрыт | +100 |
| **Bitcoin Fog** | Bitcoin | Закрыт | +100 |
| **Wasabi Wallet** | Bitcoin | CoinJoin | +70 |
| **Samourai Whirlpool** | Bitcoin | CoinJoin | +70 |
| **JoinMarket** | Bitcoin | CoinJoin | +60 |

**Проверка:**
```javascript
// Список известных mixer-контрактов
const MIXERS = {
  // Tornado Cash (OFAC sanctioned)
  '0x722122dF12D4e14e13Ac3b6895a86e84145b6967': { name: 'Tornado 0.1 ETH', risk: 100 },
  '0xDD4c48C0B24039969fC16D1cdF626eaB821d3384': { name: 'Tornado 1 ETH', risk: 100 },
  '0xd90e2f925DA726b50C4Ed8D0Fb90Ad053324F31b': { name: 'Tornado 10 ETH', risk: 100 },
  
  // Other mixers
  'TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t': { name: 'TRC20 Mixer', risk: 80 }
};

// Проверка взаимодействия
function checkMixerInteraction(transactions) {
  for (const tx of transactions) {
    if (MIXERS[tx.to] || MIXERS[tx.from]) {
      return {
        is_mixer: true,
        mixer_name: MIXERS[tx.to]?.name || MIXERS[tx.from]?.name,
        risk_score: MIXERS[tx.to]?.risk || MIXERS[tx.from]?.risk
      };
    }
  }
  return { is_mixer: false };
}
```

---

## 📊 База данных даркнет-адресов

### Создание таблиц:

```sql
-- Таблица известных даркнет-адресов
CREATE TABLE IF NOT EXISTS aml.darknet_addresses (
  id SERIAL PRIMARY KEY,
  address VARCHAR(128) NOT NULL,
  network VARCHAR(20) NOT NULL,  -- ethereum, bitcoin, tron, etc
  category VARCHAR(50) NOT NULL,  -- market, mixer, ransomware, etc
  subcategory VARCHAR(100),       -- конкретный маркет/группа
  risk_level VARCHAR(20) NOT NULL, -- CRITICAL, HIGH, MEDIUM, LOW
  risk_score INTEGER NOT NULL,
  
  -- Метаданные
  source VARCHAR(100) NOT NULL,   -- chainalysis, elliptic, manual
  confidence FLOAT DEFAULT 1.0,   -- 0.0-1.0 уверенность
  first_seen_at TIMESTAMP DEFAULT NOW(),
  last_activity TIMESTAMP,
  is_active BOOLEAN DEFAULT TRUE,
  
  -- Дополнительная информация
  description TEXT,
  tags TEXT[],
  related_entities TEXT[],       -- связанные адреса/группы
  law_enforcement_case VARCHAR(100), -- номер дела если есть
  
  -- Timestamps
  created_at TIMESTAMP DEFAULT NOW(),
  updated_at TIMESTAMP DEFAULT NOW(),
  
  UNIQUE(address, network)
);

-- Индексы для быстрого поиска
CREATE INDEX idx_darknet_addresses_address ON aml.darknet_addresses(address);
CREATE INDEX idx_darknet_addresses_category ON aml.darknet_addresses(category);
CREATE INDEX idx_darknet_addresses_active ON aml.darknet_addresses(is_active) WHERE is_active = TRUE;

-- Таблица связей (graph)
CREATE TABLE IF NOT EXISTS aml.darknet_connections (
  id SERIAL PRIMARY KEY,
  from_address VARCHAR(128) NOT NULL,
  to_address VARCHAR(128) NOT NULL,
  hops INTEGER NOT NULL,          -- количество хопов
  connection_type VARCHAR(50),    -- direct, indirect, mixer
  transaction_hash VARCHAR(128),
  amount DECIMAL(24, 8),
  detected_at TIMESTAMP DEFAULT NOW(),
  
  UNIQUE(from_address, to_address, transaction_hash)
);

CREATE INDEX idx_darknet_connections_from ON aml.darknet_connections(from_address);
CREATE INDEX idx_darknet_connections_to ON aml.darknet_connections(to_address);
```

---

### Начальные данные (примеры):

```sql
-- ВНИМАНИЕ: Это примеры для демонстрации. 
-- В production используйте актуальные данные от Chainalysis, Elliptic, etc.

INSERT INTO aml.darknet_addresses (address, network, category, subcategory, risk_level, risk_score, source, description) VALUES

-- Tornado Cash (OFAC sanctioned)
('0x722122dF12D4e14e13Ac3b6895a86e84145b6967', 'ethereum', 'mixer', 'Tornado Cash 0.1 ETH', 'CRITICAL', 100, 'OFAC', 'Sanctioned mixing service'),
('0xDD4c48C0B24039969fC16D1cdF626eaB821d3384', 'ethereum', 'mixer', 'Tornado Cash 1 ETH', 'CRITICAL', 100, 'OFAC', 'Sanctioned mixing service'),

-- Known ransomware (examples)
('1HUBHMij46Hae75JPdWjeZ5Q7KaL7EFRSD', 'bitcoin', 'ransomware', 'WannaCry', 'CRITICAL', 100, 'FBI', 'WannaCry ransomware payment address'),
('bc1qxy2kgdygjrsqtzq2n0yrf2493p83kkfjhx0wlh', 'bitcoin', 'ransomware', 'REvil', 'CRITICAL', 100, 'FBI', 'REvil ransomware group'),

-- Darknet markets (historical - many shut down)
('1F1tAaz5x1HUXrCNLbtMDqcw6o5GNn4xqX', 'bitcoin', 'market', 'Silk Road', 'CRITICAL', 100, 'FBI', 'Historical darknet market'),
('35PBEaofpUeH8VnnNSorM1QZsadrZoQp4N', 'bitcoin', 'market', 'AlphaBay', 'CRITICAL', 100, 'DEA', 'Seized darknet market'),

-- Mixing services
('38bzm6nhQMFJe71jJw1U7CbgNrVNpkonZF', 'bitcoin', 'mixer', 'Bitcoin Fog', 'HIGH', 90, 'Chainalysis', 'Long-running mixing service'),

-- Privacy-focused
('tb1qw508d6qejxtdg4y5r3zarvary0c5xw7kxpjzsx', 'bitcoin', 'privacy', 'Wasabi Wallet', 'MEDIUM', 60, 'Manual', 'CoinJoin wallet');
```

---

## 🔧 Интеграция в AML Workflow

### Обновленная логика проверки:

```javascript
// ============================================
// DARKNET DETECTION CHECK
// ============================================

async function checkDarknetConnection(address, network) {
  const darknet_check = {
    is_darknet: false,
    risk_score: 0,
    category: null,
    evidence: [],
    connections: []
  };
  
  // 1. Прямая проверка в базе
  const direct_match = await checkDirectMatch(address, network);
  if (direct_match) {
    darknet_check.is_darknet = true;
    darknet_check.risk_score = direct_match.risk_score;
    darknet_check.category = direct_match.category;
    darknet_check.evidence.push({
      type: 'DIRECT_MATCH',
      category: direct_match.category,
      subcategory: direct_match.subcategory,
      source: direct_match.source,
      description: direct_match.description
    });
    
    // Если CRITICAL - немедленный возврат
    if (direct_match.risk_level === 'CRITICAL') {
      return {
        ...darknet_check,
        decision: 'BLOCK',
        explanation: `⛔ DARKNET: ${direct_match.category} - ${direct_match.subcategory}`
      };
    }
  }
  
  // 2. Проверка связей (graph analysis)
  const connections = await checkIndirectConnections(address, network, 3); // до 3 хопов
  if (connections.length > 0) {
    for (const conn of connections) {
      const connection_risk = calculateConnectionRisk(conn.hops, conn.target_risk);
      darknet_check.risk_score += connection_risk;
      darknet_check.connections.push(conn);
      darknet_check.evidence.push({
        type: 'INDIRECT_CONNECTION',
        hops: conn.hops,
        target_address: conn.target_address,
        target_category: conn.target_category,
        risk_contribution: connection_risk
      });
    }
  }
  
  // 3. Проверка mixer interaction
  const mixer_check = await checkMixerInteraction(address);
  if (mixer_check.is_mixer) {
    darknet_check.is_darknet = true;
    darknet_check.risk_score += mixer_check.risk_score;
    darknet_check.evidence.push({
      type: 'MIXER_INTERACTION',
      mixer_name: mixer_check.mixer_name,
      risk_score: mixer_check.risk_score
    });
  }
  
  // 4. Pattern matching
  const patterns = await checkDarknetPatterns(address);
  if (patterns.detected) {
    darknet_check.risk_score += patterns.risk_score;
    darknet_check.evidence.push({
      type: 'PATTERN_MATCH',
      patterns: patterns.matched_patterns,
      risk_score: patterns.risk_score
    });
  }
  
  return darknet_check;
}

// Расчет риска indirect connection
function calculateConnectionRisk(hops, target_risk) {
  // Чем больше хопов, тем меньше риск
  const decay_factor = Math.pow(0.6, hops - 1); // 1 hop = 100%, 2 hops = 60%, 3 hops = 36%
  return Math.floor(target_risk * decay_factor);
}
```

---

## 🧪 Тестирование

### Тест 1: Direct darknet match (BLOCK)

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

**Ожидаемый результат:**
```json
{
  "decision": "BLOCK",
  "risk_score": 100,
  "risk_level": "CRITICAL",
  "explanation": [
    "⛔ DARKNET: Mixing service - Tornado Cash 0.1 ETH (OFAC sanctioned)"
  ],
  "evidence": {
    "darknet_match": true,
    "category": "mixer",
    "source": "OFAC"
  }
}
```

### Тест 2: Indirect connection (2 hops)

```bash
curl -X POST http://localhost:5678/webhook/aml-check \
  -d '{
    "wallet_address": "0xIndirectAddress...",
    "amount": 500.00,
    "currency": "USDT"
  }'
```

**Результат:**
```json
{
  "decision": "MANUAL_REVIEW",
  "risk_score": 60,
  "explanation": [
    "⚠️ INDIRECT DARKNET CONNECTION: 2 hops from known mixer"
  ]
}
```

---

## 📊 Источники данных

### Коммерческие (рекомендуется):

| Провайдер | Покрытие | Цена | API |
|-----------|----------|------|-----|
| **Chainalysis** | Отлично | $$$ | ✅ |
| **Elliptic** | Отлично | $$$ | ✅ |
| **CipherTrace** | Хорошо | $$ | ✅ |
| **Crystal Blockchain** | Хорошо | $$ | ✅ |

### Open-source / Free:

| Источник | Тип данных | Обновление |
|----------|----------|------------|
| **OFAC SDN** | Санкционные адреса | Ежедневно |
| **ChainAbuse** | Scam addresses | Постоянно |
| **Bitcoin Abuse Database** | User reports | Постоянно |
| **Cryptocrime.com** | Known criminals | Weekly |

### Настройка API:

```bash
# В .env добавьте:

# Chainalysis
CHAINALYSIS_API_KEY=your_key_here
CHAINALYSIS_API_URL=https://api.chainalysis.com/

# Elliptic
ELLIPTIC_API_KEY=your_key_here
ELLIPTIC_API_URL=https://api.elliptic.co/

# Crystal Blockchain
CRYSTAL_API_KEY=your_key_here
CRYSTAL_API_URL=https://api.crystalblockchain.com/
```

---

## 🚨 Алерты и уведомления

### Critical Alert (немедленно):

```javascript
if (darknet_check.risk_level === 'CRITICAL') {
  // 1. Telegram alert
  await sendTelegramAlert({
    level: 'CRITICAL',
    message: `🚨 DARKNET DETECTED!\n\nAddress: ${address}\nCategory: ${darknet_check.category}\nSource: ${darknet_check.source}\n\nTRANSACTION BLOCKED`
  });
  
  // 2. Email compliance team
  await sendEmail({
    to: process.env.COMPLIANCE_EMAIL,
    subject: '[URGENT] Darknet Transaction Detected',
    body: generateDetailedReport(darknet_check)
  });
  
  // 3. Log to WORM table
  await logToWORM({
    ...transaction,
    darknet_flag: true,
    law_enforcement_notification: true
  });
  
  // 4. Optional: Auto-report to authorities
  if (process.env.AUTO_REPORT_ENABLED === 'true') {
    await reportToAuthorities(darknet_check);
  }
}
```

---

## 📋 Compliance & Reporting

### Regulatory Requirements:

**Financial Action Task Force (FATF):**
- Обязательная проверка на "Virtual Asset Service Providers"
- Reporting suspicious transactions >$1,000

**Bank Secrecy Act (BSA):**
- Suspicious Activity Reports (SAR) для darknet-связей
- Record keeping: 5 years

**EU AML Directive:**
- Customer Due Diligence при любых darknet-связях
- Enhanced Due Diligence для high-risk

### Автоматический SAR Report:

```javascript
async function generateSAR(transaction, darknet_check) {
  return {
    report_type: 'SAR',
    filing_institution: process.env.COMPANY_NAME,
    date: new Date().toISOString(),
    
    suspicious_activity: {
      type: 'Darknet Connection',
      category: darknet_check.category,
      description: darknet_check.evidence.map(e => e.description).join('; '),
      amount: transaction.amount,
      currency: transaction.currency
    },
    
    subject_information: {
      wallet_address: transaction.wallet_address,
      network: transaction.network,
      related_addresses: darknet_check.connections.map(c => c.target_address)
    },
    
    narrative: `
      Transaction attempted from wallet address ${transaction.wallet_address}.
      
      AML screening detected connection to known darknet entity:
      - Category: ${darknet_check.category}
      - Risk Score: ${darknet_check.risk_score}/100
      - Evidence: ${darknet_check.evidence.length} items
      
      Transaction was automatically blocked.
      
      Recommended action: Enhanced Due Diligence and potential law enforcement notification.
    `
  };
}
```

---

## 🎯 Best Practices

### 1. Регулярное обновление базы

```bash
# Cron job для обновления darknet DB
0 */6 * * * /opt/aml-platform/scripts/update-darknet-db.sh

# Скрипт update-darknet-db.sh:
#!/bin/bash
# 1. Fetch from Chainalysis
curl -H "API-Key: $CHAINALYSIS_API_KEY" \
  "https://api.chainalysis.com/darknet/addresses" > darknet_latest.json

# 2. Import to PostgreSQL
psql -U aml_admin -d aml_platform_prod -c \
  "COPY aml.darknet_addresses FROM '/tmp/darknet_latest.csv' CSV HEADER;"

# 3. Refresh materialized views
psql -U aml_admin -d aml_platform_prod -c \
  "REFRESH MATERIALIZED VIEW CONCURRENTLY aml.darknet_connections_view;"
```

### 2. False Positive Management

Некоторые легитимные пользователи могут использовать privacy tools:

```sql
-- Whitelist для legitimate privacy use
INSERT INTO aml.darknet_whitelist (address, reason, approved_by, approved_at)
VALUES 
  ('0xLegitimatePrivacyUser...', 'VIP client with verified KYC', 'compliance_officer_1', NOW());

-- При проверке:
IF address IN (SELECT address FROM aml.darknet_whitelist WHERE is_active = TRUE) THEN
  -- Skip darknet check or reduce risk score
  darknet_risk_score = darknet_risk_score * 0.1;
END IF;
```

### 3. Threshold Configuration

Настраиваемые пороги в зависимости от риск-аппетита:

```bash
# Conservative (финтех, банки)
DARKNET_AUTO_BLOCK_SCORE=70
DARKNET_MANUAL_REVIEW_SCORE=40

# Balanced (P2P платформы)
DARKNET_AUTO_BLOCK_SCORE=90
DARKNET_MANUAL_REVIEW_SCORE=60

# Aggressive (crypto exchanges)
DARKNET_AUTO_BLOCK_SCORE=100  # только прямые совпадения
DARKNET_MANUAL_REVIEW_SCORE=70
```

---

## ✅ Checklist внедрения

- [ ] Создать таблицы `darknet_addresses` и `darknet_connections`
- [ ] Загрузить начальные данные (OFAC, known mixers)
- [ ] Настроить API ключи (Chainalysis/Elliptic/etc)
- [ ] Обновить AML_CHECK workflow с darknet проверкой
- [ ] Настроить алерты для CRITICAL findings
- [ ] Создать процедуру SAR reporting
- [ ] Обучить compliance team
- [ ] Настроить автообновление базы (cron)
- [ ] Протестировать на known darknet addresses
- [ ] Документировать процесс для аудита

---

## 📞 Поддержка

**Вопросы по настройке:**
- См. [TRC20_QUICK_SETUP.md](TRC20_QUICK_SETUP.md) - аналогичная настройка
- См. [docs/IMPORT_WORKFLOWS.md](IMPORT_WORKFLOWS.md) - обновление workflows

**Получение данных:**
- Chainalysis: https://www.chainalysis.com/
- Elliptic: https://www.elliptic.co/
- OFAC SDN: https://sanctionssearch.ofac.treas.gov/

---

**✅ С проверкой даркнет-связей ваша AML система станет значительно эффективнее!**

*Это один из самых важных компонентов compliance для крипто-бизнеса.*
