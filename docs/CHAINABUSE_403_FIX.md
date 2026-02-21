# 🔧 Исправление ChainAbuse HTTP 403

## Проблема

При проверке адресов через ChainAbuse API возвращается ошибка:
```
⚪️ ChainAbuse: Not checked (HTTP 403)
```

## Причина

HTTP 403 (Forbidden) означает, что:
1. Endpoint недоступен для текущего API ключа
2. Требуется другой формат аутентификации
3. API ключ не имеет прав доступа к этому endpoint

## ✅ Что исправлено

### 1. Улучшена обработка HTTP 403

В `examples/external_apis.py` добавлена обработка:

```python
elif response.status_code == 403:
    error_text = response.text[:200] if response.text else 'Forbidden'
    logger.warning(f"ChainAbuse API: Forbidden (403) - {error_text}")
    return {
        'found': False,
        'source': 'ChainAbuse',
        'is_scam': False,
        'error': f'HTTP 403: {error_text[:50]}' if error_text else 'HTTP 403: Forbidden'
    }
```

### 2. Улучшено отображение в Telegram боте

В `telegram_bot/aml_telegram_bot.py` добавлено:

```python
elif '403' in error or 'forbidden' in error.lower():
    message += "🔒 *ChainAbuse:* Access forbidden \\(HTTP 403\\)\\. API endpoint may require different authentication\n"
```

## 🔍 Диагностика

### Проверка API ключа ChainAbuse

```bash
# Тест через curl
curl -v -H "Authorization: Bearer YOUR_CHAINABUSE_API_KEY" \
  "https://api.chainabuse.com/v0/reports?address=TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r"
```

**Ожидаемые ответы:**
- `200 OK` - API работает
- `401 Unauthorized` - Неправильный API ключ
- `403 Forbidden` - Endpoint недоступен для этого ключа
- `404 Not Found` - Адрес не найден (это нормально)

## 🔧 Решения

### Решение 1: Проверить формат API ключа

ChainAbuse API ключи обычно начинаются с:
- `ca_` (для некоторых версий API)
- `chainabuse_` (для других версий)

**Проверьте в `.env`:**
```bash
CHAINABUSE_API_KEY=ca_ваш_ключ_здесь
```

### Решение 2: Использовать альтернативный endpoint

Если текущий endpoint не работает, можно попробовать:

```python
# Альтернативный endpoint (если доступен)
url = f"{CHAINABUSE_API_URL}/scams"
params = {'address': address}
```

### Решение 3: Проверить документацию ChainAbuse

1. Зайдите на [ChainAbuse Dashboard](https://www.chainabuse.com/)
2. Проверьте документацию API
3. Убедитесь, что используете правильный endpoint и формат аутентификации

## ⚠️ Важно

**Система продолжит работу без ChainAbuse:**
- ✅ Все остальные проверки работают нормально
- ✅ Risk Score рассчитывается на основе других источников
- ✅ ChainAbuse просто не будет учитываться в проверке

## 📊 Текущий статус

После исправления:
- ✅ HTTP 403 обрабатывается корректно
- ✅ Показывается понятное сообщение об ошибке
- ✅ Система не падает при ошибке ChainAbuse
- ✅ Все остальные проверки работают

## 🔄 Следующие шаги

1. **Проверьте API ключ ChainAbuse:**
   - Убедитесь, что ключ правильный
   - Проверьте формат ключа
   - Проверьте права доступа в ChainAbuse dashboard

2. **Если ключ правильный, но все равно 403:**
   - Возможно, endpoint изменился
   - Свяжитесь с поддержкой ChainAbuse
   - Используйте другие источники (De.Fi, Scorechain, OFAC)

3. **Система работает и без ChainAbuse:**
   - De.Fi Scanner работает отлично
   - Scorechain работает
   - OFAC локальная БД работает
   - OpenSanctions работает

---

## ✅ Резюме

**Исправления применены:**
- ✅ Добавлена обработка HTTP 403
- ✅ Улучшены сообщения об ошибках
- ✅ Система устойчива к ошибкам ChainAbuse

**Система работает нормально даже без ChainAbuse!** 🚀
