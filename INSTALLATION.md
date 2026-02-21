# 📦 AML Platform - Пошаговая установка с настройкой

## ⏱️ Время установки: 15-30 минут

Это **комплексное руководство** объединяет установку, настройку API ключей и импорт workflows в одном месте.

---

## 📋 Что вам понадобится

### Перед началом подготовьте:

- [x] Сервер Ubuntu 22.04/24.04 (8GB RAM, 100GB disk)
- [x] SSH доступ с правами sudo
- [x] 15-30 минут времени

### Опционально (можно настроить позже):

- [ ] Домен для SSL (aml.yourdomain.com)
- [ ] Telegram аккаунт (для алертов)
- [ ] Email для уведомлений

---

## 🚀 ШАГ 1: Установка платформы (5-10 минут)

### На вашем сервере выполните:

```bash
# 1. Клонировать проект
git clone <repository-url>
cd aml-platform

# Или скачать архив
wget <archive-url> -O aml.tar.gz
tar -xzf aml.tar.gz && cd aml-platform

# 2. Запустить автоматическую установку
chmod +x scripts/deploy.sh
sudo ./scripts/deploy.sh
```

### Что произойдет:

1. Проверка системных требований
2. Установка Docker (если не установлен)
3. Создание структуры каталогов
4. Генерация паролей и секретов
5. Запуск всех контейнеров
6. Проверка здоровья сервисов

### Результат:

```
✓ AML Risk Platform успешно развернута!

Учетные данные сохранены в: CREDENTIALS.txt

n8n: http://localhost:5678
  User: admin
  Pass: [автоматически сгенерирован]

Grafana: http://localhost:3000
  User: admin
  Pass: [автоматически сгенерирован]
```

**✅ Checkpoint 1**: Откройте http://localhost:5678 и убедитесь, что n8n отвечает

---

## 🔑 ШАГ 2: Настройка API ключей (5-10 минут)

### 2.1. Создание Telegram бота

**Обязательно для работы алертов!**

1. Откройте Telegram → найдите **@BotFather**

2. Отправьте команду:
```
/newbot
```

3. Следуйте инструкциям BotFather:
   - Имя: `AML Risk Platform Bot`
   - Username: `aml_risk_platform_bot` (или любой свободный)

4. **Сохраните токен**:
```
123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567
```

5. Получите Chat ID:
   - Найдите бота **@userinfobot** в Telegram
   - Отправьте ему любое сообщение
   - Он вернет ваш Chat ID (например: `123456789`)

6. Протестируйте бота:
```bash
curl -X POST "https://api.telegram.org/bot123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567/sendMessage" \
  -d "chat_id=123456789" \
  -d "text=✅ Тест успешен!"
```

Если сообщение пришло - отлично!

### 2.2. ChainAbuse API ключ

**Обязательно для проверки scam-адресов!**

1. Регистрация: https://www.chainabuse.com/
2. Подтвердите email
3. Перейдите в **Profile** → **API Keys**
4. Нажмите **Generate New API Key**
5. **Сохраните ключ** (показывается один раз!):
```
chainabuse_1234567890abcdef1234567890abcdef
```

### 2.3. Добавление ключей в .env

На вашем сервере:

```bash
cd /opt/aml-platform  # или ваша директория

nano .env
```

Найдите секцию `TELEGRAM` и вставьте:

```bash
# ========== TELEGRAM ==========
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567
TELEGRAM_ALERTS_CHAT_ID=123456789

# ========== EXTERNAL APIS ==========
CHAINABUSE_API_KEY=chainabuse_1234567890abcdef1234567890abcdef
```

Сохраните (Ctrl+O, Enter, Ctrl+X).

### 2.4. Применение изменений

```bash
# Перезапуск n8n с новыми переменными
docker-compose restart n8n

# Проверка
docker-compose logs n8n | tail -20
```

### 2.5. Тестирование ключей

```bash
chmod +x scripts/test-api-keys.sh
./scripts/test-api-keys.sh
```

