# 🤖 AML Telegram Bot

Telegram бот для проверки TRON адресов на риски отмывания денег с интеграцией TronGrid API.

## 🚀 Быстрый запуск

### 1. Установите зависимости

```bash
pip install python-telegram-bot aiohttp python-dotenv
```

Или установите все зависимости:

```bash
pip install -r requirements.txt
```

### 2. Настройте переменные окружения

Создайте или отредактируйте `.env` файл:

```bash
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TRONGRID_API_KEY=your_trongrid_api_key_here  # Опционально
```

**Как получить Telegram Bot Token:**
1. Откройте [@BotFather](https://t.me/botfather) в Telegram
2. Отправьте `/newbot`
3. Следуйте инструкциям
4. Скопируйте токен в `.env`

### 3. Запустите бота

**Windows:**
```bash
telegram_bot\start_bot.cmd
```

**Linux/Mac:**
```bash
python telegram_bot/aml_telegram_bot.py
```

## 📋 Команды

- `/start` - Приветственное сообщение
- `/check <address>` - Быстрая проверка адреса (2-5 сек)
- `/history <address>` - Полный анализ истории (15-30 сек)
- `/sources <address>` - Анализ источников средств (20-40 сек)
- `/help` - Подробная справка

## 📖 Примеры

```
/check TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r
/history TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r
/sources TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r
```

## 📚 Документация

Полная документация: `docs/TELEGRAM_BOT_TRONGRID.md`

## ⚠️ Требования

- Python 3.7+
- Telegram Bot Token
- Интернет соединение
- TronGrid API ключ (опционально, для увеличения лимитов)

## 🔧 Troubleshooting

**Бот не отвечает:**
- Проверьте `TELEGRAM_BOT_TOKEN` в `.env`
- Убедитесь, что бот запущен
- Проверьте логи

**Ошибка при проверке:**
- Проверьте формат адреса (должен начинаться с 'T', 34 символа)
- Убедитесь, что TronGrid API доступен

---

**Готово!** Запустите бота и начните проверять адреса! 🚀
