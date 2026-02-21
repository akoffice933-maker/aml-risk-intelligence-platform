# 🎯 ВАШ ПЛАН ДЕЙСТВИЙ - Настройка API и импорт workflows

## 📌 Для вас лично

Вы попросили:
1. ✅ Настроить API ключи (Telegram, Chainabuse, etc)
2. ✅ Импортировать workflows в n8n

**Это руководство специально для вашего запроса!**

---

## 🚀 ЧАСТЬ 1: Настройка API ключей (10-15 минут)

### Шаг 1.1: Создание Telegram бота (5 минут)

#### 1️⃣ Откройте Telegram на телефоне или компьютере

#### 2️⃣ Найдите **@BotFather** и отправьте:
```
/newbot
```

#### 3️⃣ Введите имя бота:
```
AML Risk Platform Bot
```

#### 4️⃣ Введите username (должен заканчиваться на _bot):
```
aml_risk_platform_bot
```

#### 5️⃣ BotFather вернет вам **токен**:
```
123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567
```

**📝 СОХРАНИТЕ ЭТОТ ТОКЕН!** Скопируйте в блокнот.

#### 6️⃣ Получите Chat ID:

**Вариант А (быстрый):**
- Найдите бота **@userinfobot**
- Отправьте `/start`
- Он пришлет ваш ID: `123456789`

**Вариант Б (для группы):**
- Создайте группу в Telegram
- Добавьте вашего бота в группу
- Добавьте **@RawDataBot** в группу
- Он покажет ID группы (будет отрицательным: `-1001234567890`)
- Удалите @RawDataBot

**📝 СОХРАНИТЕ CHAT ID!**

#### 7️⃣ Тест (опционально):
```bash
curl -X POST "https://api.telegram.org/bot123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567/sendMessage" \
  -d "chat_id=123456789" \
  -d "text=✅ Тест успешен!"
```

✅ **Готово!** У вас есть:
- `TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567`
- `TELEGRAM_ALERTS_CHAT_ID=123456789`

---

### Шаг 1.2: Регистрация на ChainAbuse (5 минут)

#### 1️⃣ Откройте в браузере:
```
https://www.chainabuse.com/register
```

#### 2️⃣ Заполните форму регистрации:
- **Email**: ваш email
- **Password**: придумайте надежный пароль
- **Company**: можно указать любое название

#### 3️⃣ Подтвердите email

Откройте письмо от ChainAbuse и кликните на ссылку подтверждения.

#### 4️⃣ Получите API ключ:

1. Войдите на https://www.chainabuse.com/
2. Перейдите в **Profile** → **API Keys**
3. Нажмите **"Generate New API Key"**
4. **ВАЖНО**: Скопируйте ключ сразу (показывается только один раз!)

Формат ключа:
```
chainabuse_1234567890abcdef1234567890abcdef
```

**📝 СОХРАНИТЕ КЛЮЧ!**

#### 5️⃣ Тест (опционально):
```bash
curl -H "Authorization: Bearer chainabuse_1234567890abcdef1234567890abcdef" \
  "https://api.chainabuse.com/v1/scams?limit=1"
```

✅ **Готово!** У вас есть:
- `CHAINABUSE_API_KEY=chainabuse_1234567890abcdef1234567890abcdef`

---

### Шаг 1.3: Добавление ключей в .env (2 минуты)

#### На Windows (перед копированием на сервер):

1. Откройте файл: `env.example`
2. Найдите секции TELEGRAM и EXTERNAL APIS
3. Вставьте ваши значения:

```bash
# ========== TELEGRAM ==========
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567
TELEGRAM_ALERTS_CHAT_ID=123456789

# ========== EXTERNAL APIS ==========
CHAINABUSE_API_KEY=chainabuse_1234567890abcdef1234567890abcdef
```

4. Сохраните как `.env` (скопируйте env.example → .env)

#### На Linux сервере (если уже скопировали проект):

```bash
cd /opt/aml-platform

# Редактировать .env
nano .env

# Найти секции TELEGRAM и EXTERNAL APIS
# Вставить ваши значения (из блокнота)
# Сохранить: Ctrl+O, Enter, Ctrl+X

# Перезапустить n8n
docker-compose restart n8n

# Проверить логи
docker-compose logs n8n | tail -20
```

---

### Шаг 1.4: Проверка API ключей (1 минута)

#### На Linux сервере:

```bash
# Сделать скрипт исполняемым
chmod +x scripts/test-api-keys.sh

# Запустить проверку
./scripts/test-api-keys.sh
```

#### Ожидаемый результат:

```
Testing Telegram Bot API... ✓ OK
Testing Telegram Chat ID... ✓ OK
Testing ChainAbuse API... ✓ OK

✅ Минимальная конфигурация готова для работы!
```