Ожидаемый результат:
```
Testing Telegram Bot API... ✓ OK
Testing Telegram Chat ID... ✓ OK
Testing ChainAbuse API... ✓ OK
```

**✅ Checkpoint 2**: Telegram бот отправил тестовое сообщение

---

## 📥 ШАГ 3: Импорт workflows в n8n (5-10 минут)

### 3.1. Вход в n8n

1. Откройте браузер: http://localhost:5678

2. Войдите с данными из `CREDENTIALS.txt`:
```bash
cat CREDENTIALS.txt | grep -A 3 "n8n"
```

### 3.2. Импорт первого workflow (AML_CHECK)

**Это основной workflow для проверки транзакций.**

1. В n8n: **Workflows** → **Add Workflow** (кнопка "+")

2. Нажмите **⋮** (три точки справа вверху) → **Import from File**

3. Выберите файл: `workflows/AML_CHECK_example.json`

4. Нажмите **Import**

5. Вы увидите canvas с 10 узлами - workflow импортирован!

### 3.3. Настройка PostgreSQL Credential

**Обязательно для работы всех workflows!**

1. Кликните на узел **"Check Blacklist"** (желтый, с иконкой базы данных)

2. В поле **"Credential for PostgreSQL"** нажмите **"Create New"**

3. Заполните форму:

```
Credential Name: PostgreSQL-AML
Host: postgres                    ← ВАЖНО: именно postgres, не localhost!
Port: 5432
Database: aml_platform_prod
User: aml_admin
Password: [скопируйте из CREDENTIALS.txt]
SSL: Disabled
```

4. Нажмите **"Save"**

5. Нажмите **"Execute Node"** для проверки - должен выполниться успешно

6. Примените этот credential ко всем узлам PostgreSQL в workflow:
   - **Check Blacklist** ✓
   - **Velocity Check** ✓
   - **Save to WORM Log** ✓

### 3.4. Настройка Telegram Credential

1. Кликните на узел **"Send Telegram Alert"**

2. В поле **"Credential for Telegram"** нажмите **"Create New"**

3. Заполните:

```
Credential Name: Telegram Bot
Access Token: [из .env: TELEGRAM_BOT_TOKEN]
```

Формат: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567`

4. Нажмите **"Save"**

5. В поле **"Chat ID"** вставьте выражение:
```
{{ $env.TELEGRAM_ALERTS_CHAT_ID }}
```

### 3.5. Сохранение и активация

1. Назовите workflow: `AML Transaction Check`

2. Нажмите **"Save"** (правый верхний угол)

3. Переключите **"Active"** в положение ON (синий)

4. **Webhook URL** появится вверху:
```
http://localhost:5678/webhook/aml-check
```

**✅ Checkpoint 3**: Workflow активирован, webhook URL доступен

### 3.6. Тест первого workflow

```bash
curl -X POST http://localhost:5678/webhook/aml-check \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test_first",
    "wallet_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
    "amount": 100.50,
    "currency": "USDT"
  }'
