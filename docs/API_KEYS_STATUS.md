# 📊 Статус API ключей

## ✅ Добавленные ключи

**Дата обновления:** 2026-01-24

### 1. ✅ ChainAbuse API

**Ключ в `.env`:**
```bash
CHAINABUSE_API_KEY=ca_V1liaDBhU2U2OWFVM3lsWDV5QWNNSXBILlBEYWpGZGpiT2kxTVJYKytEYjZ6OEE9PQ
```

**Статус:** ✅ Добавлен  
**Формат:** Правильный (начинается с `ca_`)  
**Аутентификация:** `Authorization: Bearer {key}`

**Тестовый скрипт:** `scripts/test-chainabuse.ps1`

---

### 2. ✅ Scorechain API

**Ключ в `.env`:**
```bash
SCORECHAIN_API_KEY=2601feee-0ca7-4d81-a5db-0135475a4b08
```

**Статус:** ✅ Добавлен  
**Тип:** Scorechain's Sanction List Free API  
**Формат:** Правильный (UUID формат)  
**Аутентификация:** `X-API-Key: {key}` (НЕ Bearer!)

**Тестовый скрипт:** `scripts/test-scorechain.ps1`

---

## ⚠️ Не добавленные API

### 3. De.Fi API

**Статус:** ⚠️ Не добавлен  
**Причина:** Требуется регистрация и получение ключа

**Как получить:**
1. Зарегистрироваться на https://de.fi/
2. Создать API ключ в личном кабинете
3. Добавить в `.env`:
   ```bash
   DEFI_API_KEY=ваш_ключ
   ```

---

### 4. OpenSanctions API

**Статус:** ⚠️ Проблема с endpoint  
**Причина:** Endpoint недоступен или изменился

**Альтернатива:** Использовать OFAC локальную БД (уже работает)

---

## 📋 Итоговая таблица

| API | Статус | Ключ в .env | Аутентификация | Тестовый скрипт |
|-----|--------|-------------|----------------|-----------------|
| **ChainAbuse** | ✅ Добавлен | ✅ | `Bearer {key}` | `test-chainabuse.ps1` |
| **Scorechain** | ✅ Добавлен | ✅ | `X-API-Key: {key}` | `test-scorechain.ps1` |
| **De.Fi** | ⚠️ Не добавлен | ❌ | Требуется регистрация | - |
| **OpenSanctions** | ⚠️ Проблема | ❌ | Публичный (если доступен) | - |
| **OFAC** | ✅ Работает | ❌ | Локальная БД | - |

---

## 🧪 Тестирование

### Проверка всех ключей

```powershell
cd "d:\AI Content OS\AML Risk Intelligence Platform"
.\scripts\test-apis-simple.ps1
```

### Индивидуальное тестирование

**ChainAbuse:**
```powershell
.\scripts\test-chainabuse.ps1
```

**Scorechain:**
```powershell
.\scripts\test-scorechain.ps1
```

---

## ⚠️ Важные замечания

### Формат аутентификации

**НЕ путайте форматы аутентификации:**

1. **ChainAbuse:**
   ```python
   headers = {"Authorization": "Bearer {key}"}
   ```

2. **Scorechain:**
   ```python
   headers = {"X-API-Key": "{key}"}  # НЕ Bearer!
   ```

3. **De.Fi (если добавите):**
   ```python
   headers = {"Authorization": "Bearer {key}"}
   ```

---

## 🔧 Использование в коде

### Пример для ChainAbuse

```python
import os
import requests

chainabuse_key = os.getenv('CHAINABUSE_API_KEY')
headers = {"Authorization": f"Bearer {chainabuse_key}"}
response = requests.get(
    "https://api.chainabuse.com/v1/scams?limit=1",
    headers=headers
)
```

### Пример для Scorechain

```python
import os
import requests

scorechain_key = os.getenv('SCORECHAIN_API_KEY')
headers = {"X-API-Key": scorechain_key}  # ВАЖНО: НЕ Bearer!
response = requests.get(
    f"https://api.scorechain.com/api/v3/address/{address}",
    headers=headers
)
```

---

## ✅ Резюме

**Добавлено:**
- ✅ ChainAbuse API ключ
- ✅ Scorechain API ключ

**Готово к использованию:**
- ✅ Оба ключа добавлены в `.env`
- ✅ Тестовые скрипты созданы
- ✅ Документация обновлена

**Требуется:**
- ⚠️ Тестирование в реальном окружении (вне sandbox)
- ⚠️ Проверка работы в приложении

---

## 🚀 Следующие шаги

1. **Протестировать в реальном окружении:**
   ```powershell
   .\scripts\test-chainabuse.ps1
   .\scripts\test-scorechain.ps1
   ```

2. **Проверить работу в приложении:**
   - Перезапустить приложение (если нужно)
   - Проверить результаты проверок адресов

3. **Если нужны дополнительные API:**
   - De.Fi: зарегистрироваться и получить ключ
   - OpenSanctions: проверить актуальный endpoint или использовать OFAC

---

## 📝 Документация

- ChainAbuse: `docs/CHAINABUSE_KEY_ADDED.md`
- Scorechain: `docs/SCORECHAIN_KEY_ADDED.md`
- Общие проблемы: `docs/EXTERNAL_API_ISSUES_FIX.md`
- Результаты тестов: `docs/API_TEST_RESULTS.md`
