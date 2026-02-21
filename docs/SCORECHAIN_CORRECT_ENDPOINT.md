# ✅ Правильный endpoint для Scorechain Sanction List Free API

## 🔍 Найденная информация

**Правильный endpoint для Scorechain Sanction List Free API:**

### Endpoint
```
GET https://sanctions.api.scorechain.com/v1/addresses/{address}
```

**Важно:**
- Домен: `sanctions.api.scorechain.com` (НЕ `api.scorechain.com`)
- Путь: `/v1/addresses/{address}` (НЕ `/api/v3/address/{address}`)

### Аутентификация
```
Header: x-api-key
Value: {ваш_ключ}
```

**Важно:**
- Заголовок: `x-api-key` (строчными буквами)
- НЕ `X-API-Key` (с заглавными)
- НЕ `Authorization: Bearer`

---

## 📋 Пример использования

### Python
```python
import requests
import os

key = os.getenv('SCORECHAIN_API_KEY')
address = "TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r"

headers = {"x-api-key": key}
response = requests.get(
    f"https://sanctions.api.scorechain.com/v1/addresses/{address}",
    headers=headers
)

if response.status_code == 200:
    data = response.json()
    if data.get('isSanctioned'):
        print(f"⚠️ SANCTIONED: {data.get('name')}")
    else:
        print("✅ Not sanctioned")
```

### PowerShell
```powershell
$key = "2601feee-0ca7-4d81-a5db-0135475a4b08"
$address = "TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r"

$headers = @{ "x-api-key" = $key }
$response = Invoke-WebRequest -Uri "https://sanctions.api.scorechain.com/v1/addresses/$address" -Headers $headers

$json = $response.Content | ConvertFrom-Json
if ($json.isSanctioned) {
    Write-Host "⚠️ SANCTIONED: $($json.name)"
} else {
    Write-Host "✅ Not sanctioned"
}
```

### cURL
```bash
curl -H "x-api-key: 2601feee-0ca7-4d81-a5db-0135475a4b08" \
  "https://sanctions.api.scorechain.com/v1/addresses/TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r"
```

---

## 📊 Формат ответа

**Успешный ответ (200 OK):**
```json
{
  "isSanctioned": false,
  "name": null,
  "sanctionDate": null,
  "prettySanctionDate": null,
  "blockchain": null
}
```

**Если адрес в санкциях:**
```json
{
  "isSanctioned": true,
  "name": "Sanctioned Entity Name",
  "sanctionDate": 1234567890,
  "prettySanctionDate": "2024-01-01",
  "blockchain": "ethereum"
}
```

---

## ⚠️ Важные замечания

### Отличия от платного API

**Free API:**
- Домен: `sanctions.api.scorechain.com`
- Endpoint: `/v1/addresses/{address}`
- Заголовок: `x-api-key` (строчными)

**Платный API (если используется):**
- Домен: `api.scorechain.com`
- Endpoint: `/api/v3/address/{address}`
- Заголовок: `X-API-Key` (с заглавными)

### Ошибки

**401 Unauthorized:**
- Неправильный ключ
- Ключ неактивен
- Неправильный заголовок (используйте `x-api-key` строчными)

**404 Not Found:**
- Неправильный endpoint
- Используйте: `https://sanctions.api.scorechain.com/v1/addresses/{address}`

---

## ✅ Резюме

**Правильная конфигурация:**
- ✅ Endpoint: `https://sanctions.api.scorechain.com/v1/addresses/{address}`
- ✅ Заголовок: `x-api-key: {ключ}` (строчными буквами)
- ✅ Метод: GET

**Ключ в `.env`:**
```bash
SCORECHAIN_API_KEY=2601feee-0ca7-4d81-a5db-0135475a4b08
```

**Тестовый скрипт:**
```powershell
.\scripts\test-scorechain.ps1
```

---

## 🚀 Следующие шаги

1. **Протестировать в реальном окружении:**
   ```powershell
   .\scripts\test-scorechain.ps1
   ```

2. **Обновить код приложения:**
   - Использовать правильный endpoint: `https://sanctions.api.scorechain.com/v1/addresses/{address}`
   - Использовать правильный заголовок: `x-api-key` (строчными)

3. **Если все еще 401:**
   - Проверить статус ключа на Scorechain dashboard
   - Убедиться, что ключ для "Sanction List Free API"
   - Связаться с поддержкой Scorechain

---

## 📝 Документация

- Scorechain Free API: https://www.scorechain.com/resources/free-api-sanction-tool
- API Documentation: https://docs.scorechain.com/sanctioned-addresses/endpoints/sanction
- Техническая документация: https://tech-doc.api.scorechain.com/
