"""
Тестовый скрипт для проверки интеграции с TronGrid API

Использование:
    python scripts/test-trongrid.py [address]

Примеры:
    python scripts/test-trongrid.py TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r
    python scripts/test-trongrid.py
"""

import sys
import os
import asyncio
import logging
from datetime import datetime

# Добавить корневую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Загрузить .env файл
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    # Если dotenv не установлен, попробуем загрузить вручную
    env_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    os.environ[key.strip()] = value.strip()

from services.trongrid_client import TronGridClient, normalize_tron_address

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def test_trongrid_integration(address: str = None):
    """Тестирование интеграции с TronGrid API"""
    
    print("=" * 60)
    print("TronGrid API Integration Test")
    print("=" * 60)
    
    # Проверка API ключа
    api_key = os.getenv('TRONGRID_API_KEY')
    if api_key:
        print(f"[OK] TRONGRID_API_KEY is set")
    else:
        print(f"[WARNING] TRONGRID_API_KEY not set (will use free tier limits)")
    
    # Тестовый адрес (Binance hot wallet по умолчанию)
    if not address:
        address = "TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r"
    
    # Нормализация адреса
    normalized = normalize_tron_address(address)
    if not normalized:
        print(f"[ERROR] Invalid TRON address: {address}")
        return False
    
    print(f"\n[TEST] Testing address: {normalized[:15]}...{normalized[-10:]}")
    print("-" * 60)
    
    # Инициализация клиента
    client = TronGridClient(api_key=api_key)
    
    try:
        # Тест 1: Получение баланса
        print("\n[TEST 1] Getting account balance...")
        start_time = datetime.now()
        balance = await client.get_account_balance(normalized)
        duration = (datetime.now() - start_time).total_seconds() * 1000
        
        print(f"  Duration: {duration:.0f} ms")
        print(f"  TRX Balance: {balance['trx_balance']:,.6f} TRX")
        print(f"  TRC20 Tokens: {len(balance['trc20_tokens'])}")
        
        if balance['trc20_tokens']:
            print("  Top TRC20 tokens:")
            for token in balance['trc20_tokens'][:5]:
                symbol = token.get('symbol', 'UNKNOWN')
                formatted = token.get('formatted_balance', 0)
                print(f"    • {symbol}: {formatted:,.2f}")
        
        # Тест 2: Получение TRC20 транзакций
        print("\n[TEST 2] Getting TRC20 transactions...")
        start_time = datetime.now()
        trc20_txs = await client.get_trc20_transactions(normalized, limit=20)
        duration = (datetime.now() - start_time).total_seconds() * 1000
        
        print(f"  Duration: {duration:.0f} ms")
        print(f"  Transactions retrieved: {len(trc20_txs)}")
        
        if trc20_txs:
            print("  Last 5 transactions:")
            for tx in trc20_txs[:5]:
                direction = tx['direction']
                amount = tx['amount']
                token = tx['token']
                timestamp = datetime.fromtimestamp(tx['timestamp'] / 1000) if tx['timestamp'] else None
                time_str = timestamp.strftime("%Y-%m-%d %H:%M") if timestamp else "N/A"
                print(f"    • {direction.upper()}: {amount:,.2f} {token} ({time_str})")
        
        # Тест 3: Получение TRX транзакций
        print("\n[TEST 3] Getting TRX transactions...")
        start_time = datetime.now()
        trx_txs = await client.get_trx_transactions(normalized, limit=20)
        duration = (datetime.now() - start_time).total_seconds() * 1000
        
        print(f"  Duration: {duration:.0f} ms")
        print(f"  Transactions retrieved: {len(trx_txs)}")
        
        if trx_txs:
            print("  Last 5 transactions:")
            for tx in trx_txs[:5]:
                direction = tx['direction']
                amount = tx['amount']
                timestamp = datetime.fromtimestamp(tx['timestamp'] / 1000) if tx['timestamp'] else None
                time_str = timestamp.strftime("%Y-%m-%d %H:%M") if timestamp else "N/A"
                print(f"    • {direction.upper()}: {amount:,.6f} TRX ({time_str})")
        
        # Тест 4: Полная история транзакций
        print("\n[TEST 4] Getting complete transaction history...")
        start_time = datetime.now()
        all_txs = await client.get_complete_transaction_history(normalized, limit=50)
        duration = (datetime.now() - start_time).total_seconds() * 1000
        
        print(f"  Duration: {duration:.0f} ms")
        print(f"  Total transactions: {len(all_txs)}")
        
        # Статистика по типам
        tx_types = {}
        for tx in all_txs:
            tx_type = tx.get('type', 'UNKNOWN')
            tx_types[tx_type] = tx_types.get(tx_type, 0) + 1
        
        print("  Transaction types:")
        for tx_type, count in tx_types.items():
            print(f"    • {tx_type}: {count}")
        
        # Статистика по направлениям
        directions = {}
        for tx in all_txs:
            direction = tx.get('direction', 'UNKNOWN')
            directions[direction] = directions.get(direction, 0) + 1
        
        print("  Transaction directions:")
        for direction, count in directions.items():
            print(f"    • {direction}: {count}")
        
        # Тест 5: Получение конкретной транзакции (если есть)
        if all_txs:
            test_tx_id = all_txs[0].get('tx_id')
            if test_tx_id:
                print(f"\n[TEST 5] Getting transaction by ID: {test_tx_id[:20]}...")
                start_time = datetime.now()
                tx_detail = await client.get_transaction_by_id(test_tx_id)
                duration = (datetime.now() - start_time).total_seconds() * 1000
                
                print(f"  Duration: {duration:.0f} ms")
                if tx_detail:
                    print(f"  [OK] Transaction found")
                else:
                    print(f"  [WARNING] Transaction not found")
        
        # Итоговый отчет
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        print(f"[OK] All tests completed successfully")
        print(f"[OK] Address: {normalized}")
        print(f"[OK] Balance retrieved: {balance['trx_balance']:,.6f} TRX")
        print(f"[OK] TRC20 transactions: {len(trc20_txs)}")
        print(f"[OK] TRX transactions: {len(trx_txs)}")
        print(f"[OK] Total transactions: {len(all_txs)}")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        logger.exception("Test failed with exception")
        return False
        
    finally:
        await client.close()


async def main():
    """Главная функция"""
    # Получить адрес из аргументов командной строки
    address = sys.argv[1] if len(sys.argv) > 1 else None
    
    success = await test_trongrid_integration(address)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    asyncio.run(main())
