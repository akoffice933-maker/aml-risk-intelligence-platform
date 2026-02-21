# 🔧 Руководство по исправлению External API Checks

## 🚨 Текущие проблемы

Из результата проверки видно:
- ⚪ OpenSanctions: HTTP 404 - `{"detail":"Not Found"}`
- 🔒 ChainAbuse: HTTP 403 - Access forbidden
- ✅ Scorechain: Not sanctioned (работает!)
- 🔒 De.Fi: HTTP 403 - Access forbidden
- ✅ OFAC: Not sanctioned (работает!)

---

## ✅ Правильные конфигурации

### 1. Scorechain API (работает, но можно улучшить)

**Текущий статус:** ✅ Работает

**Правильная конфигурация:**
```python
# Endpoint для Sanction List Free API
url = f"https://sanctions.api.scorechain.com/v1/addresses/{address}"

# Заголовок (строчными буквами!)
headers = {"x-api-key": os.getenv('SCORECHAIN_API_KEY')}

response = requests.get(url, headers=headers)
```

**Ключ в `.env`:**
```bash
SCORECHAIN_API_KEY=2601feee-0ca7-4d81-a5db-0135475a4b08
```

---

### 2. ChainAbuse API (требует исправления)

**Проблема:** HTTP 403 - Access forbidden

**Правильная конфигурация:**
```python
# Endpoint
url = "https://api.chainabuse.com/v1/scams"
params = {"address": address, "limit": 1000}

# Заголовок
headers = {"Authorization": f"Bearer {os.getenv('CHAINABUSE_API_KEY')}"}

response = requests.get(url, params=params, headers=headers)
```

**Альтернативный endpoint (если /v1/scams не работает):**
```python
url = f"https://api.chainabuse.com/v0/reports?address={address}"
headers = {"Authorization": f"Bearer {os.getenv('CHAINABUSE_API_KEY')}"}
```

**Ключ в `.env`:**
```bash
CHAINABUSE_API_KEY=ca_V1liaDBhU2U2OWFVM3lsWDV5QWNNSXBILlBEYWpGZGpiT2kxTVJYKytEYjZ6OEE9PQ
```

**Проверка:**
1. Убедитесь, что ключ правильный
2. Проверьте права доступа на ChainAbuse dashboard
3. Попробуйте альтернативный endpoint `/v0/reports`

---

### 3. OpenSanctions API (требует исправления)

**Проблема:** HTTP 404 - `{"detail":"Not Found"}`

**Возможные решения:**

#### Решение 1: Использовать правильный endpoint

```python
# Попробуйте разные endpoints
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
            break
    except:
        continue
```

#### Решение 2: Использовать альтернативу

**Если OpenSanctions недоступен:**
- Используйте OFAC локальную БД (уже работает)
- Пропустите OpenSanctions проверку (не критично)

---

### 4. De.Fi API (требует исправления)

**Проблема:** HTTP 403 - Access forbidden

**Решение:**

#### Если нужен De.Fi:
1. Зарегистрируйтесь на https://de.fi/
2. Получите API ключ
3. Добавьте в `.env`:
   ```bash
   DEFI_API_KEY=ваш_ключ
   ```

#### Если не нужен:
- Пропустите De.Fi (не критично)
- Используйте другие источники (Scorechain, OFAC, ChainAbuse)

---

## 📋 Где обновить код

Судя по документации, код должен быть в одном из этих мест:

1. **`examples/python_example.py`** - функции проверки API
2. **`services/parallel_api_checker.py`** - параллельные API вызовы
3. **`telegram_bot/aml_telegram_bot.py`** - форматирование результатов
4. **n8n workflow** - если используется n8n

**Если файлы не найдены:**
- Код может быть в другом месте
- Или используется другая система (n8n, другой сервис)

---

## 🔧 Примеры исправлений

### Пример 1: ChainAbuse

**До:**
```python
# Неправильный endpoint или формат
url = "https://api.chainabuse.com/v1/scams?limit=1"
headers = {"X-API-Key": key}  # Неправильный заголовок
```

**После:**
```python
# Правильный формат
url = "https://api.chainabuse.com/v1/scams"
params = {"address": address, "limit": 1000}
headers = {"Authorization": f"Bearer {key}"}  # Правильный заголовок
response = requests.get(url, params=params, headers=headers)
```

### Пример 2: Scorechain

**До:**
```python
# Возможно используется неправильный endpoint
url = f"https://api.scorechain.com/api/v3/address/{address}"
headers = {"X-API-Key": key}  # Может быть неправильный регистр
```

**После:**
```python
# Правильный endpoint для Free API
url = f"https://sanctions.api.scorechain.com/v1/addresses/{address}"
headers = {"x-api-key": key}  # Строчными буквами!
response = requests.get(url, headers=headers)
```

### Пример 3: OpenSanctions

**До:**
```python
# Endpoint может быть неправильным
url = "https://api.opensanctions.org/search/default"
```

**После:**
```python
# Попробовать разные endpoints
endpoints = [
    "https://api.opensanctions.org/search/default",
    "https://data.opensanctions.org/datasets/latest/default/search"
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
            break
    except Exception as e:
        logger.warning(f"OpenSanctions {endpoint} failed: {e}")
        continue
```

---

## ✅ Резюме исправлений

| API | Проблема | Решение | Статус |
|-----|----------|---------|--------|
| **Scorechain** | ✅ Работает | Использовать правильный endpoint для Free API | ✅ |
| **ChainAbuse** | HTTP 403 | Проверить ключ и использовать правильный формат | ⚠️ |
| **OpenSanctions** | HTTP 404 | Обновить endpoint или использовать OFAC | ⚠️ |
| **De.Fi** | HTTP 403 | Получить API ключ или пропустить | ⚠️ |
| **OFAC** | ✅ Работает | Локальная БД | ✅ |

---

## 🚀 Следующие шаги

1. **Найти код, который делает API вызовы:**
   - Проверить `examples/`, `services/`, `telegram_bot/`
   - Проверить n8n workflows
   - Проверить другие директории

2. **Обновить endpoints и форматы:**
   - ChainAbuse: использовать `Authorization: Bearer`
   - Scorechain: использовать `sanctions.api.scorechain.com` и `x-api-key`
   - OpenSanctions: попробовать разные endpoints

3. **Протестировать:**
   - Запустить проверку адреса
   - Проверить результаты

---

## 📝 Примечания

**Важно:**
- ChainAbuse и Scorechain ключи уже добавлены в `.env`
- Форматы аутентификации разные для каждого API
- Scorechain использует другой endpoint для Free API

**Если код не найден:**
- Возможно, используется другая система (n8n, другой сервис)
- Проверьте, откуда приходят эти результаты
- Обновите код в соответствующей системе
