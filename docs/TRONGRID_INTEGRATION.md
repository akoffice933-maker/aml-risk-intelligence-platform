# 🔌 TronGrid API Integration Guide

## Обзор

Этот документ описывает интеграцию с **TronGrid API** для получения транзакций и данных из сети TRON.

**TronGrid** - это официальный API для доступа к данным блокчейна TRON, предоставляющий:
- История TRC20 транзакций
- История TRX транзакций
- Балансы аккаунтов
- Информацию о контрактах
- Данные о блоках

---

## 🚀 Быстрый старт

### 1. Получение API ключа (опционально, но рекомендуется)

1. Зарегистрируйтесь на [TronGrid.io](https://www.trongrid.io/)
2. Создайте API ключ в личном кабинете
3. Добавьте ключ в `.env`:

```bash
TRONGRID_API_KEY=your_api_key_here
```

**Примечание:** Без API ключа доступны бесплатные лимиты (5 запросов/сек). С ключом лимиты увеличиваются.

### 2. Использование в коде

```python
import asyncio
from services.trongrid_client import TronGridClient

async def main():
    # Инициализация клиента
    client = TronGridClient(api_key=os.getenv('TRONGRID_API_KEY'))
    
    try:
        address = "TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r"
        
        # Получить TRC20 транзакции
        trc20_txs = await client.get_trc20_transactions(address, limit=100)
        print(f"Found {len(trc20_txs)} TRC20 transactions")
        
        # Получить баланс
        balance = await client.get_account_balance(address)
        print(f"TRX Balance: {balance['trx_balance']} TRX")
        
        # Полная история
        all_txs = await client.get_complete_transaction_history(address, limit=500)
        print(f"Total transactions: {len(all_txs)}")
        
    finally:
        await client.close()

asyncio.run(main())
```

### 3. Тестирование

```bash
# Тест с адресом по умолчанию
python scripts/test-trongrid.py

# Тест с конкретным адресом
python scripts/test-trongrid.py TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r

# Или через CMD (Windows)
scripts\test-trongrid.cmd
```

---

## 📚 API Reference

### Класс `TronGridClient`

#### Инициализация

```python
client = TronGridClient(
    api_key: Optional[str] = None,  # API ключ (опционально)
    base_url: str = "https://api.trongrid.io"  # Базовый URL
)
```

#### Методы

##### `get_trc20_transactions()`

Получить TRC20 транзакции для адреса.

```python
transactions = await client.get_trc20_transactions(
    address: str,                    # TRON адрес
    limit: int = 200,                 # Максимум транзакций
    only_confirmed: bool = True,      # Только подтвержденные
    only_to: bool = False,            # Только входящие
    only_from: bool = False,          # Только исходящие
    contract_address: Optional[str] = None,  # Фильтр по контракту
    min_timestamp: Optional[int] = None,     # Минимальный timestamp
    max_timestamp: Optional[int] = None       # Максимальный timestamp
)
```

**Возвращает:** Список транзакций в формате:
```python
{
    'tx_id': str,              # ID транзакции
    'from': str,               # Адрес отправителя
    'to': str,                 # Адрес получателя
    'amount': float,           # Сумма
    'token': str,              # Символ токена (USDT, etc.)
    'token_address': str,      # Адрес контракта токена
    'decimals': int,           # Количество знаков после запятой
    'timestamp': int,          # Timestamp в миллисекундах
    'block_number': int,       # Номер блока
    'type': 'TRC20',          # Тип транзакции
    'direction': str,          # 'incoming' или 'outgoing'
    'counterparty': str,       # Адрес контрагента
    'confirmed': bool          # Подтверждена ли транзакция
}
```

##### `get_trx_transactions()`

Получить TRX транзакции (нативные транзакции TRON).

```python
transactions = await client.get_trx_transactions(
    address: str,
    limit: int = 200,
    only_confirmed: bool = True,
    only_to: bool = False,
    only_from: bool = False
)
```

**Возвращает:** Список TRX транзакций в аналогичном формате.

##### `get_account_balance()`

Получить баланс аккаунта (TRX + все TRC20 токены).

```python
balance = await client.get_account_balance(address: str)
```

**Возвращает:**
```python
{
    'address': str,
    'trx_balance': float,      # Баланс TRX
    'trc20_tokens': [         # Список TRC20 токенов
        {
            'contract_address': str,
            'balance': int,           # Баланс в минимальных единицах
            'decimals': int,
            'symbol': str,
            'formatted_balance': float # Баланс в читаемом формате
        },
        ...
    ]
}
```

##### `get_complete_transaction_history()`

Получить полную историю транзакций (TRX + TRC20).

```python
all_transactions = await client.get_complete_transaction_history(
    address: str,
    limit: int = 1000,
    include_trx: bool = True,      # Включить TRX транзакции
    include_trc20: bool = True     # Включить TRC20 транзакции
)
```

**Возвращает:** Объединенный список всех транзакций, отсортированный по времени (новые первыми).

##### `get_transaction_by_id()`

Получить транзакцию по ID.

```python
transaction = await client.get_transaction_by_id(tx_id: str)
```

**Возвращает:** Полные данные транзакции или `None` если не найдена.

##### `close()`

Закрыть HTTP сессию (важно для корректного завершения).

```python
await client.close()
```

---

## 🔧 Использование с async context manager

Рекомендуемый способ использования:

```python
async with TronGridClient(api_key=api_key) as client:
    transactions = await client.get_trc20_transactions(address)
    balance = await client.get_account_balance(address)
    # Сессия автоматически закроется при выходе
```

---

## ⚡ Rate Limiting

Клиент автоматически применяет rate limiting:
- Минимальная задержка между запросами: 100ms
- Консервативный лимит: 5 запросов/сек
- Автоматическая обработка HTTP 429 (Too Many Requests)
- Автоматический retry с задержкой

**С API ключом:**
- Лимиты увеличиваются в зависимости от тарифа
- Рекомендуется использовать API ключ для production

---

## 📊 Примеры использования

### Пример 1: Анализ транзакций адреса

```python
async def analyze_address(address: str):
    async with TronGridClient() as client:
        # Получить все транзакции
        all_txs = await client.get_complete_transaction_history(address, limit=1000)
        
        # Статистика
        total_incoming = sum(tx['amount'] for tx in all_txs if tx['direction'] == 'incoming')
        total_outgoing = sum(tx['amount'] for tx in all_txs if tx['direction'] == 'outgoing')
        
        # Группировка по токенам
        tokens = defaultdict(float)
        for tx in all_txs:
            if tx['direction'] == 'incoming':
                tokens[tx['token']] += tx['amount']
        
        print(f"Total incoming: ${total_incoming:,.2f}")
        print(f"Total outgoing: ${total_outgoing:,.2f}")
        print(f"Net flow: ${total_incoming - total_outgoing:,.2f}")
        print("\nTokens received:")
        for token, amount in sorted(tokens.items(), key=lambda x: x[1], reverse=True):
            print(f"  • {token}: {amount:,.2f}")
```

### Пример 2: Мониторинг конкретного токена

```python
async def monitor_usdt_transactions(address: str):
    async with TronGridClient() as client:
        # Получить только USDT транзакции
        usdt_contract = "TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t"  # USDT TRC20 контракт
        
        transactions = await client.get_trc20_transactions(
            address,
            limit=500,
            contract_address=usdt_contract
        )
        
        # Фильтр по времени (последние 24 часа)
        from datetime import datetime, timedelta
        yesterday = int((datetime.now() - timedelta(days=1)).timestamp() * 1000)
        
        recent_txs = [
            tx for tx in transactions 
            if tx['timestamp'] >= yesterday
        ]
        
        print(f"USDT transactions in last 24h: {len(recent_txs)}")
        for tx in recent_txs[:10]:
            print(f"  • {tx['direction']}: {tx['amount']:,.2f} USDT")
```

### Пример 3: Интеграция с AML проверкой

```python
async def check_address_with_history(address: str):
    async with TronGridClient() as client:
        # 1. Получить историю транзакций
        transactions = await client.get_complete_transaction_history(address, limit=500)
        
        # 2. Анализ источников средств
        incoming_sources = defaultdict(float)
        for tx in transactions:
            if tx['direction'] == 'incoming':
                source = tx['from']
                incoming_sources[source] += tx['amount']
        
        # 3. Проверить источники через AML систему
        from examples.python_example import check_wallet_address_in_db
        
        high_risk_sources = []
        for source_addr, amount in incoming_sources.items():
            result = check_wallet_address_in_db(source_addr, amount=amount)
            if result.get('calculated_risk_score', 0) >= 60:
                high_risk_sources.append({
                    'address': source_addr,
                    'amount': amount,
                    'risk_score': result['calculated_risk_score']
                })
        
        return {
            'total_transactions': len(transactions),
            'unique_sources': len(incoming_sources),
            'high_risk_sources': high_risk_sources
        }
```

---

## 🛠️ Обработка ошибок

Клиент автоматически обрабатывает:
- **HTTP 429 (Rate Limit)**: Автоматический retry с задержкой
- **Timeout**: Ошибка с сообщением
- **Network errors**: Логирование и проброс исключения

Пример обработки:

```python
try:
    transactions = await client.get_trc20_transactions(address)
except Exception as e:
    logger.error(f"Failed to get transactions: {e}")
    # Fallback логика
    transactions = []
```

---

## 📈 Производительность

### Оптимизация запросов

1. **Используйте лимиты разумно**: Не запрашивайте больше данных, чем нужно
2. **Кэширование**: Кэшируйте результаты для часто проверяемых адресов
3. **Параллельные запросы**: Используйте `asyncio.gather()` для параллельных запросов

```python
# Параллельное получение данных для нескольких адресов
addresses = ["addr1", "addr2", "addr3"]
tasks = [client.get_account_balance(addr) for addr in addresses]
balances = await asyncio.gather(*tasks)
```

### Типичные времена ответа

- **Баланс аккаунта**: 200-500ms
- **TRC20 транзакции (20)**: 300-800ms
- **TRC20 транзакции (200)**: 800-2000ms
- **Полная история (500)**: 1500-4000ms

*Времена зависят от нагрузки API и наличия API ключа*

---

## 🔐 Безопасность

1. **API ключи**: Храните API ключи в переменных окружения, не в коде
2. **Rate limiting**: Соблюдайте лимиты API для избежания блокировок
3. **Валидация адресов**: Всегда валидируйте TRON адреса перед запросами

```python
from services.trongrid_client import normalize_tron_address

address = normalize_tron_address(user_input)
if not address:
    raise ValueError("Invalid TRON address")
```

---

## 📝 Заметки

- TronGrid API бесплатен, но с лимитами
- API ключ увеличивает лимиты и приоритет запросов
- Все временные метки в миллисекундах (Unix timestamp * 1000)
- TRX суммы в "sun" (1 TRX = 1,000,000 sun)
- TRC20 суммы зависят от decimals токена (обычно 6 для USDT)

---

## 🆘 Troubleshooting

### Проблема: Rate limit exceeded

**Решение:**
- Используйте API ключ
- Увеличьте задержки между запросами
- Уменьшите количество параллельных запросов

### Проблема: Timeout errors

**Решение:**
- Проверьте интернет соединение
- Увеличьте timeout в клиенте
- Используйте API ключ для приоритетных запросов

### Проблема: Invalid address format

**Решение:**
- Используйте `normalize_tron_address()` для валидации
- TRON адреса должны начинаться с 'T' и иметь 34 символа

---

## 🔗 Полезные ссылки

- [TronGrid Documentation](https://www.trongrid.io/docs)
- [TronGrid API Explorer](https://www.trongrid.io/explorer)
- [TRON Developer Guide](https://developers.tron.network/)
- [TRON Address Format](https://developers.tron.network/docs/account)

---

## ✅ Чеклист интеграции

- [ ] Получен API ключ TronGrid (опционально)
- [ ] Добавлен `TRONGRID_API_KEY` в `.env`
- [ ] Установлены зависимости (`aiohttp`)
- [ ] Протестирован базовый функционал
- [ ] Интегрирован в основную систему проверок
- [ ] Добавлено кэширование результатов
- [ ] Настроен мониторинг производительности

---

**Готово!** Теперь вы можете использовать TronGrid API для получения транзакций TRON сети. 🚀
