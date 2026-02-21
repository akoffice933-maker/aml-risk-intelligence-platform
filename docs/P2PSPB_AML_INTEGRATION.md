# Пошаговая инструкция: интеграция AML с P2Pspb_bot и сайтом на VPS

Интеграция AML Risk Intelligence (Python) с Node-ботом **P2Pspb_bot** и сайтом на одном VPS через HTTP API.

---

## Общая схема

```
[Пользователь] → P2Pspb_bot (Node) или Сайт
                        ↓
                 POST /aml-check (адрес)
                        ↓
            AML HTTP-сервис (Python, порт 8000)
                        ↓
            TronGrid + анализ + граф + (PDF)
                        ↓
                 JSON-ответ → бот/сайт показывает результат
```

---

## Шаг 1. Добавить проект P2Pspb_bot и сайта в рабочее пространство

1. Скопируйте папки на диск (если ещё не скопированы):
   - папку проекта **P2Pspb_bot** (Node-бот);
   - папку проекта **сайта** (frontend и, если есть, backend).

2. Откройте в Cursor/IDE общую папку, чтобы в одном workspace были:
   - `AML Risk Intelligence Platform` (или `AML-Platform`);
   - `P2Pspb_bot`;
   - папка сайта (например, `p2pspb_site` или `p2pspb-web`).

3. Запомните пути, например:
   - AML: `d:\AI Content OS\AML Risk Intelligence Platform`
   - Бот: `d:\...\P2Pspb_bot`
   - Сайт: `d:\...\p2pspb_site`

Дальнейшие шаги предполагают, что AML-проект и HTTP-сервис уже развёрнуты на VPS рядом с ботом и сайтом.

---

## Шаг 2. Поднять AML HTTP-сервис (Python) на VPS

### 2.1. Установить зависимости

В корне AML-проекта (там, где `requirements.txt`):

```bash
cd /path/to/AML-Risk-Intelligence-Platform
pip install -r requirements.txt
pip install fastapi uvicorn
```

(Либо добавьте в `requirements.txt`: `fastapi`, `uvicorn[standard]` и выполните `pip install -r requirements.txt`.)

### 2.2. Запустить API-сервер

**Важно:** запускайте из корня AML-проекта (там, где лежат папки `api/`, `services/`, `telegram_bot/`).

```bash
cd /path/to/AML-Risk-Intelligence-Platform
uvicorn api.aml_server:app --host 127.0.0.1 --port 8000
```

Для доступа с других машин (не через Nginx) можно использовать `--host 0.0.0.0`. На VPS лучше оставить `127.0.0.1` и отдавать API через Nginx.

Проверка с той же машины:

```bash
curl -X POST http://localhost:8000/aml-check \
  -H "Content-Type: application/json" \
  -d '{"address":"TYourTronAddressHere"}'
```

В ответ должен прийти JSON с полями `risk_score`, `risk_level`, `summary`, при необходимости `pdf_base64` и т.д.

### 2.3. Запуск через PM2 (рекомендуется на VPS)

Создайте в корне AML-проекта файл `ecosystem.config.cjs` (или используйте свой конфиг PM2):

```javascript
module.exports = {
  apps: [
    {
      name: 'aml-api',
      cwd: '/path/to/AML-Risk-Intelligence-Platform',
      script: 'uvicorn',
      args: 'api.aml_server:app --host 127.0.0.1 --port 8000',
      interpreter: 'python3',
      env: { TRONGRID_API_KEY: 'your_key_if_needed' },
    },
  ],
};
```

Команды:

```bash
pm2 start ecosystem.config.cjs
pm2 save
pm2 startup
```

Сервис будет доступен по `http://127.0.0.1:8000` (только локально). Доступ снаружи — через Nginx (шаг 4).

---

## Шаг 3. Интеграция в P2Pspb_bot (Node)

### 3.1. Куда встроить вызов

- Вариант А: отдельная команда, например `/aml` или «Проверить адрес».
- Вариант Б: при создании сделки / вводе адреса контрагента — автоматическая проверка и показ результата в том же чате.

### 3.2. Вызов AML API из Node

Установите HTTP-клиент (если ещё нет):

```bash
cd /path/to/P2Pspb_bot
npm install axios
```

Пример вызова (подставьте свой URL и способ получения `address`):

```javascript
const axios = require('axios');

const AML_API_URL = process.env.AML_API_URL || 'http://127.0.0.1:8000';

async function checkAddressAML(address) {
  try {
    const { data } = await axios.post(`${AML_API_URL}/aml-check`, {
      address: address.trim(),
    }, {
      timeout: 60000,
      headers: { 'Content-Type': 'application/json' },
    });
    return { success: true, data };
  } catch (err) {
    console.error('AML check failed:', err.message);
    return { success: false, error: err.response?.data?.detail || err.message };
  }
}
```

### 3.3. Формирование сообщения в Telegram

Пример использования в обработчике команды/сцены:

```javascript
const result = await checkAddressAML(userProvidedAddress);
if (!result.success) {
  await ctx.reply('Проверка адреса временно недоступна. Попробуйте позже.');
  return;
}

const { risk_score, risk_level, summary, graph, pdf_base64 } = result.data;
const message = [
  `AML проверка: ${userProvidedAddress.slice(0, 10)}...`,
  `Риск: ${risk_score}/100 (${risk_level})`,
  summary,
  graph ? `Граф: узлов ${graph.num_nodes}, рёбер ${graph.num_edges}` : '',
].filter(Boolean).join('\n');

await ctx.reply(message);

if (pdf_base64 && pdf_base64.length > 0) {
  const buf = Buffer.from(pdf_base64, 'base64');
  await ctx.replyWithDocument({ source: buf, filename: 'aml_report.pdf' });
}
```

