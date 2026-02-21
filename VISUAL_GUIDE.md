# 🎨 AML Platform - Визуальное руководство

## 🗺️ Полная карта развертывания

```
┌─────────────────────────────────────────────────────────────────┐
│                    НАЧАЛО УСТАНОВКИ                             │
│                   START_HERE.md или                             │
│                  INSTALLATION.md или                            │
│                  QUICKSTART_GUIDE.md                            │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  ЭТАП 1: Подготовка сервера (5 минут)                          │
│  ────────────────────────────────────────                       │
│  ✓ Ubuntu 22.04/24.04                                           │
│  ✓ 8GB RAM, 100GB disk                                          │
│  ✓ SSH доступ                                                   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  ЭТАП 2: Запуск установки (5-10 минут)                         │
│  ────────────────────────────────────────                       │
│  $ sudo ./scripts/deploy.sh                                     │
│                                                                 │
│  → Установка Docker                                             │
│  → Генерация секретов                                           │
│  → Запуск контейнеров                                           │
│  → Инициализация БД                                             │
│  → Health checks                                                │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  ЭТАП 3: Настройка API ключей (10 минут)                       │
│  ────────────────────────────────────────────                   │
│  📖 docs/SETUP_API_KEYS.md                                      │
│                                                                 │
│  A. Telegram Bot:                                               │
│     1. @BotFather → /newbot                                     │
│     2. Получить токен                                           │
│     3. @userinfobot → получить Chat ID                          │
│                                                                 │
│  B. ChainAbuse:                                                 │
│     1. Регистрация на chainabuse.com                            │
│     2. API Keys → Generate                                      │
│                                                                 │
│  C. Добавить в .env:                                            │
│     $ nano .env                                                 │
│     TELEGRAM_BOT_TOKEN=...                                      │
│     CHAINABUSE_API_KEY=...                                      │
│                                                                 │
│  D. Перезапустить:                                              │
│     $ docker-compose restart n8n                                │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  ЭТАП 4: Импорт workflows (5-10 минут)                         │
│  ────────────────────────────────────────────                   │
│  📖 docs/IMPORT_WORKFLOWS.md                                    │
│                                                                 │
│  Открыть: http://localhost:5678                                 │
│  Login: admin / [из CREDENTIALS.txt]                            │
│                                                                 │
│  Для каждого workflow:                                          │
│  1. Import from File                                            │
│  2. Выбрать JSON файл                                           │
│  3. Настроить PostgreSQL credential                             │
│  4. Настроить Telegram credential                               │
│  5. Активировать (переключатель Active)                         │
│                                                                 │
│  Workflows:                                                     │
│  ✓ AML_CHECK_example.json                                       │
│  ✓ UPDATE_BLACKLISTS_example.json                               │
│  ✓ AML_HEARTBEAT_example.json                                   │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  ЭТАП 5: Тестирование (2-5 минут)                              │
│  ────────────────────────────────────────────                   │
│  $ ./scripts/test-api-keys.sh    # Проверка ключей             │
│  $ ./scripts/test-api.sh         # Тест API                     │
│  $ ./scripts/monitor.sh          # Проверка системы            │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│                    🎉 ГОТОВО!                                   │
│               Система полностью готова!                         │
│                                                                 │
│  ✅ AML Platform работает                                       │
│  ✅ API доступен                                                │
│  ✅ Workflows активны                                           │
│  ✅ Мониторинг работает                                         │
│  ✅ Алерты настроены                                            │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  ЭТАП 6: Интеграция (10-30 минут)                              │
│  ────────────────────────────────────────────                   │
│  📖 docs/NEXT_STEPS.md                                          │
│                                                                 │
│  → Интеграция с P2P ботом                                       │
│  → Настройка правил под бизнес                                  │
│  → Создание дашбордов в Grafana                                 │
│  → Обучение команды                                             │
└─────────────────────────────────────────────────────────────────┘
```

---

## 🏗️ Архитектура системы

```
                    ┌──────────────────────┐
                    │  P2P Bot / Frontend  │
                    └──────────────────────┘
                              │
                              ↓ API Request
                    ┌──────────────────────┐
                    │   Traefik 3.6.7      │
                    │  (SSL/Rate Limit)    │
                    └──────────────────────┘
                              │
              ┌───────────────┼───────────────┐
              ↓               ↓               ↓
    ┌─────────────┐ ┌─────────────┐ ┌─────────────┐
    │   n8n 2.4   │ │  Grafana    │ │ Prometheus  │
    │ Workflows   │ │  11.7.2     │ │   3.5.1     │
    └─────────────┘ └─────────────┘ └─────────────┘
              │               │               │
              ↓               ↓               ↓
    ┌─────────────────────────────────────────────┐
    │        PostgreSQL 17.7 (WORM Logging)       │
    │  ┌──────────────────────────────────────┐   │
    │  │  transaction_log (immutable)         │   │
    │  │  blacklist (OFAC, ChainAbuse)        │   │
    │  │  risk_rules                          │   │
    │  │  fraud_signatures                    │   │
    │  └──────────────────────────────────────┘   │
    └─────────────────────────────────────────────┘
              │
              ↓
    ┌─────────────┐
    │ Redis 7.4.2 │
    │ Cache/Queue │
    └─────────────┘
```