✅ **Часть 1 завершена!** API ключи настроены и работают.

---

## 📥 ЧАСТЬ 2: Импорт workflows в n8n (10-15 минут)

### Подготовка (если платформа еще не установлена):

```bash
# На Linux сервере:
cd /opt/aml-platform
chmod +x scripts/deploy.sh
sudo ./scripts/deploy.sh

# Дождаться завершения установки (5-10 минут)
```

---

### Шаг 2.1: Вход в n8n (1 минута)

#### 1️⃣ Откройте браузер и перейдите:

**Локально:**
```
http://localhost:5678
```

**На удаленном сервере:**
```
http://YOUR_SERVER_IP:5678
```

#### 2️⃣ Найдите пароль:

**На сервере выполните:**
```bash
cat /opt/aml-platform/CREDENTIALS.txt
```

Или на Windows откройте файл `CREDENTIALS.txt` после копирования с сервера.

**Учетные данные:**
- Username: `admin`
- Password: `[из CREDENTIALS.txt]`

#### 3️⃣ Войдите

При первом входе может появиться welcome screen - можете его пропустить (Skip).

---

### Шаг 2.2: Импорт Workflow #1 - AML_CHECK (3 минуты)

#### 1️⃣ Создание нового workflow:

- В левом меню нажмите **"Workflows"**
- Нажмите кнопку **"+"** (Add Workflow)

#### 2️⃣ Импорт из файла:

- В правом верхнем углу нажмите **"⋮"** (три точки)
- Выберите **"Import from File"**
- Нажмите **"Select File"**

#### 3️⃣ Выбор файла:

**Вариант A (локальный доступ к файлам):**
- Выберите файл: `workflows/AML_CHECK_example.json`

**Вариант B (если файлы на сервере):**
- На сервере: `cat workflows/AML_CHECK_example.json`
- Скопируйте содержимое
- Создайте файл на Windows и загрузите через n8n

#### 4️⃣ Импорт:

- Нажмите **"Import"**
- Workflow появится на canvas с 10 узлами

✅ **Workflow импортирован!** Вы должны видеть узлы:
- Webhook Trigger
- Validate & Parse Input
- Check Blacklist
- Velocity Check
- Calculate Risk Score
- Save to WORM Log
- Send Response
- Is High Risk?
- Send Telegram Alert

---

### Шаг 2.3: Настройка PostgreSQL Credential (3 минуты)

#### 1️⃣ Выбор узла:

Кликните на узел **"Check Blacklist"** (желтого цвета, с иконкой базы данных)

#### 2️⃣ Создание credential:

В поле **"Credential for PostgreSQL"**:
- Нажмите выпадающий список
- Выберите **"Create New"**

#### 3️⃣ Заполнение формы:

```
Credential Name: PostgreSQL-AML

Host: postgres          ← ВАЖНО: именно "postgres", не "localhost"!
Port: 5432
Database: aml_platform_prod
User: aml_admin
Password: [найти в CREDENTIALS.txt в секции PostgreSQL]
SSL: Disabled           ← Для локальной установки
```

#### 4️⃣ Сохранение:

- Нажмите **"Save"** внизу формы
- Credential появится в списке

#### 5️⃣ Тест подключения:

- Убедитесь что credential выбран в узле
- Нажмите **"Execute Node"** под узлом
- Если подключение успешно - увидите результаты запроса (может быть пусто - это нормально)

#### 6️⃣ Применение ко всем PostgreSQL узлам:

В этом workflow есть еще 2 узла с PostgreSQL:
- **"Velocity Check"** - выберите credential "PostgreSQL-AML"
- **"Save to WORM Log"** - выберите credential "PostgreSQL-AML"

---

### Шаг 2.4: Настройка Telegram Credential (2 минуты)

#### 1️⃣ Выбор узла:

Кликните на узел **"Send Telegram Alert"** (внизу справа)

#### 2️⃣ Создание credential:

В поле **"Credential for Telegram"**:
- Нажмите выпадающий список
- Выберите **"Create New"**

#### 3️⃣ Заполнение формы:

```
Credential Name: Telegram Bot
Access Token: [вставьте ваш TELEGRAM_BOT_TOKEN]
```