```

Ожидаемый ответ:
```json
{
  "transaction_id": "test_first",
  "risk_score": 15,
  "risk_level": "VERY_LOW",
  "decision": "APPROVE",
  ...
}
```

**✅ Checkpoint 4**: API вернул корректный ответ

---

### 3.7. Импорт остальных workflows

Повторите процесс импорта для:

**Workflow 2: UPDATE_BLACKLISTS**
- Файл: `workflows/UPDATE_BLACKLISTS_example.json`
- Название: `Blacklist Auto-Update`
- Credentials: PostgreSQL-AML, Telegram Bot, ChainAbuse API

**Настройка ChainAbuse credential:**
1. В узле **"Fetch ChainAbuse"**
2. Authentication: **Header Auth** → **Create New**
3. Name: `Authorization`
4. Value: `Bearer chainabuse_1234...` (ваш ключ с префиксом Bearer)

**Workflow 3: AML_HEARTBEAT**
- Файл: `workflows/AML_HEARTBEAT_example.json`
- Название: `System Heartbeat Monitor`
- Credentials: PostgreSQL-AML, Telegram Bot

---

## ✅ ШАГ 4: Финальная проверка (2-5 минут)

### 4.1. Проверка всех сервисов

```bash
./scripts/monitor.sh
```

Должны быть:
```
PostgreSQL:         ✓ Running | ✓ Healthy
Redis:              ✓ Running | ✓ Healthy
n8n:                ✓ Running | ✓ Healthy
Prometheus:         ✓ Running
Grafana:            ✓ Running
Alertmanager:       ✓ Running
```

### 4.2. Проверка workflows в n8n

1. Откройте n8n: http://localhost:5678
2. Перейдите в **Workflows**
3. Должны быть активны (зеленая точка):
   - AML Transaction Check
   - Blacklist Auto-Update
   - System Heartbeat Monitor

### 4.3. Тест API

```bash
./scripts/test-api.sh
```

Ожидаемый результат:
```
Testing: n8n health check... ✓ PASSED (HTTP 200)
Testing: Clean address check... ✓ PASSED (HTTP 200)
Testing: Blacklisted address check... ✓ PASSED (HTTP 200)
...
All tests passed!
```

### 4.4. Проверка Telegram уведомлений

В Telegram должны прийти сообщения:
- От **AML_HEARTBEAT**: отчет о статусе системы
- От **UPDATE_BLACKLISTS** (через час): статистика обновления

### 4.5. Проверка записей в БД

```bash
docker exec -it aml-postgres psql -U aml_admin -d aml_platform_prod

# В psql:
\dt aml.*

# Должны быть таблицы:
# - wallets
# - blacklist
# - risk_rules
# - transaction_log (WORM)
# - risk_assessments
# - fraud_signatures

# Проверка записей от теста
SELECT transaction_id, risk_score, decision FROM aml.transaction_log LIMIT 5;

\q
```

---

## 🎉 Готово! Система установлена и настроена!

### Что у вас теперь есть:

✅ **AML Platform** полностью работает  
✅ **API ключи** настроены (Telegram, ChainAbuse)  
✅ **3 workflows** импортированы и активны  
✅ **Мониторинг** работает (Prometheus, Grafana, Alertmanager)  
✅ **Алерты** настроены (Telegram)  
✅ **API** готов к приему запросов  

---

## 📋 Следующие действия

### Немедленно:

1. **Интегрируйте с вашим P2P ботом**
   - URL: `http://localhost:5678/webhook/aml-check`
   - Примеры кода: см. [docs/NEXT_STEPS.md](docs/NEXT_STEPS.md)

2. **Настройте Grafana дашборды**
   - Откройте: http://localhost:3000
   - Импортируйте готовые дашборды (ID: 9628, 11835)

3. **Добавьте внутренний blacklist**
   - Известные мошенники вашей платформы
   - См. SQL примеры в [docs/NEXT_STEPS.md](docs/NEXT_STEPS.md)

### В течение недели:

4. **Обучите команду**
   - Операторы: как читать AML решения
   - Compliance: как работать с WORM логом
   - Техподдержка: как мониторить систему

5. **Настройте бэкапы**
```bash
# Добавить в crontab
crontab -e

# Ежедневный бэкап в 2:00
0 2 * * * /opt/aml-platform/scripts/backup.sh
```

