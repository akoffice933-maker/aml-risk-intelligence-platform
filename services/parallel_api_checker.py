"""
Параллельный проверщик внешних API
Выполняет проверки через все API одновременно для максимальной скорости
"""

import os
import asyncio
import logging
from typing import Dict, Optional
from datetime import datetime

from services.external_apis import ExternalAPIChecker

logger = logging.getLogger(__name__)


class ParallelAPIChecker:
    """Класс для параллельных проверок через внешние API"""
    
    def __init__(self, timeout: int = 2):
        """
        Инициализация
        
        Args:
            timeout: Таймаут для каждого API в секундах
        """
        self.timeout = timeout
        self.checker = ExternalAPIChecker()
        self._pre_fetched_apis = {}
    
    async def check_all(self, address: str) -> Dict:
        """
        Параллельная проверка адреса через все API
        
        Args:
            address: Адрес для проверки
            
        Returns:
            Результаты всех проверок в формате для использования в системе
        """
        start_time = datetime.now()
        
        # Параллельные проверки с таймаутом
        tasks = {
            'opensanctions': asyncio.create_task(
                asyncio.wait_for(
                    self.checker.check_opensanctions(address),
                    timeout=self.timeout
                )
            ),
            'chainabuse': asyncio.create_task(
                asyncio.wait_for(
                    self.checker.check_chainabuse(address),
                    timeout=self.timeout
                )
            ),
            'scorechain': asyncio.create_task(
                asyncio.wait_for(
                    self.checker.check_scorechain(address),
                    timeout=self.timeout
                )
            ),
            'defi': asyncio.create_task(
                asyncio.wait_for(
                    self.checker.check_defi(address),
                    timeout=self.timeout
                )
            )
        }
        
        results = {}
        
        # Ожидание результатов с обработкой таймаутов
        for api_name, task in tasks.items():
            try:
                result = await task
                results[api_name] = {
                    'status': 'success',
                    'data': result
                }
            except asyncio.TimeoutError:
                results[api_name] = {
                    'status': 'timeout',
                    'message': f'Request timeout after {self.timeout}s'
                }
                logger.warning(f"{api_name} timeout")
            except Exception as e:
                results[api_name] = {
                    'status': 'error',
                    'message': str(e)
                }
                logger.error(f"{api_name} error: {e}")
        
        duration = (datetime.now() - start_time).total_seconds() * 1000
        logger.info(f"Parallel API check completed in {duration:.0f} ms")
        
        # Сохранить результаты для использования в check_wallet_address_in_db
        self._pre_fetched_apis[address] = results
        
        return results
    
    def get_pre_fetched_results(self, address: str) -> Optional[Dict]:
        """
        Получить предварительно загруженные результаты
        
        Args:
            address: Адрес
            
        Returns:
            Результаты или None
        """
        return self._pre_fetched_apis.get(address)
    
    def clear_pre_fetched(self, address: Optional[str] = None):
        """
        Очистить предварительно загруженные результаты
        
        Args:
            address: Адрес для очистки или None для очистки всех
        """
        if address:
            self._pre_fetched_apis.pop(address, None)
        else:
            self._pre_fetched_apis.clear()


# Глобальная переменная для передачи результатов
_pre_fetched_apis = {}


def get_pre_fetched_apis(address: str) -> Optional[Dict]:
    """Получить предварительно загруженные результаты API"""
    return _pre_fetched_apis.get(address)


def set_pre_fetched_apis(address: str, results: Dict):
    """Сохранить предварительно загруженные результаты API"""
    _pre_fetched_apis[address] = results


# Пример использования
if __name__ == "__main__":
    import asyncio
    
    async def test():
        checker = ParallelAPIChecker(timeout=2)
        address = "TWoRxkZ3JAE3BjxXdcNB9t1f29qwPvbDBT"
        
        print("Testing parallel API checks...")
        results = await checker.check_all(address)
        
        print("\nResults:")
        for api_name, result in results.items():
            status = result.get('status', 'unknown')
            print(f"\n{api_name.upper()}: {status}")
            
            if status == 'success':
                data = result.get('data', {})
                if data.get('error'):
                    print(f"  Error: {data['error']}")
                else:
                    print(f"  Found: {data.get('found', False)}")
            else:
                print(f"  Message: {result.get('message', 'N/A')}")
    
    asyncio.run(test())