---

## 🔄 Поток данных AML проверки

```
1. Request                2. Validation        3. Checks
┌──────────┐            ┌──────────┐         ┌────────────────┐
│  P2P Bot │  POST      │   n8n    │         │ ┌────────────┐ │
│          │ ────────→  │ Validate │ ───────→│ │ Blacklist  │ │
│  JSON    │            │  Input   │         │ └────────────┘ │
└──────────┘            └──────────┘         │ ┌────────────┐ │
                                             │ │ Velocity   │ │
                                             │ └────────────┘ │
                                             │ ┌────────────┐ │
                                             │ │ Amount     │ │
                                             │ └────────────┘ │
                                             └────────────────┘
                                                     ↓
4. Risk Calculation     5. Save to DB       6. Response
┌──────────────┐       ┌────────────┐      ┌──────────┐
│ Calculate    │       │ WORM Table │      │  JSON    │
│ Risk Score   │ ────→ │ (immutable)│ ────→│ Response │
│ 0-100        │       │ + Hash     │      │ + Alert  │
└──────────────┘       └────────────┘      └──────────┘
     ↓                                           ↓
Decision:                                  P2P Bot
APPROVE (0-29)                             processes
FLAG (30-59)                               decision
MANUAL_REVIEW (60-79)
BLOCK (80-100)
```

---

## 📊 Data Flow: Blacklist Update

```
Schedule Trigger (Every 1 hour)
        ↓
┌───────────────────────────────┐
│  Fetch External Sources       │
│  ┌─────────────────────────┐  │
│  │ OFAC SDN List (.csv)    │  │
│  └─────────────────────────┘  │
│  ┌─────────────────────────┐  │
│  │ ChainAbuse API (JSON)   │  │
│  └─────────────────────────┘  │
└───────────────────────────────┘
        ↓
┌───────────────────────────────┐
│  Parse & Transform            │
│  - Extract addresses          │
│  - Normalize format           │
│  - Add metadata               │
└───────────────────────────────┘
        ↓
┌───────────────────────────────┐
│  Upsert to PostgreSQL         │
│  aml.blacklist table          │
│  - Update existing            │
│  - Insert new                 │
│  - Deactivate old             │
└───────────────────────────────┘
        ↓
┌───────────────────────────────┐
│  Send Report to Telegram      │
│  📊 Statistics:               │
│  - OFAC: 1,234 entries        │
│  - ChainAbuse: 5,678 entries  │
│  - Updated: 2026-01-24 12:00  │
└───────────────────────────────┘
```

---

## 🔍 Monitoring Flow

```
Every 5 minutes
     ↓
┌─────────────────────────────────────┐
│  Collect Statistics                 │
│  ┌───────────────────────────────┐  │
│  │ Transaction Stats             │  │
│  │ - Last 24h, last hour, last 5m│  │
│  │ - Blocked, approved counts    │  │
│  └───────────────────────────────┘  │
│  ┌───────────────────────────────┐  │
│  │ Service Health Checks         │  │
│  │ - PostgreSQL, Redis, etc      │  │
│  └───────────────────────────────┘  │
│  ┌───────────────────────────────┐  │
│  │ System Resources              │  │
│  │ - CPU, Memory, Disk           │  │
│  └───────────────────────────────┘  │
└─────────────────────────────────────┘
     ↓
┌─────────────────────────────────────┐
│  Analyze & Alert                    │
│  IF system_status != HEALTHY:       │
│    → Send Telegram Alert            │
│  ELSE:                              │
│    → Log to database                │
└─────────────────────────────────────┘
     ↓
┌─────────────────────────────────────┐
│  Prometheus & Grafana               │
│  - Real-time metrics                │
│  - Dashboards                       │
│  - Historical data                  │
└─────────────────────────────────────┘
```

---

## 🎯 Decision Matrix Visualization

