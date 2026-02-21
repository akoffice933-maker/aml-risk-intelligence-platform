# ✅ Правильные конфигурации для всех External API

## 📋 Текущий статус из проверки

**Результат проверки адреса `TWoRxkZ3JAE3BjxXdcNB9t1f29qwPvbDBT`:**
- ⚪ OpenSanctions: HTTP 404 - `{"detail":"Not Found"}`
- 🔒 ChainAbuse: HTTP 403 - Access forbidden
- ✅ Scorechain: Not sanctioned (работает!)
- 🔒 De.Fi: HTTP 403 - Access forbidden
- ✅ OFAC: Not sanctioned (работает!)

---

## ✅ Правильные конфигурации

### 1. Scorechain API ✅

**Статус:** Работает, но можно улучшить endpoint

**Правильная конфигурация для Sanction List Free API:**
```python
import os
import requests

address = "TWoRxkZ3JAE3BjxXdcNB9t1f29qwPvbDBT"
key = os.getenv('SCORECHAIN_API_KEY')  # 2601feee-0ca7-4d81-a5db-0135475a4b08

# Правильный endpoint для Free API
url = f"https://sanctions.api.scorechain.com/v1/addresses/{address}"

# Заголовок (строчными буквами!)
headers = {"x-api-key": key}

response = requests.get(url, headers=headers, timeout=5)

if response.status_code == 200:
    data = response.json()
    if data.get('isSanctioned'):
        print(f"⚠️ SANCTIONED: {data.get('name')}")
    else:
        print("✅ Not sanctioned")
```

**Ключ в `.env`:**
```bash
SCORECHAIN_API_KEY=2601feee-0ca7-4d81-a5db-0135475a4b08
```

**Важно:**
- Домен: `sanctions.api.scorechain.com` (НЕ `api.scorechain.com`)
- Путь: `/v1/addresses/{address}` (НЕ `/api/v3/address/{address}`)
- Заголовок: `x-api-key` (строчными, НЕ `X-API-Key`)

---

### 2. ChainAbuse API ⚠️

**Статус:** HTTP 403 - требуется исправление

**Правильная конфигурация:**
```python
import os
import requests

address = "TWoRxkZ3JAE3BjxXdcNB9t1f29qwPvbDBT"
key = os.getenv('CHAINABUSE_API_KEY')

# Вариант 1: /v1/scams
url = "https://api.chainabuse.com/v1/scams"
params = {"address": address, "limit": 1000}
headers = {"Authorization": f"Bearer {key}"}

response = requests.get(url, params=params, headers=headers, timeout=5)

# Вариант 2: /v0/reports (альтернатива)
if response.status_code == 403:
    url = f"https://api.chainabuse.com/v0/reports?address={address}"
    response = requests.get(url, headers=headers, timeout=5)
```

**Ключ в `.env`:**
```bash
CHAINABUSE_API_KEY=ca_V1liaDBhU2U2OWFVM3lsWDV5QWNNSXBILlBEYWpGZGpiT2kxTVJYKytEYjZ6OEE9PQ
```

**Проверка:**
1. Убедитесь, что ключ правильный и активен
2. Проверьте права доступа на https://www.chainabuse.com/
3. Попробуйте альтернативный endpoint `/v0/reports`

---

### 3. OpenSanctions API ⚠️

**Статус:** HTTP 404 - endpoint не найден

**Правильная конфигурация (попробовать разные endpoints):**
```python
import requests

address = "TWoRxkZ3JAE3BjxXdcNB9t1f29qwPvbDBT"

# Попробовать разные endpoints
endpoints = [
    "https://api.opensanctions.org/search/default",
    "https://data.opensanctions.org/datasets/latest/default/search",
    "https://api.opensanctions.org/v0/search"
]

for endpoint in endpoints:
    try:
        response = requests.post(
            endpoint,
            json={"q": address},
            headers={"Content-Type": "application/json"},
            timeout=5
        )
        if response.status_code == 200:
            data = response.json()
            print(f"✅ OpenSanctions: {endpoint} работает")
            break
    except Exception as e:
        print(f"❌ {endpoint}: {e}")
        continue
```

