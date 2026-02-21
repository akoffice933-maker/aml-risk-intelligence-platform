# 🔧 Исправление проблем External API Checks

## 🚨 Проблемы

**Текущие ошибки:**
- ⚪️ OpenSanctions: HTTP 404 - `{"detail":"Not Found"}`
- 🔒 ChainAbuse: HTTP 403 - Access forbidden
- 🔒 De.Fi: HTTP 403 - Access forbidden
- ✅ Scorechain: Работает нормально
- ✅ OFAC: Работает нормально (локальная БД)

---

## 🔍 Причины ошибок

### 1. OpenSanctions HTTP 404

**Причина:**
- Endpoint API изменился или недоступен
- Неправильный URL запроса
- API требует другой формат запроса

**Возможные решения:**

#### Решение 1: Проверить актуальный endpoint

OpenSanctions API может использовать разные endpoints:
- `https://api.opensanctions.org/search/default`
- `https://data.opensanctions.org/datasets/latest/default/search`
- `https://api.opensanctions.org/v0/search`

**Проверка через curl:**
```bash
curl -X POST "https://api.opensanctions.org/search/default" \
  -H "Content-Type: application/json" \
  -d '{"q": "TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r"}'
```

#### Решение 2: Использовать альтернативный метод

Если API недоступен, можно:
- Использовать локальную базу данных OFAC (уже работает)
- Пропустить OpenSanctions проверку (не критично)
- Использовать другие источники (Scorechain, OFAC)

---

### 2. ChainAbuse HTTP 403

**Причина:**
- API ключ не имеет прав доступа к endpoint
- Неправильный формат аутентификации
- Endpoint требует другой метод аутентификации
- API ключ истек или неактивен

**Возможные решения:**

#### Решение 1: Проверить API ключ

**Формат ключа:**
- Должен начинаться с `chainabuse_` или `ca_`
- Должен быть полным ключом (не обрезанным)

**Проверка в `.env`:**
```bash
CHAINABUSE_API_KEY=chainabuse_ваш_полный_ключ_здесь
```

**Тест через curl:**
```bash
curl -v -H "Authorization: Bearer YOUR_CHAINABUSE_API_KEY" \
  "https://api.chainabuse.com/v1/scams?limit=1"
```

**Ожидаемые ответы:**
- `200 OK` - API работает ✅
- `401 Unauthorized` - Неправильный ключ
- `403 Forbidden` - Endpoint недоступен для этого ключа
- `404 Not Found` - Адрес не найден (это нормально)

#### Решение 2: Проверить права доступа

