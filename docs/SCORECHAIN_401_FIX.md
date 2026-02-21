# 🔧 Исправление Scorechain API 401 Unauthorized

## 🚨 Проблема

**Ошибка:** HTTP 401 (Unauthorized) при попытке использовать Scorechain API

**Ключ:** `2601feee-0ca7-4d81-a5db-0135475a4b08`  
**Тип:** Scorechain's Sanction List Free API

---

## 🔍 Возможные причины

### 1. Неправильный endpoint

**Sanction List Free API** может использовать другой endpoint, не стандартный `/api/v3/address/{address}`.

**Возможные варианты:**
- `/api/v1/sanctions/{address}`
- `/api/sanction-list/{address}`
- `/api/free/sanctions/{address}`
- Отдельный домен для Free API

### 2. Неправильный формат аутентификации

**Проверенные варианты (все дают 401):**
- ❌ `X-API-Key: {key}`
- ❌ `Authorization: Bearer {key}`
- ❌ `API-Key: {key}`
- ❌ Query parameter `?api_key={key}`

### 3. Ключ неактивен или неправильный

- Ключ может быть неактивирован
- Ключ может быть для другого типа API
- Ключ может требовать активации на dashboard

---

## ✅ Решения

### Решение 1: Проверить документацию Scorechain

1. **Зайти на Scorechain dashboard:**
   - https://www.scorechain.com/
   - Войти в аккаунт
   - Проверить статус API ключа

2. **Проверить документацию:**
   - https://tech-doc.api.scorechain.com/
   - Найти раздел "Sanction List Free API"
   - Проверить правильный endpoint и формат аутентификации

### Решение 2: Проверить email с ключом

**В письме с ключом должно быть:**
- Правильный endpoint для Sanction List Free API
- Инструкции по использованию
- Примеры запросов

**Проверьте:**
- Формат заголовка
- Правильный URL
- Дополнительные параметры

### Решение 3: Связаться с поддержкой Scorechain

Если документация не помогает:
1. Написать в поддержку Scorechain
2. Указать тип API: "Sanction List Free API"
3. Указать ключ (первые символы): `2601feee-...`
4. Спросить правильный endpoint и формат аутентификации

### Решение 4: Использовать альтернативу

**Если Scorechain не работает:**
- ✅ Использовать OFAC локальную БД (уже работает)
- ✅ Использовать ChainAbuse (добавлен ключ)
- ⚠️ Попробовать OpenSanctions (если endpoint доступен)

---

## 🔧 Технические детали

### Текущая конфигурация

**Ключ в `.env`:**
```bash
SCORECHAIN_API_KEY=2601feee-0ca7-4d81-a5db-0135475a4b08
```

**Протестированные endpoints:**
- ❌ `https://api.scorechain.com/api/v3/address/{address}`
- ❌ `https://api.scorechain.com/v3/address/{address}`
- ❌ `https://public-api.scorechain.com/api/v3/address/{address}`

**Протестированные форматы аутентификации:**
- ❌ `X-API-Key: {key}`
- ❌ `Authorization: Bearer {key}`
- ❌ `API-Key: {key}`
- ❌ Query parameter

---

## 📊 Статус

**Текущий статус:** ⚠️ Ошибка 401 - требуется проверка документации

**Альтернативы:**
- ✅ OFAC локальная БД работает
- ✅ ChainAbuse ключ добавлен
- ⚠️ Scorechain требует уточнения endpoint

---

## 🚀 Следующие шаги

1. **Проверить email с ключом:**
   - Найти правильный endpoint
   - Проверить формат аутентификации
   - Проверить примеры использования

2. **Проверить Scorechain dashboard:**
   - Статус ключа
   - Документацию API
   - Примеры запросов

3. **Если не помогает:**
   - Связаться с поддержкой Scorechain
   - Использовать альтернативные источники (OFAC, ChainAbuse)

---

## 📝 Примечания

**Scorechain Sanction List Free API:**
- Это бесплатный API
- Может иметь ограничения
- Может использовать отдельные endpoints

**Важно:**
- Проверьте email с ключом - там должна быть документация
- Free API может отличаться от платного API
- Endpoint может быть другим для Free версии

---

## ✅ Резюме

**Проблема:** HTTP 401 при использовании Scorechain API

**Возможные причины:**
1. Неправильный endpoint для Free API
2. Неправильный формат аутентификации
3. Ключ неактивен

**Рекомендации:**
1. Проверить email с ключом
2. Проверить документацию Scorechain
3. Связаться с поддержкой при необходимости
4. Использовать альтернативы (OFAC, ChainAbuse)