6. **Настройте для production** (если нужно)
   - SSL сертификаты (Let's Encrypt)
   - Firewall (только 80, 443, 22)
   - Домен в .env

### Для production:

7. **Security audit**
   - Проверьте все пароли изменены
   - SSL настроен
   - Firewall настроен
   - Секреты не в git

8. **Performance tuning**
   - Мониторьте нагрузку первую неделю
   - Оптимизируйте PostgreSQL при необходимости
   - Масштабируйте n8n если нужно

---

## 🔍 Полезные команды

### Ежедневно:

```bash
# Проверка статуса
./scripts/monitor.sh

# Просмотр последних транзакций
docker exec -it aml-postgres psql -U aml_admin -d aml_platform_prod -c \
  "SELECT transaction_id, risk_score, decision FROM aml.transaction_log ORDER BY created_at DESC LIMIT 10;"
```

### Еженедельно:

```bash
# Проверка логов на ошибки
docker-compose logs --since 168h | grep -i "error\|failed"

# Проверка использования диска
df -h

# Тест API
./scripts/test-api.sh
```

### Ежемесячно:

```bash
# Обновление системы
./scripts/update.sh --with-backup

# Проверка бэкапов
ls -lh backups/daily/

# Security audit
./scripts/security-check.sh  # если создали
```

---

## 📊 Мониторинг метрик

### Key Performance Indicators (KPI):

Открыть Grafana и отслеживать:

1. **Transaction Throughput**: транзакций в час
2. **API Response Time**: < 500ms (p95)
3. **Block Rate**: 1-5% (нормально)
4. **System Uptime**: > 99.9%
5. **Database Size**: рост со временем

---

## 🆘 Если что-то пошло не так

### Проблема на Шаге 1 (установка):

```bash
# Проверить логи установки
cat logs/deploy_*.log

# Проверить Docker
docker ps
docker-compose ps

# Перезапустить
docker-compose down
docker-compose up -d
```

### Проблема на Шаге 2 (API ключи):

```bash
# Проверить .env файл
cat .env | grep TELEGRAM
cat .env | grep CHAINABUSE

# Тест ключей
./scripts/test-api-keys.sh
```

### Проблема на Шаге 3 (workflows):

- Проверьте credentials настроены
- Убедитесь что хост PostgreSQL = `postgres` (не localhost!)
- Проверьте Chat ID корректный в Telegram узлах

### Общие проблемы:

См. детальный troubleshooting в:
- [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - раздел Troubleshooting
- [docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md) - раздел Troubleshooting

---

## 📚 Дополнительная документация

Подробные инструкции по каждому шагу:

| Этап | Документ |
|------|----------|
| Установка | [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) |
| Быстрый старт | [docs/QUICK_START.md](docs/QUICK_START.md) |
| API ключи | [docs/SETUP_API_KEYS.md](docs/SETUP_API_KEYS.md) |
| Импорт workflows | [docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md) |
| Интеграция | [docs/NEXT_STEPS.md](docs/NEXT_STEPS.md) |
| API документация | [docs/API.md](docs/API.md) |
| Безопасность | [docs/SECURITY.md](docs/SECURITY.md) |

---

## ✅ Финальный Checklist

После завершения всех шагов:

- [ ] n8n доступен на http://localhost:5678
- [ ] Grafana доступен на http://localhost:3000
- [ ] Telegram бот создан и тестирован
- [ ] ChainAbuse API ключ получен и работает
- [ ] Все ключи добавлены в .env
- [ ] Сервисы перезапущены
- [ ] 3 workflows импортированы в n8n
- [ ] PostgreSQL credential настроен
- [ ] Telegram credential настроен
- [ ] Все workflows активированы (синий переключатель)
- [ ] Тест API прошел успешно (./scripts/test-api.sh)
- [ ] В Telegram пришли тестовые уведомления
- [ ] В БД есть записи транзакций
- [ ] Мониторинг показывает все сервисы healthy

---

## 🎊 Поздравляем!

**AML Risk Platform полностью готова к работе!**

Теперь вы можете:
- 🔍 Проверять транзакции на риски
- 🚨 Получать алерты о подозрительной активности
- 📊 Мониторить систему в реальном времени
- 🗃️ Хранить полный аудит-трейл (7 лет)
- 📈 Анализировать паттерны мошенничества

**Следующая остановка**: [docs/NEXT_STEPS.md](docs/NEXT_STEPS.md) - интеграция с вашими системами

---

**Успешной работы! 🚀**

*Вопросы? См. документацию в директории docs/ или создайте issue.*