**Альтернатива:**
- Использовать OFAC локальную БД (уже работает)
- Пропустить OpenSanctions (не критично)

---

### 4. De.Fi API ⚠️

**Статус:** HTTP 403 - требуется API ключ

**Правильная конфигурация (если получите ключ):**
```python
import os
import requests

address = "TWoRxkZ3JAE3BjxXdcNB9t1f29qwPvbDBT"
key = os.getenv('DEFI_API_KEY')

url = f"https://api.defiscan.io/v1/address/risk?address={address}"
headers = {"Authorization": f"Bearer {key}"}

response = requests.get(url, headers=headers, timeout=5)
```

**Если ключа нет:**
- Пропустить De.Fi (не критично)
- Использовать другие источники

---

### 5. OFAC API ✅

**Статус:** Работает (локальная БД)

**Не требует изменений** - работает через локальную PostgreSQL БД

---

## 🔧 Где обновить код

**Код должен быть в одном из этих мест:**

1. **`examples/python_example.py`** - функции проверки API
2. **`services/parallel_api_checker.py`** - параллельные API вызовы
3. **`telegram_bot/aml_telegram_bot.py`** - форматирование результатов
4. **n8n workflow** - если используется n8n
5. **Другой сервис/система** - если код находится в другом месте

**Если файлы не найдены:**
- Проверьте другие директории
- Проверьте, откуда приходят результаты проверки
- Обновите код в соответствующей системе

---

## 📊 Сводная таблица

| API | Endpoint | Заголовок | Ключ в .env | Статус |
|-----|----------|-----------|-------------|--------|
| **Scorechain** | `https://sanctions.api.scorechain.com/v1/addresses/{address}` | `x-api-key` | ✅ | ✅ Работает |
| **ChainAbuse** | `https://api.chainabuse.com/v1/scams` | `Authorization: Bearer` | ✅ | ⚠️ 403 |
| **OpenSanctions** | `https://api.opensanctions.org/search/default` | Нет | ❌ | ⚠️ 404 |
| **De.Fi** | `https://api.defiscan.io/v1/address/risk?address={address}` | `Authorization: Bearer` | ❌ | ⚠️ 403 |
| **OFAC** | Локальная БД | Нет | ❌ | ✅ Работает |

---

## ✅ Рекомендации

### Приоритет 1: Исправить ChainAbuse

1. Проверить ключ на ChainAbuse dashboard
2. Убедиться, что используется правильный формат: `Authorization: Bearer {key}`
3. Попробовать альтернативный endpoint `/v0/reports`

### Приоритет 2: Обновить Scorechain endpoint

1. Обновить endpoint на `https://sanctions.api.scorechain.com/v1/addresses/{address}`
2. Убедиться, что используется заголовок `x-api-key` (строчными)

### Приоритет 3: OpenSanctions и De.Fi

1. **OpenSanctions:** Попробовать разные endpoints или использовать OFAC
2. **De.Fi:** Получить API ключ или пропустить

---

## 🚀 Следующие шаги

1. **Найти код API проверок:**
   - Проверить все директории проекта
   - Проверить n8n workflows
   - Проверить другие системы

2. **Обновить конфигурации:**
   - ChainAbuse: правильный формат аутентификации
   - Scorechain: правильный endpoint для Free API
   - OpenSanctions: попробовать разные endpoints

3. **Протестировать:**
   - Запустить проверку адреса
   - Проверить результаты

---

## 📝 Документация

- ChainAbuse: `docs/CHAINABUSE_KEY_ADDED.md`
- Scorechain: `docs/SCORECHAIN_CORRECT_ENDPOINT.md`
- Общие проблемы: `docs/EXTERNAL_API_ISSUES_FIX.md`
- Руководство по исправлению: `docs/EXTERNAL_API_FIX_GUIDE.md`
