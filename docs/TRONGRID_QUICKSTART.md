# ⚡ TronGrid API - Быстрый старт

## 🎯 За 5 минут

### 1. Установка зависимостей

```bash
pip install aiohttp
```

Или установите все зависимости:

```bash
pip install -r requirements.txt
```

### 2. Настройка API ключа (опционально)

Добавьте в `.env`:

```bash
TRONGRID_API_KEY=your_api_key_here
```

**Где получить ключ:**
1. Зарегистрируйтесь на [TronGrid.io](https://www.trongrid.io/)
2. Создайте API ключ в личном кабинете
3. Скопируйте ключ в `.env`

### 3. Быстрый тест

```bash
# Тест с адресом по умолчанию
python scripts/test-trongrid.py

# Тест с конкретным адресом
python scripts/test-trongrid.py TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r
```

### 4. Использование в коде

```python
import asyncio
from services.trongrid_client import TronGridClient

async def main():
    async with TronGridClient() as client:
        # Получить транзакции
        txs = await client.get_trc20_transactions(
            "TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r",
            limit=100
        )
        print(f"Found {len(txs)} transactions")

asyncio.run(main())
```

## ✅ Готово!

Теперь вы можете использовать TronGrid API для получения транзакций TRON сети.

**Следующие шаги:**
- Прочитайте полную документацию: [TRONGRID_INTEGRATION.md](TRONGRID_INTEGRATION.md)
- Посмотрите примеры: `examples/trongrid_integration_example.py`
- Интегрируйте в вашу AML систему

---

**Проблемы?** См. [TRONGRID_INTEGRATION.md](TRONGRID_INTEGRATION.md#-troubleshooting)
