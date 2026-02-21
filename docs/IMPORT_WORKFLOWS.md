# 🔄 Импорт n8n Workflows для AML Platform

## 📋 Оглавление

1. [Подготовка](#подготовка)
2. [Вход в n8n](#вход-в-n8n)
3. [Импорт workflows](#импорт-workflows)
4. [Настройка Credentials](#настройка-credentials)
5. [Активация workflows](#активация-workflows)
6. [Тестирование](#тестирование)
7. [Troubleshooting](#troubleshooting)

---

## 🎯 Подготовка

### Что нужно перед началом:

1. ✅ AML Platform развернута и работает
2. ✅ API ключи настроены в `.env` (см. [SETUP_API_KEYS.md](SETUP_API_KEYS.md))
3. ✅ Доступ к n8n dashboard

### Проверка готовности:

```bash
# Проверка, что n8n запущен
docker ps | grep n8n

# Проверка доступности
curl http://localhost:5678/healthz
```

---

## 🚪 Вход в n8n

### Шаг 1: Открыть n8n Dashboard

Откройте браузер и перейдите на:
```
http://localhost:5678
```

Или для production (с настроенным SSL):
```
https://aml.yourdomain.com
```

### Шаг 2: Ввести учетные данные

Найдите пароль в файле `CREDENTIALS.txt`:

```bash
cat CREDENTIALS.txt | grep -A 3 "n8n"
```

**Данные для входа:**
- Username: `admin`
- Password: `<из CREDENTIALS.txt>`

### Шаг 3: Первый вход

При первом входе n8n может попросить:
1. Подтвердить email (пропустите для локальной установки)
2. Выбрать use case (выберите "Other")
3. Пройти welcome tour (можно skip)

---

## 📥 Импорт workflows

У нас есть 3 workflow для импорта:

1. **AML_CHECK** - основная проверка транзакций
2. **UPDATE_BLACKLISTS** - обновление черных списков
3. **AML_HEARTBEAT** - мониторинг системы

### Импорт Workflow #1: AML_CHECK

#### Шаг 1: Открыть меню импорта

1. В левом меню нажмите **"Workflows"**
2. Нажмите кнопку **"+"** (Add Workflow)
3. В правом верхнем углу нажмите **"⋮"** (три точки)
4. Выберите **"Import from File"**

#### Шаг 2: Выбрать файл

1. Нажмите **"Select File"** или перетащите файл
2. Найдите: `workflows/AML_CHECK_example.json`
3. Нажмите **"Import"**

#### Шаг 3: Проверить импорт

После импорта вы увидите canvas с узлами:
- Webhook Trigger
- Validate & Parse Input
- Check Blacklist
- Velocity Check
- Calculate Risk Score
- Save to WORM Log
- Send Response
- Is High Risk?
- Send Telegram Alert

✅ Если все узлы видны - импорт успешен!

### Импорт Workflow #2: UPDATE_BLACKLISTS

Повторите те же шаги для файла:
```
workflows/UPDATE_BLACKLISTS_example.json
```

**Узлы этого workflow:**
- Schedule Every Hour
- Fetch OFAC SDN List
- Fetch ChainAbuse
- Parse OFAC Data
- Parse ChainAbuse Data
- Merge All Lists
- Upsert to Blacklist
- Deactivate Old Entries
- Get Update Statistics
- Format Report
- Send Telegram Notification

### Импорт Workflow #3: AML_HEARTBEAT

Повторите для файла:
```
workflows/AML_HEARTBEAT_example.json
```

**Узлы этого workflow:**
- Every 5 Minutes
- Transaction Statistics
- Blacklist Statistics
- Wallet Statistics
- Check PostgreSQL
- Check Redis
- Check Prometheus
- Compile Health Report
- Save Health Log
- Need Alert?
- Format Alert Message
- Send Telegram Alert

---

## 🔐 Настройка Credentials

После импорта workflows нужно настроить credentials для подключения к сервисам.

### Credential #1: PostgreSQL

#### Создание PostgreSQL credential:

1. Откройте любой workflow с PostgreSQL узлами
2. Кликните на узел **"Check Blacklist"** (или любой с PostgreSQL)
3. В поле **Credential for PostgreSQL** нажмите **"Create New"**
4. Заполните форму:

```
Credential Name: PostgreSQL-AML
Host: postgres
Port: 5432
Database: aml_platform_prod
User: aml_admin
Password: <из .env файла: DB_PASSWORD>
SSL: Disabled (для локальной установки)
```

5. Нажмите **"Save"**

#### Применение credential:

1. В каждом узле PostgreSQL выберите созданный credential
2. Нажмите **"Execute Node"** для проверки подключения
3. Если подключение успешно - увидите результаты запроса

### Credential #2: Telegram Bot

#### Создание Telegram credential:

1. Откройте workflow **AML_CHECK**
2. Кликните на узел **"Send Telegram Alert"**
3. В поле **Credential for Telegram** нажмите **"Create New"**
4. Заполните форму:

```
Credential Name: Telegram Bot
Access Token: <из .env: TELEGRAM_BOT_TOKEN>
```

Формат токена: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567`

5. Нажмите **"Save"**

#### Применение во всех workflows:

Telegram credential нужен в:
- ✅ AML_CHECK → Send Telegram Alert
- ✅ UPDATE_BLACKLISTS → Send Telegram Notification
- ✅ AML_HEARTBEAT → Send Telegram Alert

Для каждого узла:
1. Выберите созданный credential из списка
2. В поле **Chat ID** вставьте: `{{ $env.TELEGRAM_ALERTS_CHAT_ID }}`

### Credential #3: HTTP Header Auth (для ChainAbuse)

#### Создание ChainAbuse credential:

1. Откройте workflow **UPDATE_BLACKLISTS**
2. Кликните на узел **"Fetch ChainAbuse"**
3. В секции **Authentication** выберите **"Header Auth"**
4. Нажмите **"Create New Credential"**
5. Заполните:

```
Credential Name: ChainAbuse API
Name: Authorization
Value: Bearer <ваш CHAINABUSE_API_KEY>
```

Пример: `Bearer chainabuse_1234567890abcdef1234567890abcdef`

6. Нажмите **"Save"**

### Credential #4: HTTP Header Auth (для Arkham) - опционально

Если используете Arkham Intelligence:

```
Credential Name: Arkham API
Name: API-Key
Value: <ваш ARKHAM_API_KEY>
```

---

## 🔧 Детальная настройка каждого Workflow

### Workflow 1: AML_CHECK (основной)

#### Узел: Webhook Trigger

**Важно настроить:**
- **Path**: `aml-check` (не менять!)
- **HTTP Method**: POST
- **Authentication**: None (или Basic Auth если нужно)

**Webhook URL будет:**
```
http://localhost:5678/webhook/aml-check
```

или для production:
```
https://aml.yourdomain.com/webhook/aml-check
```

#### Узел: Check Blacklist

Убедитесь, что:
- ✅ PostgreSQL credential выбран
- ✅ Query параметры корректны
- ✅ Test execution проходит успешно

#### Узел: Send Telegram Alert

Настройте:
- ✅ Telegram credential
- ✅ Chat ID: `{{ $env.TELEGRAM_ALERTS_CHAT_ID }}`
- ✅ Parse Mode: MarkdownV2 или Markdown

---

### Workflow 2: UPDATE_BLACKLISTS

#### Узел: Schedule Every Hour

**Настройка расписания:**
- **Trigger Interval**: Hours
- **Hours**: 1 (каждый час)

Или настройте по своему усмотрению:
- Каждые 30 минут
- Каждые 6 часов
- Daily в определенное время

#### Узел: Fetch OFAC SDN List

URL уже настроен:
```
https://www.treasury.gov/ofac/downloads/sdn.csv
```

**Проблема?** Если OFAC блокирует запросы:
- Используйте VPN
- Скачайте файл вручную и разместите на своем сервере
- Измените URL в узле

#### Узел: Fetch ChainAbuse

Проверьте:
- ✅ URL: `https://api.chainabuse.com/v1/scams?limit=1000`
- ✅ Authentication: Header Auth credential
- ✅ Timeout: 30000ms

---

### Workflow 3: AML_HEARTBEAT

#### Узел: Every 5 Minutes

**Настройка:**
- **Trigger Interval**: Minutes
- **Minutes**: 5

Можно изменить на:
- Каждую минуту (для активного мониторинга)
- Каждые 15 минут (для экономии ресурсов)

#### Узлы проверки сервисов

**Check PostgreSQL, Redis, Prometheus:**

Эти узлы делают HTTP запросы для проверки доступности.

Если сервис не отвечает - это нормально при первом запуске!

---

## ✅ Активация Workflows

После настройки credentials:

### Шаг 1: Сохранить workflows

1. Для каждого workflow нажмите **"Save"** в правом верхнем углу
2. Дайте понятное имя:
   - `AML Transaction Check`
   - `Blacklist Auto-Update`
   - `System Heartbeat Monitor`

### Шаг 2: Активировать

1. В каждом workflow найдите переключатель **"Active"** (правый верхний угол)
2. Переключите в положение **ON** (синий цвет)
3. Вы увидите уведомление: "Workflow activated"

### Проверка активных workflows:

1. Перейдите в **"Workflows"** в левом меню
2. Активные workflows будут помечены зеленой точкой
3. Должны быть активны все 3 workflow

---

## 🧪 Тестирование

### Тест 1: AML_CHECK workflow

#### Ручной тест через curl:

```bash
curl -X POST http://localhost:5678/webhook/aml-check \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test_001",
    "wallet_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
    "amount": 100.50,
    "currency": "USDT",
    "network": "ethereum"
  }'
```

**Ожидаемый ответ:**
```json
{
  "transaction_id": "test_001",
  "risk_score": 15,
  "risk_level": "VERY_LOW",
  "decision": "APPROVE",
  "explanation": [
    "Risk Score: 15/100",
    "Risk Level: VERY_LOW"
  ],
  "processing_time_ms": 324
}
```

#### Тест через n8n:

1. Откройте workflow **AML Transaction Check**
2. Нажмите **"Execute Workflow"** внизу
3. В узле **Webhook Trigger** нажмите **"Listen for Test Event"**
4. Отправьте curl запрос (команда выше)
5. Проверьте, что все узлы выполнились успешно (зеленые галочки)

### Тест 2: UPDATE_BLACKLISTS workflow

#### Ручной запуск:

1. Откройте workflow **Blacklist Auto-Update**
2. Нажмите **"Execute Workflow"**
3. Дождитесь завершения (может занять 30-60 секунд)
4. Проверьте Telegram - должно прийти уведомление с статистикой

#### Проверка в БД:

```bash
docker exec -it aml-postgres psql -U aml_admin -d aml_platform_prod

# В psql:
SELECT source, COUNT(*), MAX(updated_at) 
FROM aml.blacklist 
WHERE is_active = TRUE 
GROUP BY source;
```

Должны быть записи от OFAC_SDN и CHAINABUSE.

### Тест 3: AML_HEARTBEAT workflow

#### Ручной запуск:

1. Откройте workflow **System Heartbeat Monitor**
2. Нажмите **"Execute Workflow"**
3. Проверьте узлы - все должны выполниться
4. Проверьте Telegram - придет отчет о статусе системы

---

## 🎨 Кастомизация Workflows

### Изменение частоты проверок:

**UPDATE_BLACKLISTS:**
```
Сейчас: каждый час
Можно: каждые 6 часов, daily
```

**AML_HEARTBEAT:**
```
Сейчас: каждые 5 минут
Можно: каждую минуту, каждые 15 минут
```

### Добавление новых правил AML:

В workflow **AML_CHECK** → узел **Calculate Risk Score**:

1. Кликните на узел
2. Нажмите **"Edit Code"**
3. Добавьте новые условия:

```javascript
// Пример: Проверка на круглые суммы (подозрительно)
if (input.amount % 1000 === 0 && input.amount >= 5000) {
  risk_score += 25;
  risk_factors.push(`Suspicious round amount: ${input.amount}`);
  triggered_rules.push('ROUND_AMOUNT_SUSPICIOUS');
}

// Пример: Проверка времени (ночные транзакции подозрительны)
const hour = new Date(input.timestamp).getHours();
if (hour >= 0 && hour <= 5) {
  risk_score += 15;
  risk_factors.push(`Night-time transaction: ${hour}:00`);
  triggered_rules.push('NIGHT_TIME');
}
```

4. Сохраните и протестируйте

### Добавление новых источников blacklist:

В workflow **UPDATE_BLACKLISTS**:

1. Добавьте новый узел **HTTP Request**
2. Настройте URL нового источника
3. Добавьте узел **Code** для парсинга
4. Подключите к узлу **Merge All Lists**

---

## 🔍 Мониторинг Workflows

### Просмотр истории выполнений:

1. Перейдите в **"Executions"** в левом меню
2. Увидите список всех запусков workflows
3. Кликните на любой для детального просмотра

### Фильтры:

- **Status**: Success / Error / Waiting
- **Workflow**: выберите конкретный workflow
- **Date Range**: последние 24h, 7d, 30d

### Отладка ошибок:

1. Найдите failed execution (красная точка)
2. Кликните для открытия
3. Красный узел - где произошла ошибка
4. Кликните на узел → **"Output"** → **"Error"**
5. Исправьте проблему и запустите заново

---

## 🆘 Troubleshooting

### Проблема: "Workflow не активируется"

**Причины:**
- Не все credentials настроены
- Ошибка в узле

**Решение:**
1. Проверьте каждый узел - есть ли красная точка
2. Кликните на узел с ошибкой
3. Исправьте проблему (обычно это credentials)
4. Попробуйте активировать снова

---

### Проблема: "PostgreSQL connection failed"

**Ошибка:**
```
Connection to PostgreSQL failed
```

**Решение:**

1. Проверьте, что PostgreSQL запущен:
```bash
docker ps | grep postgres
```

2. Проверьте credential:
   - Host должен быть `postgres` (не localhost!)
   - Port: `5432`
   - Database: `aml_platform_prod`
   - User: `aml_admin`
   - Password: из .env

3. Тест подключения:
```bash
docker exec -it aml-postgres psql -U aml_admin -d aml_platform_prod -c "SELECT 1"
```

---

### Проблема: "Telegram message not sent"

**Ошибка:**
```
Telegram API error: 400 Bad Request
```

**Решение:**

1. Проверьте токен бота:
```bash
curl "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/getMe"
```

2. Проверьте Chat ID:
   - Для личного чата: положительное число
   - Для группы: отрицательное число `-1001234567890`

3. Убедитесь, что бот добавлен в группу (если используется группа)

4. Тестовое сообщение:
```bash
curl -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
  -d "chat_id=${TELEGRAM_ALERTS_CHAT_ID}" \
  -d "text=Test from n8n"
```

---

### Проблема: "ChainAbuse returns 401"

**Ошибка:**
```
401 Unauthorized
```

**Решение:**

1. Проверьте API key в credential
2. Убедитесь, что используете `Bearer ` префикс
3. Проверьте лимиты на ChainAbuse dashboard
4. Тест ключа:
```bash
curl -H "Authorization: Bearer ${CHAINABUSE_API_KEY}" \
  "https://api.chainabuse.com/v1/scams?limit=1"
```

---

### Проблема: "Webhook returns 404"

**Ошибка:**
```
Webhook not found
```

**Решение:**

1. Проверьте, что workflow **активирован**
2. Проверьте путь webhook:
   - Должен быть: `/webhook/aml-check`
   - Не: `/webhook-test/aml-check`

3. Проверьте URL:
```bash
# Правильно
http://localhost:5678/webhook/aml-check

# Неправильно
http://localhost:5678/webhooks/aml-check
```

---

## 📊 Метрики и Статистика

### Просмотр статистики в n8n:

1. **Dashboard** (если включен):
   - Total Executions
   - Success Rate
   - Average Execution Time

2. **Per Workflow Stats**:
   - Перейдите в Workflow
   - Справа вверху: **Stats**
   - Увидите графики выполнений

---

## ✅ Финальный Checklist

После импорта и настройки:

- [ ] Все 3 workflows импортированы
- [ ] PostgreSQL credential настроен и работает
- [ ] Telegram Bot credential настроен
- [ ] ChainAbuse credential настроен (если используется)
- [ ] Все credentials применены к узлам
- [ ] Все 3 workflows активированы
- [ ] Тест AML_CHECK прошел успешно
- [ ] Тест UPDATE_BLACKLISTS прошел успешно
- [ ] Тест AML_HEARTBEAT прошел успешно
- [ ] Telegram уведомления приходят
- [ ] Данные сохраняются в PostgreSQL

---

## 🎉 Поздравляем!

AML Platform полностью настроена и готова к работе!

### Следующие шаги:

1. **Интеграция с P2P ботом**: отправляйте транзакции на `/webhook/aml-check`
2. **Мониторинг**: следите за Grafana дашбордами
3. **Настройка правил**: добавляйте свои AML правила
4. **Обучение команды**: покажите как работать с системой

---

## 📚 Дополнительные ресурсы

- **n8n Documentation**: https://docs.n8n.io/
- **n8n Community**: https://community.n8n.io/
- **AML Platform API**: см. [API.md](API.md)
- **Security Guide**: см. [SECURITY.md](SECURITY.md)

---

**Успешной работы с AML Platform! 🚀**