Формат: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567`

#### 4️⃣ Сохранение:

Нажмите **"Save"**

#### 5️⃣ Настройка Chat ID:

В узле **"Send Telegram Alert"** найдите поле **"Chat ID"**:
- Кликните на поле
- Включите **"Expression"** (иконка шестеренки справа)
- Вставьте: `{{ $env.TELEGRAM_ALERTS_CHAT_ID }}`

Это возьмет Chat ID из переменных окружения.

---

### Шаг 2.5: Сохранение и активация workflow (1 минута)

#### 1️⃣ Дайте название:

В верхнем левом углу введите:
```
AML Transaction Check
```

#### 2️⃣ Сохраните:

Нажмите **"Save"** в правом верхнем углу.

#### 3️⃣ Активируйте:

В правом верхнем углу найдите переключатель **"Active"**:
- Переключите в положение **ON**
- Переключатель станет синим
- Появится уведомление "Workflow activated"

#### 4️⃣ Webhook URL:

После активации вверху workflow появится URL:
```
http://localhost:5678/webhook/aml-check
```

**📝 СОХРАНИТЕ ЭТОТ URL** - он понадобится для интеграции с ботом!

✅ **Workflow #1 готов!**

---

### Шаг 2.6: Импорт Workflow #2 - UPDATE_BLACKLISTS (3 минуты)

#### Повторите процесс импорта:

1. **Workflows** → **"+"** → **"⋮"** → **"Import from File"**
2. Выберите: `workflows/UPDATE_BLACKLISTS_example.json`
3. Нажмите **"Import"**

#### Настройка credentials:

**PostgreSQL:**
- Во всех PostgreSQL узлах выберите credential **"PostgreSQL-AML"** (уже созданный)

**Telegram:**
- В узле **"Send Telegram Notification"** выберите **"Telegram Bot"** credential
- Chat ID: `{{ $env.TELEGRAM_ALERTS_CHAT_ID }}`

**ChainAbuse (новый!):**
- Кликните на узел **"Fetch ChainAbuse"**
- В секции **Authentication** выберите **"Header Auth"**
- **Create New Credential**:
  ```
  Credential Name: ChainAbuse API
  Name: Authorization
  Value: Bearer chainabuse_1234567890abcdef... (ваш полный ключ)
  ```
- Сохраните

#### Сохраните и активируйте:

- Название: `Blacklist Auto-Update`
- **Save**
- **Active** → ON

✅ **Workflow #2 готов!**

---

### Шаг 2.7: Импорт Workflow #3 - AML_HEARTBEAT (3 минуты)

#### Импорт:

1. **Workflows** → **"+"** → **"⋮"** → **"Import from File"**
2. Выберите: `workflows/AML_HEARTBEAT_example.json`
3. **Import**

#### Настройка credentials:

- PostgreSQL узлы: выберите **"PostgreSQL-AML"**
- Telegram узел: выберите **"Telegram Bot"**
- Chat ID: `{{ $env.TELEGRAM_ALERTS_CHAT_ID }}`

#### Сохраните и активируйте:

- Название: `System Heartbeat Monitor`
- **Save**
- **Active** → ON

✅ **Workflow #3 готов!**

---

## ✅ Проверка что все работает (5 минут)

### Тест 1: Проверка активных workflows

#### В n8n:

1. Перейдите в **"Workflows"** (левое меню)
2. Должны быть активны (зеленая точка):
   - ✅ AML Transaction Check
   - ✅ Blacklist Auto-Update
   - ✅ System Heartbeat Monitor

---

### Тест 2: Тестовый запрос к API

#### На сервере или в терминале:

```bash
curl -X POST http://localhost:5678/webhook/aml-check \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test_setup_001",
    "wallet_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
    "amount": 500.00,
    "currency": "USDT",
    "network": "ethereum"
  }'
```

#### Ожидаемый ответ:

```json
{
  "transaction_id": "test_setup_001",
  "risk_score": 15,
  "risk_level": "VERY_LOW",
  "decision": "APPROVE",
  "explanation": [
    "Risk Score: 15/100",
    "Risk Level: VERY_LOW"
  ],
  "triggered_rules": [],
  "recommendations": ["Approve transaction"],
  "evidence": {
    "blacklist_match": false,
    "velocity_count": 0,
    "amount_flag": false
  },
  "transaction_log_id": 1,
  "processing_time_ms": 324
}
```

✅ **Если получили такой ответ - API работает!**

---

### Тест 3: Проверка Telegram уведомлений

#### Подождите 5-10 минут

Workflow **"System Heartbeat Monitor"** запускается каждые 5 минут.

В ваш Telegram должно прийти сообщение:
```
✅ AML Platform Heartbeat
Status: HEALTHY

Services:
PostgreSQL: UP
Redis: UP
Prometheus: UP

Transactions (24h):
Total: 1
Last Hour: 1
Blocked: 0
Avg Risk: 15

[timestamp]
```

✅ **Если сообщение пришло - интеграция работает!**

---

### Тест 4: Проверка UPDATE_BLACKLISTS

#### Ручной запуск workflow:

1. В n8n откройте workflow **"Blacklist Auto-Update"**
2. Нажмите **"Execute Workflow"** внизу
3. Дождитесь завершения (30-60 секунд)
4. Все узлы должны стать зелеными (✓)

#### В Telegram придет отчет:

```
📋 Blacklist Update Complete

