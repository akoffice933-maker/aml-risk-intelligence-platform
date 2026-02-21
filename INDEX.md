# 📇 AML Risk Platform - Полный индекс документации

## 🎯 Навигатор по всем файлам проекта

---

## 🚀 НАЧАЛО РАБОТЫ

### 🌟 Главная точка входа:
**[START_HERE.md](START_HERE.md)** - начните с этого файла!

### ⚡ Быстрые пути:

| Цель | Документ | Время |
|------|----------|-------|
| Установить за 5 минут | [docs/QUICK_START.md](docs/QUICK_START.md) | 5 мин |
| Полная установка + настройка | [INSTALLATION.md](INSTALLATION.md) | 15-30 мин |
| Детальное руководство | [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) | 30-60 мин |

---

## 📚 ДОКУМЕНТАЦИЯ ПО КАТЕГОРИЯМ

### 📖 Обзорные документы

| Файл | Описание | Для кого |
|------|----------|----------|
| [README.md](README.md) | Обзор проекта, архитектура, быстрый старт | Все |
| [START_HERE.md](START_HERE.md) | Навигация по документации | Новички |
| [FINAL_SUMMARY.md](FINAL_SUMMARY.md) | Итоговый отчет о проекте | Менеджеры |
| [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | Детальные итоги | Технические лиды |
| [FILES_CREATED.md](FILES_CREATED.md) | Список всех созданных файлов | Разработчики |

---

### 🛠️ Установка и настройка

| Файл | Содержание | Этап |
|------|-----------|------|
| [INSTALLATION.md](INSTALLATION.md) | **⭐ Рекомендуется!** Полная установка за 15-30 мин | 1-3 |
| [docs/QUICK_START.md](docs/QUICK_START.md) | Экспресс установка за 5 минут | 1 |
| [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) | Детальное руководство с объяснениями | 1-4 |
| [docs/SETUP_API_KEYS.md](docs/SETUP_API_KEYS.md) | Получение API ключей (Telegram, ChainAbuse, etc) | 2 |
| [docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md) | Импорт n8n workflows пошагово | 3 |
| [docs/NEXT_STEPS.md](docs/NEXT_STEPS.md) | Что делать после установки | 4 |

---

### 📡 API и интеграции

| Файл | Содержание |
|------|-----------|
| [docs/API.md](docs/API.md) | Полная API документация с примерами (Python, Node.js, PHP) |

**Эндпоинты:**
- `POST /webhook/aml-check` - проверка транзакции
- `GET /webhook/risk-profile/:address` - профиль адреса
- `GET /healthz` - health check
- `GET /metrics` - Prometheus метрики

---

### 🔒 Безопасность

| Файл | Содержание |
|------|-----------|
| [docs/SECURITY.md](docs/SECURITY.md) | Security best practices, threat model, compliance |

**Темы:**
- Authentication & Authorization
- Secrets Management
- Network Security (SSL, Firewall)
- Container Security
- WORM Logging
- Incident Response

---

## 🐳 DOCKER КОНФИГУРАЦИИ

### Основные файлы:

| Файл | Описание | Сервисы |
|------|----------|---------|
| [docker-compose.yml](docker-compose.yml) | Полная конфигурация стека | PostgreSQL 17.7, Redis 7.4, n8n 2.4, Traefik 3.6, Prometheus 3.5, Grafana 11.7, Alertmanager 0.27 |
| [env.example](env.example) | Пример переменных окружения | Все настройки |
| [.gitignore](.gitignore) | Исключения для git | Защита секретов |

---

## 🔧 СКРИПТЫ АВТОМАТИЗАЦИИ

### Bash Scripts (scripts/):

| Скрипт | Описание | Использование |
|--------|----------|---------------|
| [deploy.sh](scripts/deploy.sh) | **Мастер установки** - полная автоматизация | `sudo ./scripts/deploy.sh` |
| [backup.sh](scripts/backup.sh) | Автоматический бэкап PostgreSQL, Redis, configs | `./scripts/backup.sh` |
| [restore.sh](scripts/restore.sh) | Восстановление из бэкапа | `./scripts/restore.sh backup.sql.gz` |
| [monitor.sh](scripts/monitor.sh) | Health check всех сервисов | `./scripts/monitor.sh` |
| [test-api.sh](scripts/test-api.sh) | Комплексное тестирование API | `./scripts/test-api.sh` |
| [update.sh](scripts/update.sh) | Обновление всех компонентов | `./scripts/update.sh --with-backup` |
| [generate-secrets.sh](scripts/generate-secrets.sh) | Генерация паролей и ключей | `./scripts/generate-secrets.sh` |
| [test-api-keys.sh](scripts/test-api-keys.sh) | Проверка всех API ключей | `./scripts/test-api-keys.sh` |

### SQL Scripts (scripts/):

| Скрипт | Описание | Таблиц |
|--------|----------|--------|
| [init-db.sql](scripts/init-db.sql) | Инициализация БД, основные таблицы AML | 7 |
| [create-worm-tables.sql](scripts/create-worm-tables.sql) | WORM таблицы с криптографической защитой | 2 |

---

## ⚙️ КОНФИГУРАЦИОННЫЕ ФАЙЛЫ

### PostgreSQL (config/postgres/):

| Файл | Описание |
|------|----------|
| [postgresql.conf](config/postgres/postgresql.conf) | Оптимизация для OLTP, настройки памяти, WAL, logging |
| [pg_hba.conf](config/postgres/pg_hba.conf) | Правила доступа к БД |

### Traefik (config/traefik/):

| Файл | Описание |
|------|----------|
| [traefik.yml](config/traefik/traefik.yml) | Основная конфигурация Traefik 3.6, SSL/TLS, Let's Encrypt |
| [dynamic/middlewares.yml](config/traefik/dynamic/middlewares.yml) | Rate limiting, security headers, CORS, compression |

### Prometheus (config/prometheus/):

| Файл | Описание |
|------|----------|
| [prometheus.yml](config/prometheus/prometheus.yml) | Scrape configs для всех сервисов |
| [alerts/aml_alerts.yml](config/prometheus/alerts/aml_alerts.yml) | 30+ правил алертов (system, PostgreSQL, Redis, n8n, AML) |

### Alertmanager (config/alertmanager/):

| Файл | Описание |
|------|----------|
| [alertmanager.yml](config/alertmanager/alertmanager.yml) | Routing, receivers (Telegram, Email, Slack), inhibition rules |

### Grafana (config/grafana/):

| Файл | Описание |
|------|----------|
| [datasources/datasources.yml](config/grafana/datasources/datasources.yml) | Prometheus, PostgreSQL-AML, Alertmanager datasources |
| [dashboards/dashboards.yml](config/grafana/dashboards/dashboards.yml) | Dashboard provisioning configuration |

---

## 🔄 N8N WORKFLOWS

### Готовые workflows (workflows/):

| Файл | Workflow | Узлов | Назначение |
|------|----------|-------|-----------|
| [AML_CHECK_example.json](workflows/AML_CHECK_example.json) | AML Transaction Check | 10 | Основная проверка транзакций с risk scoring |
| [UPDATE_BLACKLISTS_example.json](workflows/UPDATE_BLACKLISTS_example.json) | Blacklist Auto-Update | 11 | Автообновление OFAC SDN и ChainAbuse списков |
| [AML_HEARTBEAT_example.json](workflows/AML_HEARTBEAT_example.json) | System Heartbeat | 12 | Мониторинг здоровья системы каждые 5 минут |

---

## 🗺️ Путь по документации

### Для первой установки:

```
1. START_HERE.md (навигация)
   ↓
2. INSTALLATION.md (установка + настройка + import)
   ↓
3. docs/NEXT_STEPS.md (интеграция с ботом)
   ↓
4. ГОТОВО!
```

### Если хотите быстро:

```
docs/QUICK_START.md → ГОТОВО!
```

### Если хотите детально:

```
1. START_HERE.md
   ↓
2. DEPLOYMENT_GUIDE.md (установка)
   ↓
3. docs/SETUP_API_KEYS.md (API ключи)
   ↓
4. docs/IMPORT_WORKFLOWS.md (workflows)
   ↓
5. docs/NEXT_STEPS.md (интеграция)
   ↓
6. ГОТОВО!
```

---

## 🔍 Поиск по задачам

### "Как установить систему?"
➡️ [INSTALLATION.md](INSTALLATION.md) или [docs/QUICK_START.md](docs/QUICK_START.md)

### "Как получить Telegram бот токен?"
➡️ [docs/SETUP_API_KEYS.md](docs/SETUP_API_KEYS.md) - раздел Telegram Bot

### "Как импортировать workflows?"
➡️ [docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md)

### "Как настроить PostgreSQL credential в n8n?"
➡️ [docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md) - раздел Credentials

### "Как интегрировать с моим ботом?"
➡️ [docs/NEXT_STEPS.md](docs/NEXT_STEPS.md) - примеры кода

### "Какие API есть?"
➡️ [docs/API.md](docs/API.md)

### "Как обеспечить безопасность?"
➡️ [docs/SECURITY.md](docs/SECURITY.md)

### "Что делать если ошибка?"
➡️ [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - раздел Troubleshooting

### "Как делать бэкапы?"
➡️ `./scripts/backup.sh` - автоматический бэкап

### "Как мониторить систему?"
➡️ `./scripts/monitor.sh` - health check

---

## 📊 Структура проекта визуально

```
📦 aml-platform/
│
├── 🌟 START_HERE.md              ← НАЧНИТЕ ЗДЕСЬ
├── 📖 INSTALLATION.md            ← РЕКОМЕНДУЕТСЯ
├── ⚡ QUICK_START.md             (в docs/)
│
├── 📄 README.md                  Обзор проекта
├── 📄 DEPLOYMENT_GUIDE.md        Детальное руководство
├── 📄 PROJECT_SUMMARY.md         Итоги проекта
├── 📄 FINAL_SUMMARY.md           Финальный отчет
├── 📄 FILES_CREATED.md           Список файлов
├── 📄 INDEX.md                   Этот файл
│
├── 📂 docs/                      ← Специализированная документация
│   ├── QUICK_START.md            5-минутная установка
│   ├── SETUP_API_KEYS.md         Получение API ключей ⭐
│   ├── IMPORT_WORKFLOWS.md       Импорт в n8n ⭐
│   ├── NEXT_STEPS.md             Интеграция с ботом
│   ├── API.md                    API документация
│   └── SECURITY.md               Security guide
│
├── 🐳 docker-compose.yml         ← Полная конфигурация стека
├── 📝 env.example                Пример переменных
├── 🚫 .gitignore                 Защита секретов
│
├── 📂 scripts/                   ← Автоматизация
│   ├── deploy.sh                 ⭐ Мастер установки
│   ├── backup.sh                 Автобэкап
│   ├── restore.sh                Восстановление
│   ├── monitor.sh                Health checks
│   ├── test-api.sh               API тесты
│   ├── test-api-keys.sh          Проверка ключей
│   ├── update.sh                 Обновление
│   ├── generate-secrets.sh       Генерация паролей
│   ├── init-db.sql               Инициализация БД
│   └── create-worm-tables.sql    WORM таблицы
│
├── 📂 config/                    ← Конфигурации сервисов
│   ├── postgres/
│   │   ├── postgresql.conf       Оптимизация БД
│   │   └── pg_hba.conf          Access rules
│   ├── traefik/
│   │   ├── traefik.yml          SSL, routing
│   │   └── dynamic/
│   │       └── middlewares.yml  Rate limit, security
│   ├── prometheus/
│   │   ├── prometheus.yml       Metrics scraping
│   │   └── alerts/
│   │       └── aml_alerts.yml   30+ alert rules
│   ├── alertmanager/
│   │   └── alertmanager.yml     Notifications
│   └── grafana/
│       ├── datasources/
│       │   └── datasources.yml  Prometheus, PostgreSQL
│       └── dashboards/
│           └── dashboards.yml   Dashboard provisioning
│
└── 📂 workflows/                 ← n8n workflows
    ├── AML_CHECK_example.json        Проверка транзакций
    ├── UPDATE_BLACKLISTS_example.json  Обновление списков
    └── AML_HEARTBEAT_example.json    Мониторинг системы
```

---

## 🎓 Обучающие пути

### Путь 1: "Хочу быстро запустить"

```
1. START_HERE.md (2 мин)
   ↓
2. docs/QUICK_START.md (5 мин)
   ↓
3. Готово! ✅
```

**Время**: 10 минут  
**Результат**: Работающая система локально

---

### Путь 2: "Хочу полную настройку" ⭐ РЕКОМЕНДУЕТСЯ

```
1. START_HERE.md (2 мин)
   ↓
2. INSTALLATION.md (20-30 мин)
   ├─ Установка платформы
   ├─ Настройка API ключей
   └─ Импорт workflows
   ↓
3. docs/NEXT_STEPS.md (10 мин)
   └─ Интеграция с ботом
   ↓
4. Production Ready! 🎉
```

**Время**: 30-40 минут  
**Результат**: Полностью настроенная production система

---

### Путь 3: "Хочу понять все детально"

```
1. START_HERE.md (2 мин)
   ↓
2. README.md (10 мин)
   ↓
3. DEPLOYMENT_GUIDE.md (30 мин)
   ↓
4. docs/SETUP_API_KEYS.md (15 мин)
   ↓
5. docs/IMPORT_WORKFLOWS.md (15 мин)
   ↓
6. docs/SECURITY.md (15 мин)
   ↓
7. docs/NEXT_STEPS.md (10 мин)
   ↓
8. Expert Level! 🎓
```

**Время**: 1.5-2 часа  
**Результат**: Глубокое понимание системы

---

## 🔍 Справочник по командам

### Установка:
```bash
sudo ./scripts/deploy.sh          # Полная установка
./scripts/generate-secrets.sh     # Генерация секретов
```

### Управление:
```bash
docker-compose up -d              # Запуск
docker-compose down               # Остановка
docker-compose restart            # Перезапуск
docker-compose ps                 # Статус
docker-compose logs -f            # Логи
```

### Мониторинг:
```bash
./scripts/monitor.sh              # Health check
./scripts/monitor.sh -c           # Continuous mode
docker stats                      # Resource usage
```

### Тестирование:
```bash
./scripts/test-api.sh             # API тесты
./scripts/test-api-keys.sh        # Проверка ключей
curl http://localhost:5678/healthz  # Quick check
```

### Обслуживание:
```bash
./scripts/backup.sh               # Создать бэкап
./scripts/restore.sh backup.gz    # Восстановить
./scripts/update.sh               # Обновить систему
```

### База данных:
```bash
# Подключение
docker exec -it aml-postgres psql -U aml_admin -d aml_platform_prod

# Проверка таблиц
\dt aml.*

# Последние транзакции
SELECT * FROM aml.transaction_log ORDER BY created_at DESC LIMIT 10;
```

---

## 🎯 Быстрые ссылки

### Интерфейсы (после установки):

- **n8n Dashboard**: http://localhost:5678
- **Grafana**: http://localhost:3000
- **Prometheus**: http://localhost:9090
- **Alertmanager**: http://localhost:9093
- **Traefik**: http://localhost:8080

### API Endpoints:

- **AML Check**: `POST http://localhost:5678/webhook/aml-check`
- **Health**: `GET http://localhost:5678/healthz`
- **Metrics**: `GET http://localhost:5678/metrics`

---

## 📖 Глоссарий

| Термин | Описание |
|--------|----------|
| **AML** | Anti-Money Laundering - противодействие отмыванию денег |
| **WORM** | Write Once Read Many - неизменяемое хранение данных |
| **OFAC** | Office of Foreign Assets Control - санкционные списки США |
| **KYC** | Know Your Customer - знай своего клиента |
| **P2P** | Peer-to-Peer - прямые сделки между пользователями |
| **n8n** | Workflow automation tool - оркестратор процессов |
| **Traefik** | Reverse proxy и load balancer |
| **WORM Log** | Неизменяемый лог транзакций для compliance |

---

## ⚡ Частые вопросы (FAQ)

### Q: Сколько времени займет установка?
**A**: 5-30 минут в зависимости от выбранного пути

### Q: Нужен ли домен для работы?
**A**: Нет, можно работать на localhost. Домен нужен только для SSL в production

### Q: Обязательно ли настраивать API ключи?
**A**: Telegram и ChainAbuse - обязательно. Остальные - опционально

### Q: Можно ли использовать на Windows?
**A**: Нет, только Linux (Ubuntu 22.04/24.04). Но можно через WSL2 для тестирования

### Q: Сколько стоит использование?
**A**: Платформа бесплатна. Платить нужно только за:
- Сервер (от $20/месяц)
- Опциональные API (Arkham, Nansen - от $150/месяц)
- Telegram/Email - бесплатно

### Q: Как обновить систему?
**A**: `./scripts/update.sh --with-backup`

### Q: Что делать при ошибке?
**A**: См. [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - раздел Troubleshooting

---

## 🏆 Ключевые фичи системы

### 💎 Уникальные возможности:

1. **WORM Logging** - blockchain-like integrity с хешами
2. **Self-Learning** - ML-ready архитектура для fraud detection
3. **Explainable AI** - понятные объяснения решений
4. **Multi-source Intelligence** - OFAC + ChainAbuse + custom
5. **Real-time Monitoring** - Prometheus + Grafana + Alerts

### 🚀 Production-ready:

- Автоматизация установки (1 команда)
- SSL/TLS из коробки (Let's Encrypt)
- Мониторинг и алерты настроены
- Бэкапы и восстановление
- Security best practices
- Полная документация

---

## 📞 Поддержка

### Самопомощь (99% вопросов):
1. Читайте соответствующую документацию из списка выше
2. Используйте search (Ctrl+F) в документах
3. Проверяйте логи: `docker-compose logs -f`

### Если не помогло:
- **GitHub Issues**: создайте issue с описанием проблемы
- **Email**: support@aml-platform.com
- **Telegram**: @aml_platform_support

---

## 🎉 Готовы начать?

### Выберите ваш путь:

**🏃 Express**: [docs/QUICK_START.md](docs/QUICK_START.md)  
**👨‍💼 Standard**: [INSTALLATION.md](INSTALLATION.md) ⭐ **Рекомендуется**  
**🎓 Detailed**: [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)  

---

**Успехов с AML Risk Platform! 🚀**

*Этот индекс - ваша карта по всему проекту. Добавьте в закладки!*
