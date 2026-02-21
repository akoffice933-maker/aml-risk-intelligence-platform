# 🤖 Telegram Bot - Интеграция с TronGrid API

## Обзор

Telegram бот для проверки TRON адресов на риски отмывания денег с полной интеграцией TronGrid API для анализа истории транзакций.

---

## 🚀 Быстрый старт

### 1. Установка зависимостей

```bash
pip install python-telegram-bot aiohttp
```

### 2. Настройка

Добавьте в `.env`:

```bash
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TRONGRID_API_KEY=your_trongrid_api_key_here
```

### 3. Запуск бота

```bash
# Windows
telegram_bot\start_bot.cmd

# Linux/Mac
python telegram_bot/aml_telegram_bot.py
```

---

## 📋 Команды бота

### `/start` - Приветственное сообщение

Показывает описание бота и доступные команды.

### `/check <address>` - Быстрая проверка

Быстрая проверка адреса (2-5 секунд):
- Баланс аккаунта
- Последние транзакции
- Базовый risk score
- Основные факторы риска

**Пример:**
```
/check TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r
```

### `/history <address>` - Полный анализ истории

Глубокий анализ истории транзакций (15-30 секунд):
- Все транзакции через TronGrid API
- Анализ паттернов
- Проверка источников средств
- Детальный risk score

**Пример:**
```
/history TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r
```

### `/sources <address>` - Анализ источников средств

Детальный анализ источников средств (20-40 секунд):
- Список всех адресов-отправителей
- Проверка каждого источника через AML
- Топ источников по объему
- Высокорисковые источники

**Пример:**
```
/sources TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r
```

### `/help` - Справка

Подробная справка по всем командам и функциям.

---

## 📊 Формат результатов

### Быстрая проверка (/check)

```
🟢 AML Risk Check Results

Address: TNDzfERDpxLDS2w...
Network: TRON (TRC-20)

Risk Score: 25/100
Risk Level: LOW

💰 Balance:
• TRX: 25.114336
• TRC20 Tokens: 9

📊 Transactions:
• Recent: 20
• Total analyzed: 50

🔍 Risk Factors:
1. No significant risk factors

⏱️ Check time: 3.2s
```

### Анализ истории (/history)

```
📊 Transaction History Analysis

Risk Score: 55/100 (MEDIUM)
Transactions analyzed: 200
Unique sources: 6

🔍 Risk Factors:
1. Significant imbalance: many incoming, few outgoing
2. Smurfing pattern: 199 micro-payments detected

💰 Top Funding Sources:
1. TGc6WdSxsH3g8QV...
   • Amount: $100.00
   • Transactions: 1

⚠️ High-Risk Sources Detected:
• TGc6WdSxsH3g8QV...
  Risk: 80/100
  Flags: BLACKLIST: OFAC

⏱️ Analysis time: 25.3s
```

### Анализ источников (/sources)

```
🔍 Funding Sources Analysis

Total sources: 6
High-risk: 1
Medium-risk: 0
Low-risk: 5

💰 Top Sources by Volume:
1. TGc6WdSxsH3g8QV...
   • $100.00 (1 tx)
   • Tokens: USDT

⚠️ High-Risk Sources:
• TGc6WdSxsH3g8QV...
  Risk: 80/100 (HIGH)
  Amount: $100.00
  Flags: BLACKLIST: OFAC

⏱️ Analysis time: 28.1s
```

---

## 🔧 Настройка

### Переменные окружения

```bash
# Обязательные
TELEGRAM_BOT_TOKEN=your_bot_token

# Опциональные (для увеличения лимитов)
TRONGRID_API_KEY=your_trongrid_key

# Для AML проверок (опционально)
DB_HOST=localhost
DB_NAME=aml_platform_prod
DB_USER=aml_admin
DB_PASSWORD=your_password
```

### Получение Telegram Bot Token

1. Откройте [@BotFather](https://t.me/botfather) в Telegram
2. Отправьте `/newbot`
3. Следуйте инструкциям
4. Скопируйте токен в `.env`

---

## ⚡ Производительность

| Команда | Время | Что проверяется |
|---------|-------|-----------------|
| `/check` | 2-5s | Баланс, последние транзакции, базовый анализ |
| `/history` | 15-30s | Полная история, паттерны, источники |
| `/sources` | 20-40s | Детальный анализ всех источников |

---

## 🔐 Безопасность

- ✅ Валидация всех адресов перед проверкой
- ✅ Rate limiting для TronGrid API
- ✅ Обработка ошибок и таймаутов
- ✅ Безопасное хранение токенов в `.env`

---

## 🆘 Troubleshooting

### Проблема: Бот не отвечает

**Решение:**
- Проверьте `TELEGRAM_BOT_TOKEN` в `.env`
- Убедитесь, что бот запущен
- Проверьте логи на ошибки

### Проблема: Ошибка при проверке адреса

**Решение:**
- Проверьте формат адреса (должен начинаться с 'T', 34 символа)
- Убедитесь, что TronGrid API доступен
- Проверьте интернет соединение

### Проблема: Медленная работа

**Решение:**
- Используйте `/check` для быстрой проверки
- `/history` и `/sources` требуют больше времени
- Добавьте TronGrid API ключ для увеличения лимитов

---

## 📚 Связанная документация

- [TronGrid Integration](TRONGRID_INTEGRATION.md)
- [AML Integration](TRONGRID_AML_INTEGRATION.md)
- [Quick Start](TRONGRID_QUICKSTART.md)

---

## ✅ Готово к использованию!

Бот готов к работе. Запустите его и начните проверять адреса! 🚀
