# ⚡ AML Platform - Что делать ПРЯМО СЕЙЧАС

## 🎯 Ваш путь от 0 до работающей системы

**Время**: 20-30 минут  
**Сложность**: Легко (следуйте инструкциям)

---

## ✅ ШАГ 1: Скопируйте проект на Linux сервер (2 минуты)

### На вашей Windows машине:

```powershell
# Если у вас есть Linux сервер с SSH доступом
scp -r "d:\AI Content OS\AML Risk Intelligence Platform" user@your-server:/opt/aml-platform
```

### Альтернатива - создание архива:

```powershell
# В PowerShell
Compress-Archive -Path "d:\AI Content OS\AML Risk Intelligence Platform\*" -DestinationPath aml-platform.zip

# Загрузите aml-platform.zip на сервер через FileZilla, WinSCP или scp
```

### На Linux сервере распакуйте:

```bash
cd /opt
unzip aml-platform.zip -d aml-platform
cd aml-platform
```

---

## ✅ ШАГ 2: Запустите автоматическую установку (5 минут)

### На Linux сервере выполните:

```bash
# Сделать скрипты исполняемыми
chmod +x scripts/*.sh

# Запустить мастер установки
sudo ./scripts/deploy.sh
```

### Что произойдет:

1. ✅ Проверка системных требований
2. ✅ Установка Docker (если нужно)
3. ✅ Создание структуры каталогов
4. ✅ Генерация паролей
5. ✅ Запуск всех контейнеров
6. ✅ Проверка здоровья

### Результат:

```
╔════════════════════════════════════════════════════════╗
║            УЧЕТНЫЕ ДАННЫЕ (СОХРАНИТЕ!)                ║
╠════════════════════════════════════════════════════════╣
║ n8n:                                                  ║
║   URL: http://localhost:5678                          ║
║   User: admin                                         ║
║   Pass: [автогенерация]                               ║
╚════════════════════════════════════════════════════════╝
```

**📝 Сохраните эти данные!** Они в файле `CREDENTIALS.txt`

---

## ✅ ШАГ 3: Создайте Telegram бота (3 минуты)

### 3.1. В Telegram найдите @BotFather

### 3.2. Отправьте команду:
```
/newbot
```

### 3.3. Следуйте инструкциям:

**BotFather:** Выберите имя для вашего бота  
**Вы:** `AML Risk Platform Bot`

**BotFather:** Выберите username (должен заканчиваться на bot)  
**Вы:** `aml_risk_platform_bot`

### 3.4. Сохраните токен:

BotFather отправит вам токен в формате:
```
123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567
```

**📝 Скопируйте этот токен!**

### 3.5. Получите Chat ID:

1. Найдите бота **@userinfobot**
2. Отправьте ему `/start`
3. Он вернет ваш **ID**: `123456789`

**📝 Скопируйте Chat ID!**

---

## ✅ ШАГ 4: Настройте .env файл (2 минуты)

### На Linux сервере:

```bash
cd /opt/aml-platform

# Откройте .env
nano .env
```

### Найдите секцию TELEGRAM и вставьте ваши данные:

```bash
# ========== TELEGRAM ==========
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567
TELEGRAM_ALERTS_CHAT_ID=123456789
```

### Сохраните:
- Нажмите `Ctrl + O`
- Нажмите `Enter`
- Нажмите `Ctrl + X`

### Перезапустите n8n:

```bash
docker-compose restart n8n

# Проверка
docker-compose logs n8n | tail -20
```

---

## ✅ ШАГ 5: Зарегистрируйтесь на ChainAbuse (5 минут)

### 5.1. Откройте в браузере:
```
https://www.chainabuse.com/register
```

### 5.2. Заполните форму:
- Email: ваш email
- Password: придумайте пароль
- Company: можно указать любое имя

### 5.3. Подтвердите email

Откройте письмо от ChainAbuse и кликните на ссылку.

### 5.4. Получите API ключ:

1. Войдите на https://www.chainabuse.com/
2. **Profile** → **API Keys**
3. **Generate New API Key**
4. **Скопируйте ключ** (показывается только раз!):
```
chainabuse_1234567890abcdef1234567890abcdef
```

### 5.5. Добавьте в .env:

