"""
External API проверки для AML системы
Проверка адресов через внешние API: OpenSanctions, ChainAbuse, Scorechain, De.Fi
"""

import os
import asyncio
import logging
from typing import Dict, Optional, List
from datetime import datetime

try:
    import aiohttp
    AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False
    logging.warning("aiohttp not available, external API checks will be disabled")

logger = logging.getLogger(__name__)


class ExternalAPIChecker:
    """Класс для проверки адресов через внешние API"""
    
    def __init__(self):
        """Инициализация с загрузкой API ключей из .env"""
        # Загрузка dotenv если доступен
        try:
            from dotenv import load_dotenv
            import pathlib
            # Найти .env файл в корне проекта
            env_path = pathlib.Path(__file__).parent.parent / '.env'
            if env_path.exists():
                load_dotenv(env_path)
            else:
                # Попробовать загрузить из текущей директории
                load_dotenv()
        except ImportError:
            # Если dotenv не установлен, читаем .env напрямую
            import pathlib
            env_path = pathlib.Path(__file__).parent.parent / '.env'
            if env_path.exists():
                with open(env_path, 'r', encoding='utf-8') as f:
                    for line in f:
                        line = line.strip()
                        if line and not line.startswith('#') and '=' in line:
                            key, value = line.split('=', 1)
                            key = key.strip()
                            value = value.strip()
                            os.environ[key] = value
        
        self.chainabuse_key = os.getenv('CHAINABUSE_API_KEY')
        self.scorechain_key = os.getenv('SCORECHAIN_API_KEY')
        self.defi_key = os.getenv('DEFI_API_KEY')
        
        # Логирование статуса ключей
        if self.chainabuse_key:
            logger.info(f"ChainAbuse API key loaded: {self.chainabuse_key[:10]}...")
        else:
            logger.warning("CHAINABUSE_API_KEY not found in environment")
        
        if self.scorechain_key:
            logger.info(f"Scorechain API key loaded: {self.scorechain_key[:10]}...")
        else:
            logger.warning("SCORECHAIN_API_KEY not found in environment")
        
        if not AIOHTTP_AVAILABLE:
            logger.warning("aiohttp not available, external API checks disabled")
    
    async def check_opensanctions(self, address: str) -> Dict:
        """
        Проверка адреса через OpenSanctions API
        
        Args:
            address: Адрес для проверки
            
        Returns:
            Результат проверки
        """
        if not AIOHTTP_AVAILABLE:
            return {
                'source': 'OpenSanctions',
                'found': False,
                'error': 'aiohttp not available'
            }
        
        endpoints = [
            "https://api.opensanctions.org/search/default",
            "https://data.opensanctions.org/datasets/latest/default/search",
            "https://api.opensanctions.org/v0/search"
        ]
        
        async with aiohttp.ClientSession() as session:
            for endpoint in endpoints:
                try:
                    async with session.post(
                        endpoint,
                        json={"q": address},
                        headers={"Content-Type": "application/json"},
                        timeout=aiohttp.ClientTimeout(total=5)
                    ) as response:
                        if response.status == 200:
                            data = await response.json()
                            matches = data.get('results', [])
                            return {
                                'source': 'OpenSanctions',
                                'found': len(matches) > 0,
                                'sanctioned': len(matches) > 0,
                                'matches': len(matches),
                                'data': matches
                            }
                        elif response.status == 404:
                            # Попробовать следующий endpoint
                            continue
                        else:
                            error_text = await response.text()
                            logger.warning(f"OpenSanctions {endpoint} returned {response.status}: {error_text[:100]}")
                            continue
                except asyncio.TimeoutError:
                    logger.warning(f"OpenSanctions {endpoint} timeout")
                    continue
                except Exception as e:
                    logger.warning(f"OpenSanctions {endpoint} error: {e}")
                    continue
        
        # Если все endpoints не сработали
        return {
            'source': 'OpenSanctions',
            'found': False,
            'error': 'All endpoints failed or returned 404',
            'sanctioned': False
        }
    
    async def check_chainabuse(self, address: str) -> Dict:
        """
        Проверка адреса через ChainAbuse API
        
        Args:
            address: Адрес для проверки
            
        Returns:
            Результат проверки
        """
        if not AIOHTTP_AVAILABLE:
            return {
                'source': 'ChainAbuse',
                'found': False,
                'error': 'aiohttp not available'
            }
        
        if not self.chainabuse_key:
            return {
                'source': 'ChainAbuse',
                'found': False,
                'error': 'API key not configured'
            }
        
        # Попробовать разные endpoints
        endpoints = [
            {
                'url': f'https://api.chainabuse.com/v0/reports?address={address}',
                'params': None
            },
            {
                'url': 'https://api.chainabuse.com/v1/scams',
                'params': {'address': address, 'limit': 1000}
            }
        ]
        
        headers = {"Authorization": f"Bearer {self.chainabuse_key}"}
        
        async with aiohttp.ClientSession() as session:
            for endpoint_config in endpoints:
                try:
                    url = endpoint_config['url']
                    params = endpoint_config['params']
                    
                    async with session.get(
                        url,
                        params=params,
                        headers=headers,
                        timeout=aiohttp.ClientTimeout(total=5)
                    ) as response:
                        if response.status == 200:
                            data = await response.json()
                            
                            # Обработка разных форматов ответа
                            if isinstance(data, dict):
                                scams = data.get('scams', []) or data.get('reports', []) or []
                            elif isinstance(data, list):
                                scams = data
                            else:
                                scams = []
                            
                            # Проверка, есть ли адрес в результатах
                            found = any(
                                scam.get('address', '').lower() == address.lower() or
                                address.lower() in str(scam).lower()
                                for scam in scams
                            )
                            
                            return {
                                'source': 'ChainAbuse',
                                'found': found,
                                'is_scam': found,
                                'matches': len(scams),
                                'data': scams[:10]  # Первые 10 результатов
                            }
                        elif response.status == 403:
                            error_text = await response.text()
                            logger.warning(f"ChainAbuse {url} returned 403: {error_text[:100]}")
                            # Попробовать следующий endpoint
                            continue
                        elif response.status == 401:
                            return {
                                'source': 'ChainAbuse',
                                'found': False,
                                'error': 'Unauthorized - check API key',
                                'is_scam': False
                            }
                        else:
                            error_text = await response.text()
                            logger.warning(f"ChainAbuse {url} returned {response.status}: {error_text[:100]}")
                            continue
                except asyncio.TimeoutError:
                    logger.warning(f"ChainAbuse {endpoint_config['url']} timeout")
                    continue
                except Exception as e:
                    logger.warning(f"ChainAbuse {endpoint_config['url']} error: {e}")
                    continue
        
        # Если все endpoints не сработали
        return {
            'source': 'ChainAbuse',
            'found': False,
            'error': 'Access forbidden (HTTP 403). API endpoint may require different authentication',
            'is_scam': False
        }
    
    async def check_scorechain(self, address: str) -> Dict:
        """
        Проверка адреса через Scorechain Sanction List Free API
        
        Args:
            address: Адрес для проверки
            
        Returns:
            Результат проверки
        """
        if not AIOHTTP_AVAILABLE:
            return {
                'source': 'Scorechain',
                'found': False,
                'error': 'aiohttp not available'
            }
        
        if not self.scorechain_key:
            return {
                'source': 'Scorechain',
                'found': False,
                'error': 'API key not configured'
            }
        
        # Правильный endpoint для Sanction List Free API
        url = f"https://sanctions.api.scorechain.com/v1/addresses/{address}"
        headers = {"x-api-key": self.scorechain_key}  # Строчными буквами!
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(
                    url,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        is_sanctioned = data.get('isSanctioned', False)
                        
                        return {
                            'source': 'Scorechain',
                            'found': is_sanctioned,
                            'sanctioned': is_sanctioned,
                            'name': data.get('name'),
                            'sanction_date': data.get('prettySanctionDate'),
                            'blockchain': data.get('blockchain'),
                            'data': data
                        }
                    elif response.status == 401:
                        error_text = await response.text()
                        return {
                            'source': 'Scorechain',
                            'found': False,
                            'error': 'Unauthorized - check API key',
                            'sanctioned': False
                        }
                    else:
                        error_text = await response.text()
                        logger.warning(f"Scorechain returned {response.status}: {error_text[:100]}")
                        return {
                            'source': 'Scorechain',
                            'found': False,
                            'error': f'HTTP {response.status}',
                            'sanctioned': False
                        }
            except asyncio.TimeoutError:
                return {
                    'source': 'Scorechain',
                    'found': False,
                    'error': 'Request timeout',
                    'sanctioned': False
                }
            except Exception as e:
                logger.error(f"Scorechain error: {e}")
                return {
                    'source': 'Scorechain',
                    'found': False,
                    'error': str(e),
                    'sanctioned': False
                }
    
    async def check_defi(self, address: str) -> Dict:
        """
        Проверка адреса через De.Fi API
        
        Args:
            address: Адрес для проверки
            
        Returns:
            Результат проверки
        """
        if not AIOHTTP_AVAILABLE:
            return {
                'source': 'De.Fi',
                'found': False,
                'error': 'aiohttp not available'
            }
        
        if not self.defi_key:
            return {
                'source': 'De.Fi',
                'found': False,
                'error': 'API key not configured',
                'is_risk': False
            }
        
        url = f"https://api.defiscan.io/v1/address/risk?address={address}"
        headers = {"Authorization": f"Bearer {self.defi_key}"}
        
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(
                    url,
                    headers=headers,
                    timeout=aiohttp.ClientTimeout(total=5)
                ) as response:
                    if response.status == 200:
                        data = await response.json()
                        return {
                            'source': 'De.Fi',
                            'found': True,
                            'is_risk': data.get('risk_score', 0) > 0,
                            'risk_score': data.get('risk_score', 0),
                            'data': data
                        }
                    elif response.status == 403:
                        return {
                            'source': 'De.Fi',
                            'found': False,
                            'error': 'Access forbidden (HTTP 403)',
                            'is_risk': False
                        }
                    else:
                        error_text = await response.text()
                        return {
                            'source': 'De.Fi',
                            'found': False,
                            'error': f'HTTP {response.status}',
                            'is_risk': False
                        }
            except asyncio.TimeoutError:
                return {
                    'source': 'De.Fi',
                    'found': False,
                    'error': 'Request timeout',
                    'is_risk': False
                }
            except Exception as e:
                logger.error(f"De.Fi error: {e}")
                return {
                    'source': 'De.Fi',
                    'found': False,
                    'error': str(e),
                    'is_risk': False
                }
    
    async def check_all_apis(self, address: str) -> Dict:
        """
        Параллельная проверка адреса через все доступные API
        
        Args:
            address: Адрес для проверки
            
        Returns:
            Результаты всех проверок
        """
        start_time = datetime.now()
        
        # Параллельные проверки
        results = await asyncio.gather(
            self.check_opensanctions(address),
            self.check_chainabuse(address),
            self.check_scorechain(address),
            self.check_defi(address),
            return_exceptions=True
        )
        
        duration = (datetime.now() - start_time).total_seconds() * 1000
        
        # Обработка результатов
        api_results = {}
        
        for result in results:
            if isinstance(result, Exception):
                logger.error(f"API check exception: {result}")
                continue
            
            source = result.get('source', 'Unknown')
            api_results[source.lower()] = result
        
        return {
            'address': address,
            'apis': api_results,
            'duration_ms': duration,
            'timestamp': datetime.now().isoformat()
        }


# Функция для использования в других модулях
async def check_external_apis(address: str) -> Dict:
    """
    Проверка адреса через все внешние API
    
    Args:
        address: Адрес для проверки
        
    Returns:
        Результаты всех проверок
    """
    checker = ExternalAPIChecker()
    return await checker.check_all_apis(address)


# Пример использования
if __name__ == "__main__":
    import asyncio
    
    async def test():
        checker = ExternalAPIChecker()
        address = "TWoRxkZ3JAE3BjxXdcNB9t1f29qwPvbDBT"
        
        print("Testing external APIs...")
        print(f"Address: {address}")
        print()
        
        results = await checker.check_all_apis(address)
        
        print("Results:")
        for api_name, result in results['apis'].items():
            print(f"\n{api_name.upper()}:")
            if result.get('error'):
                print(f"  Error: {result['error']}")
            else:
                print(f"  Found: {result.get('found', False)}")
                if result.get('sanctioned'):
                    print(f"  ⚠️ SANCTIONED!")
                elif result.get('is_scam'):
                    print(f"  ⚠️ SCAM!")
                else:
                    print(f"  ✅ Not sanctioned/safe")
        
        print(f"\nDuration: {results['duration_ms']:.0f} ms")
    
    asyncio.run(test())