При необходимости можно добавить кнопки, разбить сообщение на несколько и т.д.

### 3.4. Переменная окружения на VPS

В среде, где запущен P2Pspb_bot, задайте URL AML API (если не используете localhost):

```bash
export AML_API_URL=http://127.0.0.1:8000
```

Или в `.env`:

```
AML_API_URL=http://127.0.0.1:8000
```

---

## Шаг 4. Nginx: общий доступ к сайту, бэкенду и AML API

Если сайт и бот уже за Nginx, добавьте проксирование на AML API.

### 4.1. Отдельный поддомен (например, api-aml.p2pspb.ru)

В конфиг Nginx (site-available для этого домена):

```nginx
server {
    listen 80;
    server_name api-aml.p2pspb.ru;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 90;
    }
}
```

Тогда в Node-боте и на бэкенде сайта используйте `AML_API_URL=https://api-aml.p2pspb.ru`.

### 4.2. Префикс на том же домене (например, p2pspb.ru/aml-api/)

В конфиг того же домена, где крутится сайт:

```nginx
location /aml-api/ {
    proxy_pass http://127.0.0.1:8000/;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_read_timeout 90;
}
```

Тогда базовый URL для запросов: `https://p2pspb.ru/aml-api` (например, `POST https://p2pspb.ru/aml-api/aml-check`).

После правок:

```bash
sudo nginx -t
sudo systemctl reload nginx
```

---

## Шаг 5. Интеграция с сайтом

Рекомендуется не дергать AML API напрямую с фронтенда, а через ваш Node-бэкенд (или тот же бот, если он отдаёт API для сайта).

### 5.1. Сайт с отдельным Node-бэкендом

- На бэкенде добавить маршрут, например `POST /api/check-address` или `POST /api/aml-check`.
- Внутри этого маршрута вызвать AML API (`POST http://127.0.0.1:8000/aml-check` с телом `{ "address": "..." }`).
- Вернуть клиенту только нужные поля (risk_score, risk_level, summary, ссылку на PDF или base64 — по вашему решению).
- На фронте: форма «Проверить адрес» → запрос на ваш бэкенд → отображение результата и при необходимости кнопка «Скачать отчёт».

### 5.2. Сайт без бэкенда (только статика)

- Поднять минимальный Node-сервер (Express/Fastify), который принимает запрос с сайта и проксирует его на `http://127.0.0.1:8000/aml-check`.
- Сайт обращается только к этому Node-маршруту (например, `POST /api/aml-check`), не к Python напрямую.

Так вы сохраняете единую точку входа и при необходимости можете добавить авторизацию, лимиты и логирование.

---

## Шаг 6. Контракт API (для разработки бота и сайта)

### Запрос

- **Метод:** `POST`
- **URL:** `http://localhost:8000/aml-check` (или ваш Nginx URL).
- **Тело (JSON):**

```json
{
  "address": "TYourTronAddress...",
  "include_pdf": false
}
```

- `address` — обязательный, TRON-адрес.
- `include_pdf` — необязательный, по умолчанию `false`. Если `true`, в ответе будет поле `pdf_base64` с отчётом в base64.

### Ответ (успех, 200)

Тело запроса может содержать `include_pdf: true`, тогда в ответе будет поле `pdf_base64` с отчётом.

```json
{
  "ok": true,
  "address": "T...",
  "risk_score": 45,
  "risk_level": "MEDIUM",
  "summary": "Краткое текстовое резюме для пользователя",
  "transaction_count": 120,
  "unique_sources": 30,
  "graph": {
    "num_nodes": 31,
    "num_edges": 120,
    "total_volume": 15000.50,
    "graph_density": 0.12
  },
  "risk_factors": ["фактор 1", "фактор 2"],
  "pdf_base64": "base64 строка или null, если include_pdf не передавали"
}
```

При ошибке (неверный адрес, таймаут, ошибка анализа):

- Код 4xx/5xx, в теле можно вернуть `{ "ok": false, "error": "описание" }`.

---

## Шаг 7. Порты и безопасность на VPS

- AML API слушает на `127.0.0.1:8000` — снаружи не доступен.
- Доступ снаружи только через Nginx (по HTTPS).
- В Nginx при необходимости добавьте rate limit и ограничение по IP для `/aml-api/` или отдельного поддомена.
- Секреты (TronGrid API key, ключи БД) храните в переменных окружения или в защищённом конфиге, не в коде.

---

## Краткий чеклист

| Шаг | Действие |
|-----|----------|
| 1 | Добавить папки P2Pspb_bot и сайта в workspace |
| 2 | Установить зависимости AML, запустить `uvicorn api.aml_server:app --host 127.0.0.1 --port 8000` |
| 3 | Запустить AML API через PM2, проверить `curl POST /aml-check` |
| 4 | В P2Pspb_bot добавить вызов `POST /aml-check`, форматировать ответ и отправлять в Telegram (и при необходимости PDF) |
| 5 | Настроить Nginx: проксирование на 127.0.0.1:8000 по префиксу или поддомену |
| 6 | На сайте вызывать AML через свой бэкенд (или через отдельный Node-прокси), не с фронта напрямую |
| 7 | Задать `AML_API_URL` в окружении бота/бэкенда и проверить сценарии проверки адреса |

После этого AML будет единым сервисом для и бота P2Pspb_bot, и сайта на VPS.
