# ✅ Исправления применены

## 🐛 Исправленные ошибки

### 1. ✅ UnicodeDecodeError при подключении к PostgreSQL

**Проблема:**
```
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xc2 in position 61: invalid continuation byte
```

**Исправление:**
- Добавлен `client_encoding='UTF8'` в `db_config` при инициализации
- Установка кодировки через `SET client_encoding TO 'UTF8'` в каждом соединении

**Файлы:**
- `services/aml_trongrid_integration.py`

---

### 2. ✅ TypeError при сравнении risk_score

**Проблема:**
```
TypeError: '>' not supported between instances of 'int' and 'NoneType'
```

**Исправление:**
- Изменено `params.get('risk_score', 0)` на `params.get('risk_score') or 0`
- Переменные `old_risk_score` и `new_risk_score` определены заранее

**Файлы:**
- `telegram_bot/aml_telegram_bot.py`

---

## 🧪 Тестирование

После исправлений система должна работать без ошибок:

1. ✅ Подключение к PostgreSQL с UTF-8 кодировкой
2. ✅ Корректное сравнение risk_score (обработка None)
3. ✅ TronGrid анализ сохраняется в БД

---

## 🚀 Готово!

**Все критические ошибки исправлены!**

Перезапустите бота и проверьте адрес - ошибки должны исчезнуть.
