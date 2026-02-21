"""
Тестовый скрипт для проверки интеграции TronGrid с AML системой

Использование:
    python scripts/test-aml-trongrid-integration.py [address]
"""

import sys
import os
import asyncio
import logging
from datetime import datetime

# Добавить корневую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.aml_trongrid_integration import AMLTronGridIntegration

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


async def test_aml_integration(address: str = None):
    """Тестирование AML интеграции с TronGrid"""
    
    print("=" * 70)
    print("AML TronGrid Integration Test")
    print("=" * 70)
    
    # Тестовый адрес (Binance hot wallet по умолчанию)
    if not address:
        address = "TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r"
    
    print(f"\n[TEST] Analyzing address: {address[:15]}...{address[-10:]}")
    print("-" * 70)
    
    integration = AMLTronGridIntegration()
    
    try:
        start_time = datetime.now()
        
        # Выполнить анализ
        result = await integration.analyze_address_with_history(
            address,
            check_depth=2,
            max_transactions=200
        )
        
        duration = (datetime.now() - start_time).total_seconds() * 1000
        
        # Вывести результаты
        print(f"\n[RESULTS]")
        print(f"  Duration: {duration:.0f} ms")
        print(f"  Address: {result.get('address', 'N/A')}")
        print(f"  Risk Score: {result.get('risk_score', 0)}/100")
        print(f"  Risk Level: {result.get('risk_level', 'UNKNOWN')}")
        print(f"  Transactions analyzed: {result.get('transaction_count', 0)}")
        print(f"  Unique sources: {result.get('unique_sources', 0)}")
        print(f"  High-risk sources: {result.get('high_risk_sources', 0)}")
        
        # Risk factors
        risk_factors = result.get('risk_factors', [])
        if risk_factors:
            print(f"\n[RISK FACTORS]")
            for i, factor in enumerate(risk_factors, 1):
                print(f"  {i}. {factor}")
        
        # Top sources
        source_analysis = result.get('source_analysis', {})
        top_sources = source_analysis.get('top_sources', [])
        if top_sources:
            print(f"\n[TOP FUNDING SOURCES]")
            for i, source in enumerate(top_sources[:5], 1):
                print(f"  {i}. {source['address'][:15]}...{source['address'][-10:]}")
                print(f"     Amount: ${source['total_amount']:,.2f}")
                print(f"     Transactions: {source['tx_count']}")
                print(f"     Tokens: {', '.join(source['tokens'])}")
        
        # AML checks
        aml_checks = result.get('aml_checks', {})
        high_risk = aml_checks.get('high_risk_sources', [])
        if high_risk:
            print(f"\n[⚠️ HIGH-RISK SOURCES DETECTED]")
            for source in high_risk:
                print(f"  • {source['address'][:15]}...{source['address'][-10:]}")
                print(f"    Risk: {source['risk_score']}/100 ({source['risk_level']})")
                print(f"    Flags: {', '.join(source['flags'])}")
                print(f"    Amount: ${source['amount']:,.2f}")
        
        # Итоговый отчет
        print(f"\n" + "=" * 70)
        print("TEST SUMMARY")
        print("=" * 70)
        print(f"[OK] Analysis completed successfully")
        print(f"[OK] Risk Score: {result.get('risk_score', 0)}/100")
        print(f"[OK] Risk Level: {result.get('risk_level', 'UNKNOWN')}")
        print(f"[OK] Analysis time: {duration:.0f} ms")
        print("=" * 70)
        
        return True
        
    except Exception as e:
        print(f"\n[ERROR] Test failed: {e}")
        logger.exception("Test failed with exception")
        return False
        
    finally:
        await integration.close()


async def main():
    """Главная функция"""
    # Получить адрес из аргументов командной строки
    address = sys.argv[1] if len(sys.argv) > 1 else None
    
    success = await test_aml_integration(address)
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    asyncio.run(main())
