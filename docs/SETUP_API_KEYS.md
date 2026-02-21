# 🔑 Настройка API ключей для AML Platform

## 📋 Оглавление

1. [Telegram Bot](#telegram-bot)
2. [ChainAbuse](#chainabuse)
3. [Arkham Intelligence](#arkham-intelligence)
4. [Другие API](#другие-api)
5. [Добавление в .env](#добавление-в-env)
6. [Проверка настроек](#проверка-настроек)

---

## 🤖 Telegram Bot

### Зачем нужен?
- Получение алертов о высокорисковых транзакциях
- Уведомления о проблемах в системе
- Отчеты о работе blacklist updates

### Шаг 1: Создание бота

1. Откройте Telegram и найдите **@BotFather**

2. Отправьте команду:
```
/newbot
```

3. Введите имя бота:
```
AML Risk Platform Bot
```

4. Введите username бота (должен заканчиваться на bot):
```
aml_risk_platform_bot
```

5. **BotFather** пришлет вам токен в формате:
```
123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567
```

6. **ВАЖНО**: Сохраните этот токен! Это ваш `TELEGRAM_BOT_TOKEN`

### Шаг 2: Получение Chat ID

**Вариант 1: Через специального бота**

1. Найдите в Telegram бота **@userinfobot**
2. Отправьте ему любое сообщение
3. Он вернет ваш Chat ID (например: `123456789`)

**Вариант 2: Создание группы (для команды)**

1. Создайте новую группу в Telegram
2. Добавьте в группу вашего бота (созданного через BotFather)
3. Найдите **@RawDataBot** и добавьте его в группу
4. @RawDataBot покажет информацию, найдите `"id"` - это Chat ID группы
   - Для групп ID будет отрицательным: `-1001234567890`
5. Удалите @RawDataBot из группы

### Шаг 3: Тест бота

```bash
# Замените YOUR_BOT_TOKEN и YOUR_CHAT_ID
curl -X POST "https://api.telegram.org/bot123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567/sendMessage" \
  -d "chat_id=123456789" \
  -d "text=✅ AML Platform Bot работает!"
```

Если вы получили сообщение в Telegram - все настроено правильно!

### Результат:
```
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567
TELEGRAM_ALERTS_CHAT_ID=123456789
```

---

## 🔗 ChainAbuse

### Зачем нужен?
- База данных известных scam-адресов
- Отчеты о мошеннических проектах
- API для проверки адресов в реальном времени

### Шаг 1: Регистрация

1. Перейдите на https://www.chainabuse.com/
2. Нажмите **Sign Up** в правом верхнем углу
3. Заполните форму регистрации:
   - Email
   - Password
   - Company name (можно указать личное имя)
   
4. Подтвердите email

### Шаг 2: Получение API ключа

1. Войдите в аккаунт на https://www.chainabuse.com/
2. Перейдите в **Profile** → **API Keys**
3. Нажмите **Generate New API Key**
4. Скопируйте ключ (он показывается только один раз!)

**Формат ключа:**
```
chainabuse_1234567890abcdef1234567890abcdef
```

### Шаг 3: Тест API

```bash
# Замените YOUR_API_KEY
curl -H "Authorization: Bearer chainabuse_1234567890abcdef1234567890abcdef" \
  "https://api.chainabuse.com/v1/scams?limit=5"
```

Ответ должен содержать список scam-адресов:
```json
{
  "scams": [
    {
      "id": "12345",
      "address": "0x...",
      "network": "ethereum",
      "category": "phishing",
      "reports_count": 15
    }
  ]
}
```

### Лимиты (Free план):
- 100 requests/день
- 10 requests/минуту

### Результат:
```
CHAINABUSE_API_KEY=chainabuse_1234567890abcdef1234567890abcdef
```

---

## 🔍 Arkham Intelligence

### Зачем нужен?
- Обогащение данных о крупных адресах
- Информация о связях с биржами
- Label data для известных адресов

### Шаг 1: Регистрация

1. Перейдите на https://platform.arkhamintelligence.com/
2. Нажмите **Sign Up**
3. Заполните форму:
   - Email
   - Create password
   - Agree to Terms

4. Подтвердите email

### Шаг 2: Получение API ключа

1. Войдите в аккаунт
2. Перейдите в **Settings** → **API Keys**
3. Нажмите **Create API Key**
4. Введите описание: "AML Platform Integration"
5. Скопируйте ключ

**Формат ключа:**
```
arkham_live_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

### Шаг 3: Тест API

```bash
# Замените YOUR_API_KEY
curl -H "API-Key: arkham_live_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx" \
  "https://api.arkhamintelligence.com/intelligence/address/0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
```

### Лимиты (Free план):
- 1,000 requests/месяц
- Rate limit: 10 req/min

### Результат:
```
ARKHAM_API_KEY=arkham_live_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## 🌐 Другие API (опционально)

### Nansen

**Для чего:** Продвинутая аналитика blockchain данных

1. Регистрация: https://www.nansen.ai/
2. Выбрать план (от $150/месяц)
3. API Key: **Account** → **API**

```
NANSEN_API_KEY=nansen_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

### Covalent

**Для чего:** Универсальный blockchain API (multi-chain)

1. Регистрация: https://www.covalenthq.com/
2. Dashboard: https://www.covalenthq.com/platform/
3. **FREE план**: 100,000 requests/месяц

**Получение ключа:**
- После регистрации ключ показывается сразу
- Формат: `cqt_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

```
COVALENT_API_KEY=cqt_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

### Etherscan

**Для чего:** Проверка балансов, история транзакций Ethereum

1. Регистрация: https://etherscan.io/register
2. API Keys: https://etherscan.io/myapikey
3. **FREE план**: 5 req/sec, unlimited

```
ETHERSCAN_API_KEY=XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
```

---

### Dune Analytics

**Для чего:** Custom SQL запросы к blockchain данным

1. Регистрация: https://dune.com/auth/register
2. API Key: https://dune.com/settings/api
3. **FREE план**: 1,000 query credits/месяц

```
DUNE_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
```

---

## 📝 Добавление в .env

### Шаг 1: Открыть файл конфигурации

```bash
cd /opt/aml-platform
nano .env
```

### Шаг 2: Найти секцию TELEGRAM

```bash
# ========== TELEGRAM ==========
TELEGRAM_BOT_TOKEN=
TELEGRAM_ALERTS_CHAT_ID=
```

### Шаг 3: Вставить ваши значения

```bash
# ========== TELEGRAM ==========
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz1234567
TELEGRAM_ALERTS_CHAT_ID=123456789
TELEGRAM_ADMIN_CHAT_ID=123456789

# ========== EXTERNAL APIS ==========
CHAINABUSE_API_KEY=chainabuse_1234567890abcdef1234567890abcdef
ARKHAM_API_KEY=arkham_live_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx
COVALENT_API_KEY=cqt_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
ETHERSCAN_API_KEY=XXXXXXXXXXXXXXXXXXXXXXXXXXXXXXXX
NANSEN_API_KEY=nansen_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
DUNE_API_KEY=xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# ========== EMAIL SMTP ==========
SMTP_ENABLED=true
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password_here
SMTP_FROM=noreply@aml-platform.com
SMTP_TO=admin@yourdomain.com
```

### Шаг 4: Сохранить и выйти

```bash
# В nano:
Ctrl + O  # Сохранить
Enter     # Подтвердить
Ctrl + X  # Выйти
```

---

## ✅ Проверка настроек

### Скрипт проверки всех API ключей

Создайте файл `scripts/test-api-keys.sh`:

```bash
#!/bin/bash

# Load environment
source .env

echo "🔍 Проверка API ключей..."
echo ""

# Test Telegram
echo "1. Telegram Bot:"
if [ -n "$TELEGRAM_BOT_TOKEN" ]; then
  RESPONSE=$(curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/getMe")
  if echo "$RESPONSE" | grep -q '"ok":true'; then
    echo "   ✅ Telegram Bot работает"
  else
    echo "   ❌ Telegram Bot: ошибка"
  fi
else
  echo "   ⚠️  Не настроен"
fi

# Test ChainAbuse
echo "2. ChainAbuse:"
if [ -n "$CHAINABUSE_API_KEY" ]; then
  RESPONSE=$(curl -s -H "Authorization: Bearer ${CHAINABUSE_API_KEY}" \
    "https://api.chainabuse.com/v1/scams?limit=1")
  if echo "$RESPONSE" | grep -q 'scams'; then
    echo "   ✅ ChainAbuse API работает"
  else
    echo "   ❌ ChainAbuse API: ошибка"
  fi
else
  echo "   ⚠️  Не настроен"
fi

# Test Arkham
echo "3. Arkham Intelligence:"
if [ -n "$ARKHAM_API_KEY" ]; then
  RESPONSE=$(curl -s -H "API-Key: ${ARKHAM_API_KEY}" \
    "https://api.arkhamintelligence.com/health")
  if [ $? -eq 0 ]; then
    echo "   ✅ Arkham API работает"
  else
    echo "   ❌ Arkham API: ошибка"
  fi
else
  echo "   ⚠️  Не настроен"
fi

# Test Covalent
echo "4. Covalent:"
if [ -n "$COVALENT_API_KEY" ]; then
  RESPONSE=$(curl -s "https://api.covalenthq.com/v1/1/address/0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb/balances_v2/?key=${COVALENT_API_KEY}")
  if echo "$RESPONSE" | grep -q 'data'; then
    echo "   ✅ Covalent API работает"
  else
    echo "   ❌ Covalent API: ошибка"
  fi
else
  echo "   ⚠️  Не настроен"
fi

echo ""
echo "✅ Проверка завершена!"
```

**Запуск:**

```bash
chmod +x scripts/test-api-keys.sh
./scripts/test-api-keys.sh
```

---

## 🔄 Применение изменений

После добавления API ключей в `.env`:

### Вариант 1: Перезапуск всех сервисов

```bash
docker-compose down
docker-compose up -d
```

### Вариант 2: Перезапуск только n8n

```bash
docker-compose restart n8n
```

### Проверка логов

```bash
docker-compose logs -f n8n
```

---

## 📊 Приоритеты API ключей

### Обязательные (для базовой работы):

1. ✅ **Telegram Bot** - для алертов
2. ✅ **ChainAbuse** - для scam detection

### Важные (для улучшенной работы):

3. 🟡 **Arkham** - для enrichment данных
4. 🟡 **Covalent** - для multi-chain support

### Опциональные (для продвинутых фич):

5. ⚪ **Nansen** - для профессиональной аналитики
6. ⚪ **Etherscan** - для Ethereum specific данных
7. ⚪ **Dune** - для custom queries

---

## 🔐 Безопасность API ключей

### ✅ Что делать:

- Хранить ключи только в `.env` файле
- Добавить `.env` в `.gitignore`
- Использовать разные ключи для dev/prod
- Ротировать ключи раз в 90 дней
- Мониторить usage через dashboard провайдеров

### ❌ Чего НЕ делать:

- Коммитить ключи в git
- Хранить ключи в коде
- Делиться ключами публично
- Использовать prod ключи в dev

---

## 🆘 Troubleshooting

### Проблема: Telegram бот не отвечает

**Решение:**
1. Проверьте токен: правильно ли скопирован?
2. Убедитесь, что бот не заблокирован
3. Проверьте Chat ID: положительный для личных чатов, отрицательный для групп

```bash
# Тест через curl
curl "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/getMe"
```

---

### Проблема: ChainAbuse возвращает 401

**Решение:**
1. Проверьте формат ключа (должен начинаться с `chainabuse_`)
2. Убедитесь, что ключ активен в dashboard
3. Проверьте лимиты (100 req/день на free плане)

```bash
# Тест ключа
curl -v -H "Authorization: Bearer ${CHAINABUSE_API_KEY}" \
  "https://api.chainabuse.com/v1/scams?limit=1"
```

---

### Проблема: Превышен rate limit

**Решение:**
1. Проверьте текущий usage в dashboard провайдера
2. Добавьте rate limiting в n8n workflows
3. Рассмотрите upgrade на платный план
4. Используйте кэширование в Redis

---

## 📚 Дополнительные ресурсы

- **Telegram Bot API**: https://core.telegram.org/bots/api
- **ChainAbuse Docs**: https://docs.chainabuse.com/
- **Arkham API Docs**: https://docs.arkhamintelligence.com/
- **Covalent Docs**: https://www.covalenthq.com/docs/api/

---

## ✅ Checklist настройки

После завершения у вас должно быть:

- [ ] Telegram Bot создан и тестирован
- [ ] Chat ID получен
- [ ] ChainAbuse API ключ получен и тестирован
- [ ] (Опционально) Arkham ключ получен
- [ ] (Опционально) Другие API ключи получены
- [ ] Все ключи добавлены в `.env`
- [ ] Сервисы перезапущены
- [ ] Тест скрипт запущен успешно

---

**Готово! Теперь переходите к импорту workflows в n8n.**

См. [IMPORT_WORKFLOWS.md](IMPORT_WORKFLOWS.md)
