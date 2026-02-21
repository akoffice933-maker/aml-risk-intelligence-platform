# 🎯 AML Risk Platform 2026 - Начните здесь!

## 👋 Добро пожаловать!

Это **AML Risk Intelligence Platform** - enterprise-grade система для мониторинга рисков P2P транзакций.

---

## 🗺️ Навигация по документации

### 🚀 Быстрый старт (5 минут)

Хотите быстро запустить систему?

➡️ **[QUICK_START.md](docs/QUICK_START.md)**

Одна команда - и все готово!

---

### 📖 Полное руководство (30-60 минут)

Нужна детальная установка с объяснениями?

➡️ **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)**

Пошаговое руководство со всеми деталями.

---

### 🔧 Пошаговая настройка

Выберите ваш текущий этап:

#### ✅ Этап 1: Установка платформы
Если еще не установлена:
- **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** - полное руководство
- **[docs/QUICK_START.md](docs/QUICK_START.md)** - быстрый вариант

#### ✅ Этап 2: Настройка API ключей
После установки настройте интеграции:
- **[docs/SETUP_API_KEYS.md](docs/SETUP_API_KEYS.md)** - получение всех ключей

#### ✅ Этап 3: Импорт workflows в n8n
Импорт и настройка workflows:
- **[docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md)** - детальная инструкция

#### ✅ Этап 4: Интеграция с вашим ботом
Подключение к существующей системе:
- **[docs/NEXT_STEPS.md](docs/NEXT_STEPS.md)** - примеры интеграции

---

## 📚 Справочная документация

### По темам:

| Тема | Документ | Для кого |
|------|----------|----------|
| **API** | [docs/API.md](docs/API.md) | Разработчики |
| **Безопасность** | [docs/SECURITY.md](docs/SECURITY.md) | Security team |
| **Архитектура** | [README.md](README.md) | Архитекторы |
| **Итоги проекта** | [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) | Менеджеры |

---

## 🛠️ Утилиты и скрипты

### Основные команды:

```bash
# Установка
sudo ./scripts/deploy.sh

# Мониторинг
./scripts/monitor.sh

# Бэкап
./scripts/backup.sh

# Тестирование API
./scripts/test-api.sh

# Проверка API ключей
./scripts/test-api-keys.sh

# Обновление системы
./scripts/update.sh --with-backup
```

---

## 🎯 Типичные сценарии использования

### Сценарий 1: Первая установка

```bash
# 1. Скачать проект
git clone <repo-url> && cd aml-platform

# 2. Запустить установку
sudo ./scripts/deploy.sh

# 3. Настроить API ключи
nano .env  # добавить TELEGRAM_BOT_TOKEN, CHAINABUSE_API_KEY

# 4. Перезапустить
docker-compose restart n8n

# 5. Импортировать workflows
# Открыть http://localhost:5678 → Import workflows

# 6. Тестировать
./scripts/test-api.sh
```

**Время**: 15-30 минут

---

### Сценарий 2: У меня уже есть сервер с Docker

```bash
# 1. Клонировать проект
git clone <repo-url> && cd aml-platform

# 2. Сгенерировать секреты
./scripts/generate-secrets.sh

# 3. Запустить
docker-compose up -d

# 4. Проверить
./scripts/monitor.sh

# 5. Настроить workflows (см. docs/IMPORT_WORKFLOWS.md)
```

**Время**: 10-15 минут

---

### Сценарий 3: Нужен только API для проверки

```bash
# 1. Развернуть минимальную конфигурацию
docker-compose up -d postgres redis n8n

# 2. Импортировать только AML_CHECK workflow
# (см. docs/IMPORT_WORKFLOWS.md)

# 3. Тестировать
curl -X POST http://localhost:5678/webhook/aml-check \
  -H "Content-Type: application/json" \
  -d '{"transaction_id":"test","wallet_address":"0x742d...","amount":100,"currency":"USDT"}'
```

**Время**: 5 минут

---

## 🆘 Нужна помощь?

### По установке:
- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - раздел Troubleshooting
- `docker-compose logs -f` - просмотр логов
- `./scripts/monitor.sh` - проверка статуса

### По настройке:
- [docs/SETUP_API_KEYS.md](docs/SETUP_API_KEYS.md) - API ключи
- [docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md) - импорт workflows
- [docs/API.md](docs/API.md) - API документация

### По безопасности:
- [docs/SECURITY.md](docs/SECURITY.md) - security guide
- [.gitignore](.gitignore) - что не коммитить

---

## 📊 Структура проекта

