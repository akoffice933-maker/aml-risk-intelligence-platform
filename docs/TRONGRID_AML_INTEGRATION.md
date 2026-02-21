# 🔗 TronGrid API - Интеграция с AML системой

## Обзор

Этот документ описывает интеграцию **TronGrid API** с существующей **AML системой проверки** для глубокого анализа истории транзакций и источников средств.

---

## 🎯 Что делает интеграция

### Основные возможности:

1. **Получение истории транзакций** через TronGrid API
2. **Анализ источников средств** - идентификация всех адресов, от которых получены средства
3. **AML проверка источников** - проверка каждого источника через базы данных (blacklist, darknet)
4. **Расчет risk score** на основе истории транзакций
5. **Сохранение данных** в БД для дальнейшего анализа

---

## 🚀 Быстрый старт

### 1. Использование в коде

```python
from services.aml_trongrid_integration import AMLTronGridIntegration

async def check_address(address: str):
    integration = AMLTronGridIntegration()
    
    try:
        result = await integration.analyze_address_with_history(
            address,
            check_depth=2,      # Глубина проверки источников
            max_transactions=500 # Максимум транзакций
        )
        
        print(f"Risk Score: {result['risk_score']}/100")
        print(f"Risk Level: {result['risk_level']}")
        print(f"High-risk sources: {result['high_risk_sources']}")
        
    finally:
        await integration.close()
```

### 2. Тестирование

```bash
# Тест с адресом по умолчанию
python scripts/test-aml-trongrid-integration.py

# Тест с конкретным адресом
python scripts/test-aml-trongrid-integration.py TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r
```

---

## 📊 Структура результатов

### Формат ответа:

```python
{
    'address': str,                    # TRON адрес
    'risk_score': int,                 # Risk score 0-100
    'risk_level': str,                 # VERY_LOW, LOW, MEDIUM, HIGH, CRITICAL
    'transaction_count': int,          # Количество транзакций
    'unique_sources': int,             # Количество уникальных источников
    'high_risk_sources': int,          # Количество высокорисковых источников
    'source_analysis': {
        'unique_sources': List[str],   # Список всех источников
        'total_sources': int,          # Общее количество
        'top_sources': [               # Топ источников по объему
            {
                'address': str,
                'total_amount': float,
                'tx_count': int,
                'tokens': List[str],
                'first_seen': int,
                'last_seen': int
            }
        ],
        'total_incoming': float        # Общая сумма входящих
    },
    'aml_checks': {
        'checked_sources': Dict,       # Результаты проверки каждого источника
        'high_risk_sources': [         # Высокорисковые источники
            {
                'address': str,
                'risk_score': int,
                'risk_level': str,
                'flags': List[str],    # Причины риска
                'amount': float
            }
        ],
        'medium_risk_sources': List,   # Среднерисковые источники
        'total_checked': int
    },
    'risk_factors': List[str],         # Список обнаруженных факторов риска
    'analysis_time_ms': float,         # Время анализа в миллисекундах
    'timestamp': str                   # ISO timestamp
}
```

---

## 🔍 Как работает анализ

### Шаг 1: Получение истории транзакций

```python
transactions = await trongrid_client.get_complete_transaction_history(
    address,
    limit=500,
    include_trx=True,
    include_trc20=True
)
```

### Шаг 2: Анализ источников средств

Система группирует все входящие транзакции по адресам отправителей:

```python
sources = {
    'source_address_1': {
        'total_amount': 10000.0,
        'tx_count': 5,
        'tokens': ['USDT', 'TRX'],
        'first_seen': timestamp1,
        'last_seen': timestamp2
    },
    ...
}
```

### Шаг 3: AML проверка источников

Каждый источник проверяется через БД:

```sql
-- Проверка blacklist
SELECT * FROM aml.blacklist WHERE address = 'source_address';

-- Проверка darknet
SELECT * FROM aml.darknet_addresses WHERE address = 'source_address';
```

### Шаг 4: Расчет risk score

Risk score рассчитывается на основе:

1. **Высокорисковые источники** (+15 за каждый, до +50)
2. **Среднерисковые источники** (+5 за каждый, до +30)
3. **Количество уникальных источников** (слишком много = подозрительно)
4. **Паттерны транзакций** (velocity, smurfing, round amounts)

---

## 📈 Примеры использования

### Пример 1: Базовая проверка

```python
from services.aml_trongrid_integration import AMLTronGridIntegration

async def basic_check(address: str):
    integration = AMLTronGridIntegration()
    
    result = await integration.analyze_address_with_history(address)
    
    if result['risk_score'] >= 60:
        print(f"⚠️ HIGH RISK: {result['risk_score']}/100")
        print(f"High-risk sources: {result['high_risk_sources']}")
    else:
        print(f"✅ Risk acceptable: {result['risk_score']}/100")
    
    await integration.close()
```

### Пример 2: Интеграция с существующей проверкой

