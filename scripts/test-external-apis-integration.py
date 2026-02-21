"""
Тест интеграции внешних API проверок
"""

import asyncio
import sys
import os

# Добавить корневую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Загрузка .env
try:
    from dotenv import load_dotenv
    import pathlib
    # Найти .env файл в корне проекта
    env_path = pathlib.Path(__file__).parent.parent / '.env'
    if env_path.exists():
        load_dotenv(env_path)
        print(f"Loaded .env from: {env_path}")
    else:
        load_dotenv()
        print("Loaded .env from current directory")
except ImportError:
    print("python-dotenv not installed")
except Exception as e:
    print(f"Error loading .env: {e}")

from services.parallel_api_checker import ParallelAPIChecker


async def test_external_apis():
    """Тест проверки внешних API"""
    
    address = "TWoRxkZ3JAE3BjxXdcNB9t1f29qwPvbDBT"
    
    print("=" * 60)
    print("Testing External API Integration")
    print("=" * 60)
    print(f"Address: {address}")
    print()
    
    checker = ParallelAPIChecker(timeout=2)
    
    print("Running parallel API checks...")
    results = await checker.check_all(address)
    
    print("\nResults:")
    print("-" * 60)
    
    for api_name, result in results.items():
        status = result.get('status', 'unknown')
        print(f"\n{api_name.upper()}: {status}")
        
        if status == 'success':
            data = result.get('data', {})
            if data.get('error'):
                print(f"  Error: {data['error']}")
            else:
                print(f"  Found: {data.get('found', False)}")
                if data.get('sanctioned'):
                    print(f"  ⚠️ SANCTIONED!")
                    if data.get('name'):
                        print(f"  Name: {data['name']}")
                elif data.get('is_scam'):
                    print(f"  ⚠️ SCAM!")
                elif data.get('is_risk'):
                    print(f"  WARNING: RISK! Score: {data.get('risk_score', 0)}")
                else:
                    print(f"  OK: Not sanctioned/safe")
        else:
            print(f"  Message: {result.get('message', 'N/A')}")
    
    print("\n" + "=" * 60)
    print("Test complete!")
    print("=" * 60)


if __name__ == "__main__":
    asyncio.run(test_external_apis())