```
Risk Score Ranges:

0────────────30───────────60───────────80────────100
│             │            │            │            │
│  VERY LOW   │    LOW     │   MEDIUM   │    HIGH    │
│             │            │            │            │
│  APPROVE    │    FLAG    │  MANUAL    │   BLOCK    │
│             │            │  REVIEW    │            │
└─────────────┴────────────┴────────────┴────────────┘

Risk Factors:
┌──────────────────────────────────────────────────────┐
│ Factor                          Impact   Max Score   │
├──────────────────────────────────────────────────────┤
│ Blacklist Match (OFAC)          +100    → 100       │
│ Scam Report (ChainAbuse)        +50     → 50        │
│ Velocity (>10 tx/hour)          +40     → 40        │
│ High Amount (>$10k)             +30     → 30        │
│ Fresh Wallet (<7 days)          +20     → 20        │
│ Round Amount (suspicious)       +15     → 15        │
│ Night-time Transaction          +10     → 10        │
└──────────────────────────────────────────────────────┘

Total Risk Score = SUM of triggered factors (max 100)
```

---

## 🔐 Security Layers

```
┌────────────────────────────────────────────────┐
│  Layer 1: Network Security                    │
│  ─────────────────────────                    │
│  • Firewall (ufw)                             │
│  • fail2ban                                   │
│  • SSH key only                               │
│  • Ports: 22, 80, 443                         │
└────────────────────────────────────────────────┘
               ↓
┌────────────────────────────────────────────────┐
│  Layer 2: Traefik (Reverse Proxy)            │
│  ─────────────────────────                    │
│  • SSL/TLS (Let's Encrypt)                    │
│  • Rate Limiting (100 req/min)                │
│  • Security Headers (HSTS, CSP)               │
│  • Basic Auth                                 │
└────────────────────────────────────────────────┘
               ↓
┌────────────────────────────────────────────────┐
│  Layer 3: Application (n8n)                   │
│  ─────────────────────────                    │
│  • Authentication (Basic Auth)                │
│  • Input Validation                           │
│  • CSRF Protection                            │
└────────────────────────────────────────────────┘
               ↓
┌────────────────────────────────────────────────┐
│  Layer 4: Database (PostgreSQL)               │
│  ─────────────────────────                    │
│  • Access Control (pg_hba.conf)               │
│  • Encrypted connections (SSL)                │
│  • WORM Tables (no delete/update)             │
│  • Cryptographic hashes                       │
└────────────────────────────────────────────────┘
               ↓
┌────────────────────────────────────────────────┐
│  Layer 5: Secrets Management                  │
│  ─────────────────────────                    │
│  • Docker Secrets                             │
│  • .env file (600 permissions)                │
│  • No secrets in git                          │
│  • Regular rotation (90 days)                 │
└────────────────────────────────────────────────┘
```

---

## 📦 File Organization Map

```
aml-platform/
│
├─ 📘 DOCUMENTATION (16 files)
│  │
│  ├─ 🌟 ENTRY POINTS (read first!)
│  │  ├─ START_HERE.md ...................... Navigation hub
│  │  ├─ QUICKSTART_GUIDE.md ................ What to do NOW
│  │  └─ INSTALLATION.md .................... Complete guide ⭐
│  │
│  ├─ 📖 MAIN GUIDES
│  │  ├─ README.md .......................... Project overview
│  │  ├─ DEPLOYMENT_GUIDE.md ................ Detailed deployment
│  │  └─ INDEX.md ........................... Full file index
│  │
│  ├─ 📊 SUMMARIES
│  │  ├─ PROJECT_SUMMARY.md ................. Project summary
│  │  ├─ FINAL_SUMMARY.md ................... Final report
│  │  ├─ FILES_CREATED.md ................... File list
│  │  ├─ COMPLETE_FILE_LIST.md .............. Complete list
│  │  └─ VISUAL_GUIDE.md .................... This file
│  │
│  └─ 📂 docs/ (specialized)
│     ├─ QUICK_START.md ..................... 5-min install
│     ├─ SETUP_API_KEYS.md .................. API keys ⭐
│     ├─ IMPORT_WORKFLOWS.md ................ n8n import ⭐
│     ├─ NEXT_STEPS.md ...................... Integration
│     ├─ API.md ............................. API reference
│     └─ SECURITY.md ........................ Security guide
│
├─ 🐳 DOCKER (3 files)
│  ├─ docker-compose.yml .................... Full stack config
│  ├─ env.example ........................... Environment template
│  └─ .gitignore ............................ Protect secrets
│
├─ 🔧 SCRIPTS (10 files)
│  ├─ 🚀 MAIN
│  │  ├─ deploy.sh .......................... Master installer ⭐
│  │  ├─ monitor.sh ......................... Health checks ⭐
│  │  └─ test-api.sh ........................ API testing ⭐
│  │
│  ├─ 🔑 SETUP
│  │  ├─ generate-secrets.sh ................ Generate passwords
│  │  └─ test-api-keys.sh ................... Test API keys ⭐
│  │
│  ├─ 🔄 MAINTENANCE
│  │  ├─ backup.sh .......................... Auto backup
│  │  ├─ restore.sh ......................... Restore from backup
│  │  └─ update.sh .......................... System update
│  │
│  └─ 🗄️ DATABASE
│     ├─ init-db.sql ........................ Initialize DB
│     └─ create-worm-tables.sql ............. WORM tables
│
├─ ⚙️ CONFIG (9 files)
│  ├─ postgres/ ............................. PostgreSQL configs
│  ├─ traefik/ .............................. Traefik + SSL
│  ├─ prometheus/ ........................... Metrics + Alerts
│  ├─ alertmanager/ ......................... Notifications
│  └─ grafana/ .............................. Datasources + Dashboards
│
└─ 🔄 WORKFLOWS (3 files)
   ├─ AML_CHECK_example.json ................ Main AML logic ⭐
   ├─ UPDATE_BLACKLISTS_example.json ........ Auto-update lists
   └─ AML_HEARTBEAT_example.json ............ System monitoring
```