```python
async def enhanced_aml_check(address: str, amount: float):
    # 1. Базовая AML проверка (существующая система)
    basic_result = check_wallet_address_in_db(address, amount)
    
    # 2. Углубленный анализ через TronGrid
    integration = AMLTronGridIntegration()
    history_result = await integration.analyze_address_with_history(
        address,
        max_transactions=500
    )
    
    # 3. Объединение результатов
    final_risk_score = max(
        basic_result.get('calculated_risk_score', 0),
        history_result.get('risk_score', 0)
    )
    
    # 4. Дополнительные факторы из истории
    if history_result.get('high_risk_sources', 0) > 0:
        final_risk_score = min(100, final_risk_score + 20)
    
    return {
        'risk_score': final_risk_score,
        'basic_check': basic_result,
        'history_analysis': history_result
    }
```

### Пример 3: Мониторинг источников

```python
async def monitor_funding_sources(address: str):
    integration = AMLTronGridIntegration()
    
    result = await integration.analyze_address_with_history(address)
    
    # Получить все высокорисковые источники
    high_risk = result['aml_checks']['high_risk_sources']
    
    for source in high_risk:
        print(f"⚠️ High-risk source: {source['address']}")
        print(f"   Risk: {source['risk_score']}/100")
        print(f"   Flags: {', '.join(source['flags'])}")
        print(f"   Amount received: ${source['amount']:,.2f}")
    
    await integration.close()
```

---

## 🔧 Конфигурация

### Переменные окружения

```bash
# TronGrid API
TRONGRID_API_KEY=your_api_key_here

# PostgreSQL (для AML проверок)
DB_HOST=localhost
DB_PORT=5432
DB_NAME=aml_platform_prod
DB_USER=aml_admin
DB_PASSWORD=your_password
```

### Параметры анализа

```python
result = await integration.analyze_address_with_history(
    address,
    check_depth=2,          # 1-3: глубина проверки источников
    max_transactions=500    # Максимум транзакций для анализа
)
```

**Рекомендации:**
- `check_depth=1`: Быстрая проверка (только прямые источники)
- `check_depth=2`: Стандартная проверка (рекомендуется)
- `check_depth=3`: Глубокая проверка (медленнее, но точнее)

---

## 📊 Risk Factors

Система обнаруживает следующие факторы риска:

### Критические (Risk Score +50-100)

- **Blacklist match**: Адрес в blacklist (OFAC, ChainAbuse)
- **Darknet match**: Адрес связан с darknet
- **Multiple high-risk sources**: >3 высокорисковых источника

### Высокие (Risk Score +30-50)

- **High-risk funding sources**: Средства от высокорисковых адресов
- **Excessive unique sources**: >100 уникальных источников
- **Smurfing pattern**: >50 микроплатежей

### Средние (Risk Score +15-30)

- **Medium-risk sources**: Среднерисковые источники
- **High source count**: 50-100 уникальных источников
- **Round amounts**: >30% округленных сумм
- **Transaction imbalance**: Много входящих, мало исходящих

---

## 💾 Сохранение данных

Интеграция автоматически сохраняет:

1. **Профиль кошелька** в `aml.wallets`:
   - Адрес
   - Количество транзакций
   - Общий объем
   - Risk score
   - Даты первого/последнего использования

2. **История транзакций** в `aml.transaction_log`:
   - ID транзакции
   - От/Кому адреса
   - Сумма и валюта
   - Направление
   - Timestamp

---

## ⚡ Производительность

### Типичные времена выполнения:

- **100 транзакций**: 2-5 секунд
- **500 транзакций**: 5-15 секунд
- **1000 транзакций**: 15-30 секунд

*Время зависит от количества источников и глубины проверки*

### Оптимизация:

1. **Кэширование**: Результаты анализа кэшируются
2. **Ограничение транзакций**: Используйте `max_transactions` разумно
3. **Параллельная проверка**: Источники проверяются параллельно

---

## 🔐 Безопасность

1. **Валидация адресов**: Все адреса нормализуются перед проверкой
2. **Ограничение запросов**: Rate limiting для TronGrid API
3. **Безопасное хранение**: API ключи в переменных окружения

---

## 🆘 Troubleshooting

### Проблема: Нет транзакций

**Решение:**
- Проверьте правильность адреса
- Убедитесь, что адрес имеет транзакции в сети TRON

### Проблема: Медленный анализ

**Решение:**
- Уменьшите `max_transactions`
- Уменьшите `check_depth`
- Используйте кэширование

### Проблема: Ошибки БД

**Решение:**
- Проверьте подключение к PostgreSQL
- Убедитесь, что таблицы `aml.wallets` и `aml.transaction_log` существуют
- Проверьте права доступа пользователя БД

---

## 📚 Связанная документация

- [TronGrid Integration Guide](TRONGRID_INTEGRATION.md)
- [AML System Overview](../README.md)
- [Database Schema](../docs/DATABASE_SCHEMA.md)

---

## ✅ Готово к использованию!

Интеграция TronGrid API с AML системой готова. Теперь вы можете:

- ✅ Анализировать полную историю транзакций
- ✅ Проверять источники средств через AML базы
- ✅ Обнаруживать подозрительные паттерны
- ✅ Сохранять данные для дальнейшего анализа

**Удачи!** 🚀