OFAC_SDN:
  Total: 123
  Active: 123
  Updated: 2026-01-24 12:00:00

CHAINABUSE:
  Total: 5678
  Active: 5678
  Updated: 2026-01-24 12:00:00

✅ Update completed successfully
```

✅ **Если отчет пришел - все работает!**

---

## 🎉 ГОТОВО! Все настроено!

### ✅ Что у вас теперь есть:

- ✅ Telegram бот создан и подключен
- ✅ ChainAbuse API ключ получен и работает
- ✅ Все ключи добавлены в .env
- ✅ 3 workflows импортированы в n8n
- ✅ PostgreSQL credential настроен
- ✅ Telegram credential настроен
- ✅ ChainAbuse credential настроен
- ✅ Все workflows активированы
- ✅ API протестирован и работает
- ✅ Telegram уведомления приходят

---

## 🚀 Следующие шаги

### 1. Интеграция с вашим P2P ботом

Теперь можно отправлять реальные транзакции на проверку!

**API Endpoint:**
```
POST http://YOUR_SERVER:5678/webhook/aml-check
```

**Примеры кода:**

См. [docs/NEXT_STEPS.md](docs/NEXT_STEPS.md) - там примеры для:
- Python
- Node.js
- PHP

---

### 2. Настройка дополнительных API (опционально)

Если хотите добавить:

**Arkham Intelligence:**
- Для enrichment данных крупных адресов
- См. [docs/SETUP_API_KEYS.md](docs/SETUP_API_KEYS.md) - раздел Arkham

**Covalent:**
- Для multi-chain support
- См. [docs/SETUP_API_KEYS.md](docs/SETUP_API_KEYS.md) - раздел Covalent

**Nansen:**
- Для профессиональной аналитики (платно)
- См. [docs/SETUP_API_KEYS.md](docs/SETUP_API_KEYS.md) - раздел Nansen

---

### 3. Настройка мониторинга

```bash
# Проверка системы
./scripts/monitor.sh

# Открыть Grafana
http://localhost:3000
Login: admin / [из CREDENTIALS.txt]

# Импортировать готовые дашборды:
# - PostgreSQL: ID 9628
# - Redis: ID 11835
# - Docker: ID 893
```

---

## 📋 Checklist завершения

Отметьте что сделали:

### API ключи:
- [x] Telegram бот создан через @BotFather
- [x] Chat ID получен через @userinfobot
- [x] ChainAbuse аккаунт создан
- [x] ChainAbuse API ключ получен
- [x] Ключи добавлены в .env файл
- [x] n8n перезапущен
- [x] Тест API ключей пройден (`./scripts/test-api-keys.sh`)

### Workflows:
- [x] n8n открыт в браузере
- [x] AML_CHECK workflow импортирован
- [x] UPDATE_BLACKLISTS workflow импортирован
- [x] AML_HEARTBEAT workflow импортирован
- [x] PostgreSQL credential создан и настроен
- [x] Telegram credential создан и настроен
- [x] ChainAbuse credential создан и настроен
- [x] Все 3 workflows активированы (синий переключатель)

### Тестирование:
- [x] Тест API прошел успешно (curl запрос)
- [x] Telegram уведомление получено
- [x] Транзакция сохранилась в БД
- [x] UPDATE_BLACKLISTS выполнился успешно
- [x] Отчет от HEARTBEAT получен

---

## 🎊 Поздравляем!

**Вы успешно настроили все API и импортировали workflows!**

AML Platform полностью готова к использованию.

---

## 📞 Дополнительная помощь

### Если что-то не получилось:

**Telegram не работает:**
- См. [docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md) - раздел Troubleshooting
- Проверьте токен и Chat ID

**PostgreSQL не подключается:**
- Убедитесь Host = `postgres` (не localhost!)
- Проверьте пароль из CREDENTIALS.txt
- Проверьте что контейнер запущен: `docker ps | grep postgres`

**ChainAbuse возвращает 401:**
- Проверьте формат: `Bearer chainabuse_...`
- Убедитесь что ключ скопирован полностью
- Проверьте лимиты на dashboard ChainAbuse

**Workflow не активируется:**
- Проверьте что все credentials настроены
- Исправьте ошибки в узлах (красные точки)
- Попробуйте сохранить и активировать снова

### Детальный troubleshooting:

- [docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md) - полный troubleshooting
- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - общие проблемы

---

## 🚀 Что дальше?

См. [docs/NEXT_STEPS.md](docs/NEXT_STEPS.md) для:
- Интеграции с P2P ботом
- Настройки правил AML
- Создания дашбордов
- Обучения команды

---

**Успехов! 🎉**

*У вас теперь работающая enterprise-grade AML система!*