```
📦 aml-platform/
│
├── 🚀 START_HERE.md              ← ВЫ ЗДЕСЬ
│
├── 📄 Основные документы
│   ├── README.md                  # Обзор проекта
│   ├── DEPLOYMENT_GUIDE.md        # Полная установка
│   ├── PROJECT_SUMMARY.md         # Итоги проекта
│   └── FILES_CREATED.md           # Список файлов
│
├── 📂 docs/                        # Детальная документация
│   ├── QUICK_START.md             # 5-минутный старт
│   ├── SETUP_API_KEYS.md          # Настройка API ключей ←
│   ├── IMPORT_WORKFLOWS.md        # Импорт workflows ←
│   ├── NEXT_STEPS.md              # Что делать дальше
│   ├── API.md                     # API справка
│   └── SECURITY.md                # Безопасность
│
├── 🐳 docker-compose.yml          # Конфигурация стека
├── 📝 env.example                 # Пример переменных
│
├── 📂 scripts/                     # Автоматизация
│   ├── deploy.sh                  # Установка
│   ├── test-api-keys.sh           # Тест API ключей ←
│   └── ...другие скрипты
│
├── 📂 config/                      # Конфигурации
│   ├── postgres/
│   ├── traefik/
│   ├── prometheus/
│   └── grafana/
│
└── 📂 workflows/                   # n8n workflows
    ├── AML_CHECK_example.json
    ├── UPDATE_BLACKLISTS_example.json
    └── AML_HEARTBEAT_example.json
```

---

## 🎯 Ваш путь к запуску

```
START_HERE.md (вы здесь)
    ↓
1️⃣ DEPLOYMENT_GUIDE.md или QUICK_START.md
    ↓
2️⃣ docs/SETUP_API_KEYS.md
    ↓
3️⃣ docs/IMPORT_WORKFLOWS.md
    ↓
4️⃣ docs/NEXT_STEPS.md
    ↓
🎉 Production Ready!
```

---

## ⚡ Express путь (для опытных)

```bash
# 1. Deploy
git clone <repo> && cd aml-platform
sudo ./scripts/deploy.sh

# 2. Configure API keys
nano .env  # Add TELEGRAM_BOT_TOKEN, CHAINABUSE_API_KEY
docker-compose restart n8n

# 3. Import workflows
# Open http://localhost:5678 → Import 3 workflows
# Configure PostgreSQL & Telegram credentials
# Activate all workflows

# 4. Test
./scripts/test-api.sh

# 5. Done! 🎉
```

**Время**: 15 минут для опытных DevOps

---

## 💡 Совет для начинающих

Если это ваш первый раз с Docker/n8n/AML системами:

1. Начните с **[QUICK_START.md](docs/QUICK_START.md)** - самый простой путь
2. Не пытайтесь понять все сразу
3. Запустите систему локально сначала
4. Протестируйте на тестовых данных
5. Только потом разворачивайте в production

---

## 🎓 Обучающие материалы

### Видео туториалы (создайте сами для команды):

1. **"Как установить AML Platform за 10 минут"**
2. **"Как импортировать workflows в n8n"**
3. **"Как читать AML отчеты"**
4. **"Что делать с Manual Review транзакциями"**

### Рекомендуемое чтение:

- n8n Documentation: https://docs.n8n.io/
- PostgreSQL Performance: https://pgtune.leopard.in.ua/
- Docker Best Practices: https://docs.docker.com/develop/dev-best-practices/
- AML Compliance: FinCEN guidance

---

## 📞 Поддержка

### Где искать ответы:

1. **Этот проект**:
   - README.md и документация в docs/
   - Комментарии в скриптах
   - Examples в workflows/

2. **Внешние ресурсы**:
   - n8n Community Forum
   - PostgreSQL Wiki
   - Docker Documentation

3. **Прямая поддержка**:
   - Email: support@aml-platform.com
   - Telegram: @aml_platform_support
   - Issues: GitHub repository

---

## 🌟 Следующая остановка:

### Если платформа НЕ установлена:
➡️ **[DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md)** или **[docs/QUICK_START.md](docs/QUICK_START.md)**

### Если платформа УЖЕ установлена:
➡️ **[docs/SETUP_API_KEYS.md](docs/SETUP_API_KEYS.md)** → настройка ключей  
➡️ **[docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md)** → импорт workflows

---

**Удачи! 🚀**

*Если что-то непонятно - загляните в соответствующий раздел документации.*  
*Все инструкции написаны максимально подробно с примерами.*