---

## 🎯 Priority Reading Order

### Level 1: Must Read 🔥

```
1. START_HERE.md (2 min)
   ↓
2. QUICKSTART_GUIDE.md (5 min)  ← Что делать СЕЙЧАС
   ↓
3. INSTALLATION.md (15 min)     ← Полная установка
   ↓
4. docs/SETUP_API_KEYS.md (10 min)
   ↓
5. docs/IMPORT_WORKFLOWS.md (10 min)
```

**Total**: 42 минуты  
**Результат**: Полностью работающая система

---

### Level 2: Should Read 📚

```
6. docs/NEXT_STEPS.md (10 min)  ← Интеграция
7. docs/API.md (15 min)         ← API reference
8. README.md (10 min)           ← Обзор проекта
```

**Total**: +35 минут  
**Результат**: Понимание всей системы

---

### Level 3: Nice to Read 📖

```
9. DEPLOYMENT_GUIDE.md (30 min) ← Детали
10. docs/SECURITY.md (15 min)   ← Security
11. PROJECT_SUMMARY.md (10 min) ← Итоги
```

**Total**: +55 минут  
**Результат**: Экспертное понимание

---

## 🚀 Execution Commands Timeline

```
Minute 0:
  $ sudo ./scripts/deploy.sh
  [Installation begins...]

Minute 5:
  ✓ Docker installed
  ✓ Containers starting
  [Edit .env with API keys]

Minute 10:
  $ nano .env
  [Add TELEGRAM_BOT_TOKEN, CHAINABUSE_API_KEY]
  $ docker-compose restart n8n

Minute 12:
  [Open http://localhost:5678]
  [Import workflows]

Minute 20:
  ✓ All workflows imported
  ✓ Credentials configured
  ✓ Workflows activated

Minute 22:
  $ ./scripts/test-api.sh
  ✓ All tests passed

Minute 25:
  🎉 SYSTEM READY FOR PRODUCTION!
```

---

## 📈 Success Metrics

После завершения установки система должна показывать:

```
╔════════════════════════════════════════╗
║        SYSTEM HEALTH STATUS            ║
╠════════════════════════════════════════╣
║                                        ║
║  PostgreSQL:      ✓ Running | Healthy ║
║  Redis:           ✓ Running | Healthy ║
║  n8n:             ✓ Running | Healthy ║
║  Traefik:         ✓ Running           ║
║  Prometheus:      ✓ Running           ║
║  Grafana:         ✓ Running           ║
║  Alertmanager:    ✓ Running           ║
║                                        ║
║  Workflows:       3 Active            ║
║  API Response:    < 500ms             ║
║  Uptime:          100%                ║
║                                        ║
╚════════════════════════════════════════╝
```

---

## 🎓 Learning Path

```
BEGINNER (День 1-2)
├─ Установка платформы
├─ Настройка API ключей
├─ Импорт workflows
└─ Базовое тестирование

INTERMEDIATE (День 3-7)
├─ Интеграция с P2P ботом
├─ Настройка правил AML
├─ Создание дашбордов
└─ Обучение команды

ADVANCED (Неделя 2+)
├─ Оптимизация производительности
├─ Масштабирование
├─ ML integration
└─ Custom workflows
```

---

## 🎊 Conclusion

Эта визуальная карта показывает:

- ✅ Полный процесс установки
- ✅ Архитектуру системы
- ✅ Потоки данных
- ✅ Приоритеты файлов
- ✅ Timeline выполнения

**Используйте как справочник при установке!**

---

## 🚀 Ready to Start?

### Ваш следующий шаг:

➡️ **[QUICKSTART_GUIDE.md](QUICKSTART_GUIDE.md)** - начните установку прямо сейчас!

Или:

➡️ **[START_HERE.md](START_HERE.md)** - выберите свой путь

---

**Успехов с AML Platform! 🎉**

*Version 3.0.0 | Visual Guide*