```bash
nano .env

# Найдите секцию EXTERNAL APIS
CHAINABUSE_API_KEY=chainabuse_1234567890abcdef1234567890abcdef

# Сохраните (Ctrl+O, Enter, Ctrl+X)
```

### 5.6. Перезапустите:

```bash
docker-compose restart n8n
```

---

## ✅ ШАГ 6: Проверьте API ключи (1 минута)

```bash
./scripts/test-api-keys.sh
```

### Ожидаемый результат:

```
Testing Telegram Bot API... ✓ OK
Testing Telegram Chat ID... ✓ OK
Testing ChainAbuse API... ✓ OK

✅ Минимальная конфигурация готова для работы!
```

---

## ✅ ШАГ 7: Откройте n8n (1 минута)

### В браузере откройте:
```
http://localhost:5678
```

Или если на удаленном сервере:
```
http://IP_ADDRESS:5678
```

### Войдите с данными из CREDENTIALS.txt:

```bash
# Посмотреть пароль
cat /opt/aml-platform/CREDENTIALS.txt
```

- Username: `admin`
- Password: из файла

---

## ✅ ШАГ 8: Импортируйте первый workflow (3 минуты)

### 8.1. В n8n нажмите:
- **Workflows** (левое меню)
- **"+"** (Add Workflow)

### 8.2. Импорт файла:
- **⋮** (три точки справа вверху)
- **Import from File**
- **Select File**

### 8.3. На сервере скопируйте workflow на локальную машину:

```bash
# На сервере выполните
cat /opt/aml-platform/workflows/AML_CHECK_example.json
```

Скопируйте содержимое, создайте файл `AML_CHECK.json` на Windows и импортируйте.

**Альтернатива:** Используйте WinSCP для скачивания файлов из `workflows/`

---

## ✅ ШАГ 9: Настройте PostgreSQL credential (2 минуты)

### 9.1. В импортированном workflow:

Кликните на узел **"Check Blacklist"** (желтый, база данных)

### 9.2. Создайте credential:

**Credential for PostgreSQL** → **Create New**

Заполните:
```
Credential Name: PostgreSQL-AML
Host: postgres              ← ВАЖНО: именно "postgres"!
Port: 5432
Database: aml_platform_prod
User: aml_admin
Password: [из CREDENTIALS.txt]
SSL: Disabled
```

### 9.3. Сохраните и примените:

1. **Save** credential
2. Выберите его в узле "Check Blacklist"
3. Примените ко всем PostgreSQL узлам workflow

### 9.4. Тест:

Нажмите **"Execute Node"** - должно выполниться без ошибок.

---

## ✅ ШАГ 10: Настройте Telegram credential (2 минуты)

### 10.1. В workflow:

Кликните на узел **"Send Telegram Alert"**

### 10.2. Создайте credential:

**Credential for Telegram** → **Create New**

```
Credential Name: Telegram Bot
Access Token: [вставьте ваш TELEGRAM_BOT_TOKEN]
```

### 10.3. Настройте Chat ID:

В поле **Chat ID** вставьте выражение:
```
{{ $env.TELEGRAM_ALERTS_CHAT_ID }}
```

### 10.4. Сохраните workflow:

- Название: `AML Transaction Check`
- **Save** (справа вверху)

---

## ✅ ШАГ 11: Активируйте workflow (30 секунд)

### В правом верхнем углу:

Переключите **"Active"** в положение **ON** (станет синим)

### Webhook URL появится вверху:
```
http://localhost:5678/webhook/aml-check
```

**📝 Скопируйте этот URL** - он нужен для интеграции!

---

## ✅ ШАГ 12: Протестируйте API (1 минута)

### На сервере выполните:

```bash
curl -X POST http://localhost:5678/webhook/aml-check \
  -H "Content-Type: application/json" \
  -d '{
    "transaction_id": "test_first_transaction",
    "wallet_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
    "amount": 100.50,
    "currency": "USDT",
    "network": "ethereum"
  }'
```

### Ожидаемый ответ:

```json
{
  "transaction_id": "test_first_transaction",
  "risk_score": 15,
  "risk_level": "VERY_LOW",
  "decision": "APPROVE",
  "explanation": [
    "Risk Score: 15/100",
    "Risk Level: VERY_LOW"
  ],
  "transaction_log_id": "log_1",
  "processing_time_ms": 324
}
```