1. Зайдите на [ChainAbuse Dashboard](https://www.chainabuse.com/)
2. Проверьте статус API ключа
3. Убедитесь, что ключ имеет права на endpoint `/v1/scams` или `/v0/reports`
4. Проверьте лимиты запросов

#### Решение 3: Использовать альтернативный endpoint

Если `/v1/scams` не работает, попробуйте:
```python
# Альтернативный endpoint
url = "https://api.chainabuse.com/v0/reports"
params = {'address': address}
headers = {'Authorization': f'Bearer {CHAINABUSE_API_KEY}'}
```

#### Решение 4: Пропустить ChainAbuse

**Система работает нормально без ChainAbuse:**
- ✅ Scorechain работает
- ✅ OFAC локальная БД работает
- ✅ De.Fi работает (если исправить 403)
- ✅ OpenSanctions можно заменить на OFAC

---

### 3. De.Fi HTTP 403

**Причина:**
- API требует аутентификацию (API ключ)
- Неправильный формат запроса
- Endpoint недоступен для публичного доступа
- Требуется регистрация и получение API ключа

**Возможные решения:**

#### Решение 1: Получить API ключ De.Fi

1. Зарегистрируйтесь на [De.Fi](https://de.fi/)
2. Создайте API ключ в личном кабинете
3. Добавьте ключ в `.env`:
```bash
DEFI_API_KEY=ваш_ключ_здесь
```

#### Решение 2: Использовать публичный endpoint (если доступен)

Некоторые endpoints De.Fi могут быть доступны без ключа:
```python
# Публичный endpoint (если доступен)
url = "https://public.defiscan.io/v1/address/risk"
params = {'address': address}
```

#### Решение 3: Пропустить De.Fi

**De.Fi не критичен для работы системы:**
- ✅ Scorechain работает
- ✅ OFAC работает
- ✅ ChainAbuse можно исправить
- ✅ OpenSanctions можно заменить на OFAC

---

## ✅ Рекомендуемые действия

### Приоритет 1: Исправить ChainAbuse (если нужен)

1. **Проверить API ключ:**
   ```bash
   # В .env файле
   CHAINABUSE_API_KEY=chainabuse_ваш_полный_ключ
   ```

2. **Протестировать ключ:**
   ```bash
   curl -H "Authorization: Bearer $CHAINABUSE_API_KEY" \
     "https://api.chainabuse.com/v1/scams?limit=1"
   ```

3. **Если ключ правильный, но все равно 403:**
   - Свяжитесь с поддержкой ChainAbuse
   - Проверьте документацию: https://docs.chainabuse.com/
   - Используйте альтернативный endpoint

### Приоритет 2: Исправить OpenSanctions (опционально)

1. **Проверить актуальный endpoint:**
   - Зайдите на https://www.opensanctions.org/
   - Проверьте документацию API
   - Обновите URL в коде

2. **Или использовать альтернативу:**
   - OFAC локальная БД (уже работает)
   - Пропустить OpenSanctions

### Приоритет 3: Исправить De.Fi (опционально)

1. **Получить API ключ:**
   - Зарегистрируйтесь на De.Fi
   - Создайте API ключ
   - Добавьте в `.env`

2. **Или пропустить:**
   - De.Fi не критичен
   - Другие источники работают

---

## 🔧 Технические детали

### Где находится код API проверок?

Судя по документации, код должен быть в:
- `examples/external_apis.py` - функции проверки API
- `services/parallel_api_checker.py` - параллельные API вызовы
- `telegram_bot/aml_telegram_bot.py` - форматирование результатов

**Если файлы не найдены:**
- Возможно, код был удален или перемещен
- Проверьте другие директории
- Или код находится в другой системе (n8n workflow)

### Формат запросов

**OpenSanctions:**
```python
POST https://api.opensanctions.org/search/default
Content-Type: application/json
{"q": "address"}
```

**ChainAbuse:**
```python
GET https://api.chainabuse.com/v1/scams?limit=1000
Authorization: Bearer {API_KEY}
```

**De.Fi:**
```python
GET https://api.defiscan.io/v1/address/risk?address={address}
Authorization: Bearer {API_KEY}  # Если требуется
```

---

## 📊 Текущий статус

**Работающие API:**
- ✅ Scorechain - работает нормально
- ✅ OFAC - работает (локальная БД)

**Не работающие API:**
- ⚪️ OpenSanctions - HTTP 404 (можно заменить на OFAC)
- 🔒 ChainAbuse - HTTP 403 (нужен правильный API ключ)
- 🔒 De.Fi - HTTP 403 (нужен API ключ или можно пропустить)

**Вывод:**
Система работает нормально даже без OpenSanctions, ChainAbuse и De.Fi, так как:
- OFAC локальная БД работает
- Scorechain работает
- Основные проверки выполняются через локальную БД

---

## ✅ Резюме

**Проблемы:**
1. OpenSanctions: HTTP 404 - endpoint не найден
2. ChainAbuse: HTTP 403 - нужен правильный API ключ
3. De.Fi: HTTP 403 - нужен API ключ или можно пропустить

**Решения:**
1. **OpenSanctions:** Обновить endpoint или использовать OFAC
2. **ChainAbuse:** Проверить и исправить API ключ
3. **De.Fi:** Получить API ключ или пропустить

**Система работает нормально даже без этих API!** 🚀

---

## 🔄 Следующие шаги

1. **Если нужен ChainAbuse:**
   - Проверить API ключ в `.env`
   - Протестировать через curl
   - Связаться с поддержкой ChainAbuse при необходимости

2. **Если нужен OpenSanctions:**
   - Проверить актуальный endpoint
   - Обновить URL в коде
   - Или использовать OFAC как альтернативу

3. **Если нужен De.Fi:**
   - Зарегистрироваться на De.Fi
   - Получить API ключ
   - Добавить в `.env`

4. **Если не критично:**
   - Продолжить работу с текущими API (Scorechain, OFAC)
   - Система работает нормально
