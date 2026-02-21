# 🚀 Telegram Bot - Полная инструкция по настройке

## 📋 Что нужно

1. **Telegram аккаунт**
2. **Python 3.7+**
3. **5 минут времени**

---

## 🔧 Шаг 1: Создание Telegram бота

### 1.1 Откройте BotFather

1. Откройте Telegram
2. Найдите [@BotFather](https://t.me/botfather)
3. Отправьте `/start`

### 1.2 Создайте нового бота

1. Отправьте `/newbot`
2. Введите имя бота (например: "AML Risk Checker")
3. Введите username бота (должен заканчиваться на `bot`, например: `aml_risk_checker_bot`)
4. Скопируйте токен (выглядит как: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)

### 1.3 Сохраните токен

Добавьте токен в `.env` файл:

```bash
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
```

---

## 📦 Шаг 2: Установка зависимостей

```bash
pip install python-telegram-bot aiohttp python-dotenv
```

Или установите все зависимости:

```bash
pip install -r requirements.txt
```

---

## ⚙️ Шаг 3: Настройка .env

Создайте или отредактируйте `.env` файл в корне проекта:

```bash
# Telegram Bot (обязательно)
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here

# TronGrid API (опционально, но рекомендуется)
TRONGRID_API_KEY=your_trongrid_api_key_here

# PostgreSQL (опционально, для AML проверок)
DB_HOST=localhost
DB_NAME=aml_platform_prod
DB_USER=aml_admin
DB_PASSWORD=your_password
```

---

## 🚀 Шаг 4: Запуск бота

### Windows:

```bash
telegram_bot\start_bot.cmd
```

### Linux/Mac:

```bash
python telegram_bot/aml_telegram_bot.py
```

### Или напрямую:

```bash
cd telegram_bot
python aml_telegram_bot.py
```

---

## ✅ Шаг 5: Проверка работы

1. Откройте Telegram
2. Найдите вашего бота по username
3. Отправьте `/start`
4. Бот должен ответить приветственным сообщением

---

## 📱 Использование

### Команды:

- `/start` - Приветствие
- `/check <address>` - Быстрая проверка
- `/history <address>` - Полный анализ
- `/sources <address>` - Анализ источников
- `/help` - Справка

### Примеры:

```
/check TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r
/history TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r
/sources TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r
```

---

## 🔍 Что проверяет бот

### Команда `/check`:
- ✅ Баланс аккаунта (TRX + TRC20 токены)
- ✅ Последние транзакции
- ✅ Базовый risk score
- ✅ Основные факторы риска

### Команда `/history`:
- ✅ Полная история транзакций (до 500)
- ✅ Анализ паттернов
- ✅ Проверка источников средств
- ✅ Детальный risk score

### Команда `/sources`:
- ✅ Все адреса-отправители
- ✅ Проверка каждого источника через AML
- ✅ Топ источников по объему
- ✅ Высокорисковые источники

---

## ⚠️ Troubleshooting

### Бот не отвечает

**Проблема:** Бот не отвечает на команды

**Решение:**
1. Проверьте, что бот запущен (нет ошибок в консоли)
2. Проверьте `TELEGRAM_BOT_TOKEN` в `.env`
3. Убедитесь, что токен правильный (скопирован полностью)
4. Перезапустите бота

### Ошибка: "python-telegram-bot not installed"

**Решение:**
```bash
pip install python-telegram-bot
```

### Ошибка при проверке адреса

**Проблема:** Ошибка при выполнении команды `/check`

**Решение:**
1. Проверьте формат адреса (должен начинаться с 'T', 34 символа)
2. Убедитесь, что TronGrid API доступен
3. Проверьте интернет соединение
4. Посмотрите логи бота на ошибки

### Медленная работа

**Проблема:** Команды выполняются очень долго

**Решение:**
- `/check` должен работать быстро (2-5 сек)
- `/history` и `/sources` требуют больше времени (15-40 сек) - это нормально
- Добавьте TronGrid API ключ для увеличения лимитов

---

## 📊 Производительность

| Команда | Время | Что проверяется |
|---------|-------|-----------------|
| `/check` | 2-5s | Баланс, последние транзакции |
| `/history` | 15-30s | Полная история, паттерны |
| `/sources` | 20-40s | Детальный анализ источников |

---

## 🔐 Безопасность

- ✅ Токены хранятся в `.env` (не коммитятся в git)
- ✅ Валидация всех адресов перед проверкой
- ✅ Rate limiting для API запросов
- ✅ Обработка ошибок и таймаутов

---

## 📚 Дополнительная документация

- [TronGrid Integration](TRONGRID_INTEGRATION.md)
- [AML Integration](TRONGRID_AML_INTEGRATION.md)
- [Telegram Bot Guide](TELEGRAM_BOT_TRONGRID.md)

---

## ✅ Готово!

Бот настроен и готов к работе. Запустите его и начните проверять адреса! 🚀
