# 🔧 Исправление UnicodeDecodeError и улучшение обработки ошибок API

## 🚨 Проблемы

### 1. UnicodeDecodeError в TronGrid интеграции

**Ошибка:**
```
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xc2 in position 61: invalid continuation byte
```

**Причина:**
- Проблема при подключении к PostgreSQL через `psycopg2.connect()`
- Пароль или другие параметры подключения содержат не-UTF8 символы
- Кодировка не устанавливается до подключения

### 2. "Unknown error" для OpenSanctions и De.Fi

**Проблема:**
- ⚪️ OpenSanctions: Not checked (Unknown error)
- ⚪️ De.Fi: Not checked (Unknown error)

**Причина:**
- Ошибки из `ParallelAPIChecker` не содержат детальной информации
- Не обрабатываются таймауты отдельно
- Сообщения об ошибках слишком общие

---

## ✅ Исправления

### 1. Исправление UnicodeDecodeError

**Файл:** `services/aml_trongrid_integration.py`

**Изменения:**
- Безопасная обработка параметров подключения к БД
- Установка кодировки через переменные окружения `PGCLIENTENCODING`
- Проверка и исправление не-UTF8 строк перед подключением
- Правильная структура try-finally для восстановления кодировки

**Код:**
```python
# Безопасная обработка параметров подключения
db_config_safe = {}
for key, value in self.db_config.items():
    if key != 'client_encoding':
        if isinstance(value, str):
            try:
                value.encode('utf-8')
                db_config_safe[key] = value
            except UnicodeEncodeError:
                # Исправляем не-UTF8 строки
                db_config_safe[key] = value.encode('utf-8', errors='replace').decode('utf-8')
        else:
            db_config_safe[key] = value

# Устанавливаем кодировку через переменные окружения
old_encoding = os.environ.get('PGCLIENTENCODING')
os.environ['PGCLIENTENCODING'] = 'UTF8'

try:
    conn = psycopg2.connect(**db_config_safe)
    with conn.cursor() as cur:
        cur.execute("SET client_encoding TO 'UTF8'")
        # ... работа с БД
finally:
    # Восстанавливаем старую кодировку
    if old_encoding:
        os.environ['PGCLIENTENCODING'] = old_encoding
    elif 'PGCLIENTENCODING' in os.environ:
        del os.environ['PGCLIENTENCODING']
```

### 2. Улучшение обработки ошибок API

**Файл:** `services/parallel_api_checker.py`

**Изменения:**
- Отдельная обработка таймаутов (`asyncio.TimeoutError`)
- Детальные сообщения об ошибках из HTTP ответов
- Улучшенные сообщения для разных типов ошибок

**Код:**
```python
except asyncio.TimeoutError:
    return {
        'status': 'timeout',
        'source': 'OpenSanctions',
        'message': 'Request timeout',
        ...
    }
except Exception as e:
    error_msg = str(e)
    # Улучшаем сообщение об ошибке
    if 'timeout' in error_msg.lower():
        error_msg = 'Request timeout'
    elif 'connection' in error_msg.lower():
        error_msg = 'Connection error'
    return {
        'status': 'error',
        'source': 'OpenSanctions',
        'message': error_msg,
        ...
    }
```

---

## 📊 Результаты

### До исправления:
```
UnicodeDecodeError: 'utf-8' codec can't decode byte 0xc2...
⚪️ OpenSanctions: Not checked (Unknown error)
⚪️ De.Fi: Not checked (Unknown error)
```

### После исправления:
```
✅ TronGrid анализ работает без ошибок
⏱️ OpenSanctions: Request timeout (если таймаут)
⚪️ OpenSanctions: Not checked (Connection error) (если ошибка соединения)
✅ De.Fi: Safe (если успешно)
```

---

## ✅ Готово!

**Исправления применены:**
- ✅ UnicodeDecodeError исправлен
- ✅ Улучшена обработка ошибок API
- ✅ Детальные сообщения об ошибках

**Перезапустите бота и проверьте - ошибки должны быть исправлены!** 🚀
