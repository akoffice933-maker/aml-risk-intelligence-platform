# 🔄 Инструкция по перезапуску бота

## ⚠️ ВАЖНО: Перезапуск необходим!

После исправлений кода **обязательно перезапустите бота**, иначе изменения не применятся.

---

## 🚀 Шаги для перезапуска

### 1. Остановить текущий бот

Если бот запущен в терминале:
- Нажмите **Ctrl+C** в терминале, где запущен бот
- Дождитесь полной остановки

Если бот запущен как служба:
```bash
# Windows
net stop aml-telegram-bot

# Или через Task Manager
# Найдите процесс python.exe с aml_telegram_bot.py
```

### 2. Проверить, что процесс остановлен

```bash
# Windows PowerShell
Get-Process python | Where-Object {$_.Path -like "*aml_telegram_bot*"}
```

Если процесс найден - завершите его:
```bash
Stop-Process -Name python -Force
```

### 3. Запустить бота заново

```bash
cd C:\AML-Platform\telegram_bot
python aml_telegram_bot.py
```

### 4. Проверить, что бот работает

В логах должно быть:
```
INFO - Bot started successfully
INFO - Waiting for updates...
```

---

## ✅ Проверка исправлений

### Тест 1: Проверить адрес с Risk Score 25

```
/check TWoRxkZ3JAE3BjxXdcNB9t1f29qwPvbDBT
```

**Ожидаемый результат:**
- Risk Score: 25/100
- Freeze Risk: 🟡 MEDIUM (или 🟢 LOW с увеличенной вероятностью)
- Avg Probability: ~12-15% (вместо 2.8%)

### Тест 2: Проверить, что нет ошибок

В логах не должно быть:
- ❌ `UnicodeDecodeError`
- ❌ `TypeError: '>' not supported between instances of 'int' and 'NoneType'`

---

## 🐛 Если ошибки остались

### Проблема: UnicodeDecodeError все еще происходит

**Решение:**
1. Проверьте `.env` файл - пароль не должен содержать не-UTF8 символы
2. Убедитесь, что файл сохранен в UTF-8 кодировке
3. Перезапустите бота

### Проблема: TypeError все еще происходит

**Решение:**
1. Убедитесь, что файл `aml_telegram_bot.py` сохранен с исправлениями
2. Проверьте строку 986-987 в файле
3. Перезапустите бота

---

## 📋 Checklist

После перезапуска проверьте:

- [ ] Бот запущен без ошибок
- [ ] Логи показывают "Bot started successfully"
- [ ] Проверка адреса работает
- [ ] Risk Score 25 показывает правильный Freeze Risk
- [ ] Нет ошибок UnicodeDecodeError
- [ ] Нет ошибок TypeError

---

## ✅ Готово!

**После перезапуска все исправления будут применены!**