---

## 🎉 ГОТОВО! Система работает!

### ✅ У вас теперь есть:

- ✅ Работающая AML Platform
- ✅ API для проверки транзакций
- ✅ Telegram алерты настроены
- ✅ WORM логирование работает
- ✅ Мониторинг активен

---

## 🚀 Следующие действия

### 1. Импортируйте остальные workflows (5 минут)

Повторите Шаги 8-11 для:
- `workflows/UPDATE_BLACKLISTS_example.json`
- `workflows/AML_HEARTBEAT_example.json`

**Детали**: [docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md)

---

### 2. Интегрируйте с вашим P2P ботом (10 минут)

**Python пример:**

```python
import requests

def check_transaction(wallet, amount):
    url = "http://your-server:5678/webhook/aml-check"
    
    response = requests.post(url, json={
        "transaction_id": "tx_12345",
        "wallet_address": wallet,
        "amount": amount,
        "currency": "USDT"
    })
    
    result = response.json()
    
    if result['decision'] == 'BLOCK':
        return False, "Транзакция заблокирована AML системой"
    else:
        return True, "Одобрено"

# Использование
approved, message = check_transaction("0x742d...", 1500.50)
```

**Детали**: [docs/NEXT_STEPS.md](docs/NEXT_STEPS.md)

---

### 3. Настройте мониторинг (5 минут)

```bash
# Проверка системы
./scripts/monitor.sh

# Откройте Grafana
# http://localhost:3000
# Login: admin / [из CREDENTIALS.txt]

# Импортируйте дашборды (ID из Grafana.com):
# - PostgreSQL: 9628
# - Redis: 11835
# - Docker: 893
```

---

## 📋 Checklist выполнения

Отметьте что сделали:

- [ ] Проект скопирован на Linux сервер
- [ ] Выполнен `./scripts/deploy.sh`
- [ ] Telegram бот создан через @BotFather
- [ ] Chat ID получен через @userinfobot
- [ ] ChainAbuse аккаунт создан
- [ ] ChainAbuse API ключ получен
- [ ] Ключи добавлены в .env
- [ ] n8n перезапущен (`docker-compose restart n8n`)
- [ ] Тест API ключей пройден (`./scripts/test-api-keys.sh`)
- [ ] n8n открыт в браузере (http://IP:5678)
- [ ] AML_CHECK workflow импортирован
- [ ] PostgreSQL credential настроен
- [ ] Telegram credential настроен
- [ ] Workflow активирован (синий переключатель)
- [ ] Тест API прошел успешно (`curl -X POST ...`)
- [ ] Транзакция сохранилась в БД

---

## 🎊 Поздравляем!

**Вы только что развернули enterprise-grade AML систему!**

Теперь вы можете:
- 🔍 Проверять транзакции на риски
- 🚨 Получать алерты в Telegram
- 📊 Мониторить через Grafana
- 🗃️ Хранить полный аудит-трейл

---

## 📚 Что почитать дальше?

### Обязательно:
- [docs/IMPORT_WORKFLOWS.md](docs/IMPORT_WORKFLOWS.md) - импорт остальных workflows
- [docs/NEXT_STEPS.md](docs/NEXT_STEPS.md) - интеграция с вашей системой

### Опционально:
- [docs/SECURITY.md](docs/SECURITY.md) - для production
- [docs/API.md](docs/API.md) - полная API документация

---

## 🆘 Проблемы?

### Если что-то не работает:

```bash
# 1. Проверьте статус
./scripts/monitor.sh

# 2. Проверьте логи
docker-compose logs -f n8n

# 3. Проверьте контейнеры
docker-compose ps

# 4. См. troubleshooting
```

**Детальный troubleshooting**: [DEPLOYMENT_GUIDE.md](DEPLOYMENT_GUIDE.md) - раздел Troubleshooting

---

## 💡 Полезные команды

```bash
# Статус системы
./scripts/monitor.sh

# Логи
docker-compose logs -f

# Перезапуск
docker-compose restart

# Бэкап
./scripts/backup.sh

# Тесты
./scripts/test-api.sh
```

---

**Успехов! 🚀**

*Нужна помощь? См. [START_HERE.md](START_HERE.md) для полной навигации.*
