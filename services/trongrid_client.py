"""
TronGrid API Client для получения транзакций TRON сети

Этот модуль предоставляет полную интеграцию с TronGrid API для:
- Получения TRC20 транзакций
- Получения TRX транзакций
- Получения контрактных вызовов
- Получения информации о балансе
- Получения истории транзакций с пагинацией
"""

import os
import asyncio
import aiohttp
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
import time

# Попытка загрузить dotenv для .env файла
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv не обязателен

logger = logging.getLogger(__name__)


class TronGridClient:
    """Клиент для работы с TronGrid API"""
    
    def __init__(self, api_key: Optional[str] = None, base_url: str = "https://api.trongrid.io"):
        """
        Инициализация TronGrid клиента
        
        Args:
            api_key: API ключ TronGrid (опционально, но рекомендуется для увеличения лимитов)
            base_url: Базовый URL TronGrid API
        """
        self.api_key = api_key or os.getenv('TRONGRID_API_KEY')
        self.base_url = base_url.rstrip('/')
        self.session: Optional[aiohttp.ClientSession] = None
        
        # Rate limiting
        self.rate_limit_delay = 0.1  # Минимальная задержка между запросами (100ms)
        self.last_request_time = 0
        self.request_count = 0
        self.max_requests_per_second = 5  # Консервативный лимит
        
        # Headers
        self.headers = {
            'Accept': 'application/json',
            'User-Agent': 'AML-Risk-Platform/1.0'
        }
        if self.api_key:
            self.headers['TRON-PRO-API-KEY'] = self.api_key
        
        logger.info(f"TronGrid client initialized (API key: {'set' if self.api_key else 'not set'})")
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """Получить или создать HTTP сессию"""
        if self.session is None or self.session.closed:
            timeout = aiohttp.ClientTimeout(total=30, connect=10)
            self.session = aiohttp.ClientSession(
                headers=self.headers,
                timeout=timeout
            )
        return self.session
    
    async def _rate_limit(self):
        """Применить rate limiting"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.rate_limit_delay:
            await asyncio.sleep(self.rate_limit_delay - time_since_last)
        
        self.last_request_time = time.time()
        self.request_count += 1
    
    async def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """
        Выполнить HTTP запрос к TronGrid API
        
        Args:
            endpoint: API endpoint (например, '/v1/accounts/{address}/transactions/trc20')
            params: Параметры запроса
            
        Returns:
            JSON ответ от API
            
        Raises:
            Exception: При ошибке запроса
        """
        await self._rate_limit()
        
        url = f"{self.base_url}{endpoint}"
        session = await self._get_session()
        
        try:
            async with session.get(url, params=params) as response:
                # Проверка rate limit
                if response.status == 429:
                    retry_after = int(response.headers.get('Retry-After', 5))
                    logger.warning(f"Rate limit hit, waiting {retry_after} seconds")
                    await asyncio.sleep(retry_after)
                    return await self._make_request(endpoint, params)
                
                # Проверка невалидного API ключа (401)
                if response.status == 401:
                    error_text = await response.text()
                    logger.warning(f"TronGrid API key invalid (401): {error_text}. Continuing without API key...")
                    # Удалить API ключ и повторить запрос без него
                    if self.api_key:
                        original_key = self.api_key
                        self.api_key = None
                        # Удалить ключ из headers
                        if 'TRON-PRO-API-KEY' in self.headers:
                            del self.headers['TRON-PRO-API-KEY']
                        # Закрыть текущую сессию и создать новую
                        if self.session and not self.session.closed:
                            await self.session.close()
                        self.session = None
                        # Повторить запрос без ключа
                        return await self._make_request(endpoint, params)
                    else:
                        raise Exception(f"TronGrid API authentication failed: {error_text}")
                
                # Проверка других ошибок
                if response.status != 200:
                    error_text = await response.text()
                    logger.error(f"TronGrid API error {response.status}: {error_text}")
                    raise Exception(f"TronGrid API error {response.status}: {error_text}")
                
                data = await response.json()
                return data
                
        except asyncio.TimeoutError:
            logger.error(f"TronGrid API timeout for {endpoint}")
            raise Exception("TronGrid API request timeout")
        except Exception as e:
            logger.error(f"TronGrid API request failed: {e}")
            raise
    
    async def close(self):
        """Закрыть HTTP сессию"""
        if self.session and not self.session.closed:
            await self.session.close()
            self.session = None
    
    async def get_trc20_transactions(
        self,
        address: str,
        limit: int = 200,
        only_confirmed: bool = True,
        only_to: bool = False,
        only_from: bool = False,
        contract_address: Optional[str] = None,
        min_timestamp: Optional[int] = None,
        max_timestamp: Optional[int] = None
    ) -> List[Dict]:
        """
        Получить TRC20 транзакции для адреса
        
        Args:
            address: TRON адрес
            limit: Максимальное количество транзакций (до 200 за запрос)
            only_confirmed: Только подтвержденные транзакции
            only_to: Только входящие транзакции
            only_from: Только исходящие транзакции
            contract_address: Фильтр по контракту токена (опционально)
            min_timestamp: Минимальный timestamp (миллисекунды)
            max_timestamp: Максимальный timestamp (миллисекунды)
            
        Returns:
            Список транзакций
        """
        endpoint = f"/v1/accounts/{address}/transactions/trc20"
        
        params = {
            'limit': min(limit, 200),  # Максимум 200 за запрос
            'only_confirmed': str(only_confirmed).lower()  # Конвертировать в строку
        }
        
        if only_to:
            params['only_to'] = 'true'
        if only_from:
            params['only_from'] = 'true'
        if contract_address:
            params['contract_address'] = contract_address
        if min_timestamp:
            params['min_timestamp'] = min_timestamp
        if max_timestamp:
            params['max_timestamp'] = max_timestamp
        
        try:
            all_transactions = []
            fingerprint = None
            max_pages = (limit + 199) // 200  # Количество страниц
            
            for page in range(max_pages):
                if fingerprint:
                    params['fingerprint'] = fingerprint
                
                response = await self._make_request(endpoint, params)
                
                transactions = response.get('data', [])
                if not transactions:
                    break
                
                # Парсинг транзакций
                parsed_txs = self._parse_trc20_transactions(transactions, address)
                all_transactions.extend(parsed_txs)
                
                # Проверка на следующую страницу
                meta = response.get('meta', {})
                fingerprint = meta.get('fingerprint')
                
                if not fingerprint or len(all_transactions) >= limit:
                    break
                
                # Небольшая задержка между страницами
                await asyncio.sleep(0.2)
            
            logger.info(f"Retrieved {len(all_transactions)} TRC20 transactions for {address[:10]}...")
            return all_transactions[:limit]
            
        except Exception as e:
            logger.error(f"Failed to get TRC20 transactions: {e}")
            return []
    
    def _parse_trc20_transactions(self, transactions: List[Dict], address: str) -> List[Dict]:
        """Парсинг TRC20 транзакций в унифицированный формат"""
        parsed = []
        
        for tx in transactions:
            try:
                # Определить направление
                from_addr = tx.get('from', '')
                to_addr = tx.get('to', '')
                
                if from_addr.lower() == address.lower():
                    direction = 'outgoing'
                    counterparty = to_addr
                else:
                    direction = 'incoming'
                    counterparty = from_addr
                
                # Получить информацию о токене
                token_info = tx.get('token_info', {})
                token_symbol = token_info.get('symbol', 'USDT')
                token_decimals = token_info.get('decimals', 6)
                
                # Конвертировать amount
                value = int(tx.get('value', 0))
                amount = value / (10 ** token_decimals)
                
                parsed_tx = {
                    'tx_id': tx.get('transaction_id'),
                    'from': from_addr,
                    'to': to_addr,
                    'amount': amount,
                    'token': token_symbol,
                    'token_address': token_info.get('address', ''),
                    'decimals': token_decimals,
                    'timestamp': tx.get('block_timestamp', 0),
                    'block_number': tx.get('block_number', 0),
                    'type': 'TRC20',
                    'direction': direction,
                    'counterparty': counterparty,
                    'confirmed': tx.get('confirmed', True)
                }
                
                parsed.append(parsed_tx)
                
            except Exception as e:
                logger.warning(f"Failed to parse TRC20 transaction: {e}")
                continue
        
        return parsed
    
    async def get_trx_transactions(
        self,
        address: str,
        limit: int = 200,
        only_confirmed: bool = True,
        only_to: bool = False,
        only_from: bool = False
    ) -> List[Dict]:
        """
        Получить TRX транзакции для адреса
        
        Args:
            address: TRON адрес
            limit: Максимальное количество транзакций
            only_confirmed: Только подтвержденные транзакции
            only_to: Только входящие транзакции
            only_from: Только исходящие транзакции
            
        Returns:
            Список транзакций
        """
        endpoint = f"/v1/accounts/{address}/transactions"
        
        params = {
            'limit': min(limit, 200),
            'only_confirmed': str(only_confirmed).lower()  # Конвертировать в строку
        }
        
        if only_to:
            params['only_to'] = 'true'
        if only_from:
            params['only_from'] = 'true'
        
        try:
            response = await self._make_request(endpoint, params)
            transactions = response.get('data', [])
            
            parsed_txs = self._parse_trx_transactions(transactions, address)
            logger.info(f"Retrieved {len(parsed_txs)} TRX transactions for {address[:10]}...")
            return parsed_txs[:limit]
            
        except Exception as e:
            logger.error(f"Failed to get TRX transactions: {e}")
            return []
    
    def _parse_trx_transactions(self, transactions: List[Dict], address: str) -> List[Dict]:
        """Парсинг TRX транзакций в унифицированный формат"""
        parsed = []
        
        for tx in transactions:
            try:
                # TRX транзакции имеют другую структуру
                raw_data = tx.get('raw_data', {})
                contracts = raw_data.get('contract', [])
                
                for contract in contracts:
                    contract_type = contract.get('type', '')
                    parameter = contract.get('parameter', {}).get('value', {})
                    
                    if contract_type == 'TransferContract':
                        from_addr = parameter.get('owner_address', '')
                        to_addr = parameter.get('to_address', '')
                        amount = parameter.get('amount', 0) / 1_000_000  # TRX в sun
                        
                        # Определить направление
                        if from_addr.lower() == address.lower():
                            direction = 'outgoing'
                            counterparty = to_addr
                        else:
                            direction = 'incoming'
                            counterparty = from_addr
                        
                        parsed_tx = {
                            'tx_id': tx.get('txID'),
                            'from': from_addr,
                            'to': to_addr,
                            'amount': amount,
                            'token': 'TRX',
                            'timestamp': raw_data.get('timestamp', 0),
                            'block_number': tx.get('blockNumber', 0),
                            'type': 'TRX',
                            'direction': direction,
                            'counterparty': counterparty,
                            'confirmed': True
                        }
                        
                        parsed.append(parsed_tx)
                        
            except Exception as e:
                logger.warning(f"Failed to parse TRX transaction: {e}")
                continue
        
        return parsed
    
    async def get_account_balance(self, address: str) -> Dict:
        """
        Получить баланс аккаунта (TRX и TRC20 токены)
        
        Args:
            address: TRON адрес
            
        Returns:
            Словарь с балансами
        """
        endpoint = f"/v1/accounts/{address}"
        
        try:
            response = await self._make_request(endpoint)
            account_data = response.get('data', [{}])[0] if response.get('data') else {}
            
            balance = {
                'address': address,
                'trx_balance': account_data.get('balance', 0) / 1_000_000,  # TRX в sun
                'trc20_tokens': []
            }
            
            # TRC20 токены
            trc20_tokens = account_data.get('trc20', [])
            for token in trc20_tokens:
                token_balance = {
                    'contract_address': token.get('contract_address', ''),
                    'balance': int(token.get('balance', 0)),
                    'decimals': token.get('decimals', 6),
                    'symbol': token.get('symbol', 'UNKNOWN')
                }
                # Конвертировать в читаемый формат
                token_balance['formatted_balance'] = token_balance['balance'] / (10 ** token_balance['decimals'])
                balance['trc20_tokens'].append(token_balance)
            
            logger.info(f"Retrieved balance for {address[:10]}...: {balance['trx_balance']} TRX")
            return balance
            
        except Exception as e:
            logger.error(f"Failed to get account balance: {e}")
            return {
                'address': address,
                'trx_balance': 0,
                'trc20_tokens': []
            }
    
    async def get_complete_transaction_history(
        self,
        address: str,
        limit: int = 1000,
        include_trx: bool = True,
        include_trc20: bool = True
    ) -> List[Dict]:
        """
        Получить полную историю транзакций (TRX + TRC20)
        
        Args:
            address: TRON адрес
            limit: Максимальное количество транзакций
            include_trx: Включить TRX транзакции
            include_trc20: Включить TRC20 транзакции
            
        Returns:
            Объединенный список транзакций, отсортированный по времени
        """
        all_transactions = []
        
        # Параллельно получаем TRC20 и TRX транзакции
        tasks = []
        
        if include_trc20:
            tasks.append(self.get_trc20_transactions(address, limit=limit))
        
        if include_trx:
            tasks.append(self.get_trx_transactions(address, limit=limit))
        
        if tasks:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for result in results:
                if isinstance(result, Exception):
                    logger.error(f"Error getting transactions: {result}")
                elif isinstance(result, list):
                    all_transactions.extend(result)
        
        # Сортировать по timestamp (новые первыми)
        all_transactions.sort(key=lambda x: x.get('timestamp', 0), reverse=True)
        
        logger.info(f"Total transactions retrieved: {len(all_transactions)}")
        return all_transactions[:limit]
    
    async def get_transaction_by_id(self, tx_id: str) -> Optional[Dict]:
        """
        Получить транзакцию по ID
        
        Args:
            tx_id: ID транзакции
            
        Returns:
            Данные транзакции или None
        """
        endpoint = f"/v1/transactions/{tx_id}"
        
        try:
            response = await self._make_request(endpoint)
            transaction = response.get('data', [])
            
            if transaction:
                return transaction[0]
            return None
            
        except Exception as e:
            logger.error(f"Failed to get transaction {tx_id}: {e}")
            return None
    
    async def __aenter__(self):
        """Async context manager entry"""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        await self.close()


# Утилиты для работы с TronGrid
def normalize_tron_address(address: str) -> Optional[str]:
    """
    Нормализовать и валидировать TRON адрес
    
    Args:
        address: TRON адрес (может быть в разных форматах)
        
    Returns:
        Нормализованный адрес или None если невалидный
    """
    if not address:
        return None
    
    address = address.strip()
    
    # Базовая валидация длины
    if len(address) < 34 or len(address) > 34:
        return None
    
    # TRON адреса начинаются с 'T' и имеют 34 символа (base58)
    if not address.startswith('T'):
        return None
    
    # Проверка на допустимые символы base58 (без 0, O, I, l)
    # Base58 алфавит: 123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz
    invalid_chars = {'0', 'O', 'I', 'l'}
    if any(char in invalid_chars for char in address):
        return None
    
    # Дополнительная проверка: только base58 символы
    base58_chars = set('123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz')
    if not all(char in base58_chars for char in address):
        return None
    
    # Попытка конвертации из hex (0x...) - не поддерживается для TRON
    if address.startswith('0x'):
        # TRON адреса не используют hex формат
        return None
    
    return address


def validate_tron_address(address: str) -> bool:
    """
    Валидация TRON адреса (расширенная проверка)
    
    Args:
        address: TRON адрес для валидации
        
    Returns:
        True если адрес валиден, False иначе
    """
    normalized = normalize_tron_address(address)
    return normalized is not None


def format_tron_amount(amount: float, decimals: int = 6) -> str:
    """
    Форматировать сумму TRON транзакции
    
    Args:
        amount: Сумма
        decimals: Количество знаков после запятой
        
    Returns:
        Отформатированная строка
    """
    return f"{amount:,.{decimals}f}"


# Пример использования
async def example_usage():
    """Пример использования TronGrid клиента"""
    
    # Инициализация клиента
    client = TronGridClient(api_key=os.getenv('TRONGRID_API_KEY'))
    
    try:
        # Тестовый адрес (Binance hot wallet)
        test_address = "TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r"
        
        print(f"🔍 Получение транзакций для {test_address}...")
        
        # 1. Получить TRC20 транзакции
        trc20_txs = await client.get_trc20_transactions(test_address, limit=50)
        print(f"✅ Получено {len(trc20_txs)} TRC20 транзакций")
        
        # 2. Получить баланс
        balance = await client.get_account_balance(test_address)
        print(f"✅ Баланс: {balance['trx_balance']} TRX")
        print(f"✅ TRC20 токенов: {len(balance['trc20_tokens'])}")
        
        # 3. Полная история
        all_txs = await client.get_complete_transaction_history(test_address, limit=100)
        print(f"✅ Всего транзакций: {len(all_txs)}")
        
        # Показать последние 5 транзакций
        print("\n📋 Последние 5 транзакций:")
        for tx in all_txs[:5]:
            print(f"  • {tx['type']} {tx['direction']}: {tx['amount']} {tx['token']}")
        
    finally:
        await client.close()


if __name__ == "__main__":
    # Запуск примера
    import sys
    logging.basicConfig(level=logging.INFO)
    asyncio.run(example_usage())
