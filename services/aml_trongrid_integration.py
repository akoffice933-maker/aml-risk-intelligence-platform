"""
Интеграция TronGrid API с AML системой проверки

Этот модуль интегрирует получение транзакций через TronGrid API
с существующей AML системой для:
- Анализа истории транзакций
- Проверки источников средств
- Обнаружения подозрительных паттернов
- Сохранения данных в БД для дальнейшего анализа
"""

import os
import sys
import asyncio
import logging
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
from collections import defaultdict

# Попытка загрузить dotenv
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Попытка импортировать psycopg2
try:
    import psycopg2
    from psycopg2.extras import execute_values
    PSYCOPG2_AVAILABLE = True
except ImportError:
    PSYCOPG2_AVAILABLE = False
    logger.warning("psycopg2 not available, database operations will be disabled")

# Попытка импортировать networkx для графового анализа
try:
    import networkx as nx
    NETWORKX_AVAILABLE = True
except ImportError:
    NETWORKX_AVAILABLE = False
    logger.warning("networkx not available, graph analysis will be disabled")

# Попытка импортировать reportlab для PDF отчетов (опционально)
try:
    import reportlab
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False
    # Не логируем как warning, так как это опциональная зависимость

# Добавить корневую директорию в путь для импорта
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.trongrid_client import TronGridClient, normalize_tron_address


class AMLTronGridIntegration:
    """Интеграция TronGrid API с AML системой"""
    
    def __init__(self, db_config: Optional[Dict] = None, trongrid_api_key: Optional[str] = None):
        """
        Инициализация интеграции
        
        Args:
            db_config: Конфигурация PostgreSQL БД
            trongrid_api_key: API ключ TronGrid (опционально)
        """
        # Конфигурация БД
        if db_config:
            self.db_config = db_config.copy()
        else:
            # Загрузка из переменных окружения
            self.db_config = {
                'host': os.getenv('DB_HOST', 'localhost'),
                'port': int(os.getenv('POSTGRES_PORT', 5432)),
                'database': os.getenv('DB_NAME', 'aml_platform_prod'),
                'user': os.getenv('DB_USER', 'aml_admin'),
                'password': os.getenv('DB_PASSWORD', '')
            }
        
        # ВАЖНО: Устанавливаем кодировку UTF-8 для предотвращения UnicodeDecodeError
        self.db_config['client_encoding'] = 'UTF8'
        
        # TronGrid клиент
        self.trongrid_client = TronGridClient(api_key=trongrid_api_key)
        
        logger.info("AML TronGrid integration initialized")
    
    async def analyze_address_with_history(
        self,
        address: str,
        check_depth: int = 2,
        max_transactions: int = 500
    ) -> Dict:
        """
        Полный анализ адреса с использованием истории транзакций
        
        Args:
            address: TRON адрес для анализа
            check_depth: Глубина проверки источников (1-3)
            max_transactions: Максимальное количество транзакций для анализа
            
        Returns:
            Результаты анализа с risk scoring
        """
        normalized = normalize_tron_address(address)
        if not normalized:
            return {
                'error': 'Invalid TRON address format',
                'address': address
            }
        
        logger.info(f"Starting AML analysis with TronGrid for {normalized[:15]}...")
        start_time = datetime.now()
        
        try:
            # 1. Получить историю транзакций
            transactions = await self.trongrid_client.get_complete_transaction_history(
                normalized,
                limit=max_transactions,
                include_trx=True,
                include_trc20=True
            )
            
            if not transactions:
                logger.warning(f"No transactions found for {normalized[:15]}...")
                return {
                    'address': normalized,
                    'risk_score': 10,
                    'risk_level': 'VERY_LOW',
                    'transaction_count': 0,
                    'analysis': 'No transaction history found',
                    'sources': []
                }
            
            # 2. Анализ источников средств
            source_analysis = await self._analyze_funding_sources(
                normalized,
                transactions,
                check_depth
            )
            
            # 3. Проверка источников через AML систему
            aml_checks = await self._check_sources_with_aml(
                source_analysis['unique_sources'],
                transactions
            )
            
            # 4. Расчет risk score на основе истории
            risk_score, risk_factors = self._calculate_risk_from_history(
                transactions,
                source_analysis,
                aml_checks
            )
            
            # 5. Сохранение данных в БД
            await self._save_analysis_to_db(
                normalized,
                transactions,
                source_analysis,
                aml_checks,
                risk_score
            )
            
            analysis_time = (datetime.now() - start_time).total_seconds() * 1000
            
            return {
                'address': normalized,
                'risk_score': risk_score,
                'risk_level': self._get_risk_level(risk_score),
                'transaction_count': len(transactions),
                'unique_sources': len(source_analysis['unique_sources']),
                'high_risk_sources': len(aml_checks.get('high_risk_sources', [])),
                'source_analysis': source_analysis,
                'aml_checks': aml_checks,
                'risk_factors': risk_factors,
                'analysis_time_ms': analysis_time,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"AML analysis failed: {e}", exc_info=True)
            return {
                'address': normalized,
                'error': str(e),
                'risk_score': 50,  # Средний риск при ошибке
                'risk_level': 'MEDIUM'
            }
    
    async def _analyze_funding_sources(
        self,
        address: str,
        transactions: List[Dict],
        depth: int = 2
    ) -> Dict:
        """Анализ источников средств"""
        
        # Группировка входящих транзакций по источникам
        sources = defaultdict(lambda: {
            'total_amount': 0,
            'tx_count': 0,
            'tokens': set(),
            'first_seen': None,
            'last_seen': None,
            'tx_ids': []
        })
        
        for tx in transactions:
            if tx.get('direction') == 'incoming':
                source = tx.get('from', 'UNKNOWN')
                amount = tx.get('amount', 0)
                token = tx.get('token', 'UNKNOWN')
                timestamp = tx.get('timestamp', 0)
                
                sources[source]['total_amount'] += amount
                sources[source]['tx_count'] += 1
                sources[source]['tokens'].add(token)
                sources[source]['tx_ids'].append(tx.get('tx_id'))
                
                if not sources[source]['first_seen'] or timestamp < sources[source]['first_seen']:
                    sources[source]['first_seen'] = timestamp
                if not sources[source]['last_seen'] or timestamp > sources[source]['last_seen']:
                    sources[source]['last_seen'] = timestamp
        
        # Сортировка по объему
        sorted_sources = sorted(
            sources.items(),
            key=lambda x: x[1]['total_amount'],
            reverse=True
        )
        
        return {
            'unique_sources': list(sources.keys()),
            'total_sources': len(sources),
            'top_sources': [
                {
                    'address': addr,
                    'total_amount': data['total_amount'],
                    'tx_count': data['tx_count'],
                    'tokens': list(data['tokens']),
                    'first_seen': data['first_seen'],
                    'last_seen': data['last_seen']
                }
                for addr, data in sorted_sources[:20]  # Топ 20 источников
            ],
            'total_incoming': sum(data['total_amount'] for data in sources.values())
        }
    
    async def _check_sources_with_aml(
        self,
        source_addresses: List[str],
        transactions: List[Dict]
    ) -> Dict:
        """Проверка источников через AML систему"""
        
        high_risk_sources = []
        medium_risk_sources = []
        checked_sources = {}
        
        # Проверка каждого источника через БД
        if not PSYCOPG2_AVAILABLE:
            logger.warning("psycopg2 not available, skipping database checks")
            return {
                'checked_sources': {},
                'high_risk_sources': [],
                'medium_risk_sources': [],
                'total_checked': 0
            }
        
        conn = None
        try:
            # Пробуем подключиться к БД с обработкой ошибок кодировки
            # Если подключение не удается из-за кодировки, пропускаем сохранение в БД
            import os
            
            # Получаем параметры подключения
            host = str(self.db_config.get('host', 'localhost'))
            port = int(self.db_config.get('port', 5432))
            database = str(self.db_config.get('database', 'aml_platform_prod'))
            user = str(self.db_config.get('user', 'aml_admin'))
            password = str(self.db_config.get('password', ''))
            
            # Устанавливаем кодировку через переменные окружения
            old_encoding = os.environ.get('PGCLIENTENCODING')
            os.environ['PGCLIENTENCODING'] = 'UTF8'
            
            try:
                # Пробуем подключиться с параметрами
                # Если пароль содержит не-UTF8 символы, psycopg2 может выдать ошибку
                # В этом случае пропускаем сохранение в БД
                try:
                    conn = psycopg2.connect(
                        host=host,
                        port=port,
                        database=database,
                        user=user,
                        password=password,
                        connect_timeout=5
                    )
                except UnicodeDecodeError as e:
                    logger.warning(f"Cannot connect to database due to encoding issue in password: {e}")
                    # Пропускаем сохранение в БД, но продолжаем работу
                    return {
                        'checked_sources': {},
                        'high_risk_sources': [],
                        'medium_risk_sources': [],
                        'total_checked': 0
                    }
                
                # Устанавливаем кодировку для текущего соединения
                with conn.cursor() as cur:
                    cur.execute("SET client_encoding TO 'UTF8'")
                    for source_addr in source_addresses[:50]:  # Ограничим 50 источниками
                        # Проверка blacklist
                        cur.execute("""
                            SELECT address, source, reason, severity
                            FROM aml.blacklist
                            WHERE address = %s AND is_active = TRUE
                            LIMIT 1
                        """, (source_addr,))
                        blacklist_result = cur.fetchone()
                        
                        # Проверка darknet
                        cur.execute("""
                            SELECT address, category, risk_score, risk_level
                            FROM aml.darknet_addresses
                            WHERE address = %s AND is_active = TRUE
                            LIMIT 1
                        """, (source_addr,))
                        darknet_result = cur.fetchone()
                        
                        # Определение риска
                        risk_score = 0
                        risk_level = 'LOW'
                        flags = []
                        
                        if blacklist_result:
                            risk_score = 100
                            risk_level = 'CRITICAL'
                            flags.append(f"BLACKLIST: {blacklist_result[1]}")
                        
                        if darknet_result:
                            risk_score = max(risk_score, darknet_result[2] or 80)
                            risk_level = 'HIGH' if risk_score < 100 else 'CRITICAL'
                            flags.append(f"DARKNET: {darknet_result[1]}")
                        
                        # Найти транзакции от этого источника
                        source_txs = [
                            tx for tx in transactions
                            if tx.get('from') == source_addr
                        ]
                        total_from_source = sum(tx.get('amount', 0) for tx in source_txs)
                        
                        checked_sources[source_addr] = {
                            'risk_score': risk_score,
                            'risk_level': risk_level,
                            'flags': flags,
                            'transaction_count': len(source_txs),
                            'total_amount': total_from_source,
                            'blacklist_match': blacklist_result is not None,
                            'darknet_match': darknet_result is not None
                        }
                        
                        if risk_score >= 70:
                            high_risk_sources.append({
                                'address': source_addr,
                                'risk_score': risk_score,
                                'risk_level': risk_level,
                                'flags': flags,
                                'amount': total_from_source
                            })
                        elif risk_score >= 40:
                            medium_risk_sources.append({
                                'address': source_addr,
                                'risk_score': risk_score,
                                'risk_level': risk_level,
                                'flags': flags,
                                'amount': total_from_source
                            })
            finally:
                # Восстанавливаем старую кодировку
                if old_encoding:
                    os.environ['PGCLIENTENCODING'] = old_encoding
                elif 'PGCLIENTENCODING' in os.environ:
                    del os.environ['PGCLIENTENCODING']
        
        except Exception as e:
            logger.error(f"AML source check failed: {e}", exc_info=True)
        finally:
            if conn:
                conn.close()
        
        return {
            'checked_sources': checked_sources,
            'high_risk_sources': high_risk_sources,
            'medium_risk_sources': medium_risk_sources,
            'total_checked': len(checked_sources)
        }
    
    def _calculate_risk_from_history(
        self,
        transactions: List[Dict],
        source_analysis: Dict,
        aml_checks: Dict
    ) -> Tuple[int, List[str]]:
        """Расчет risk score на основе истории транзакций"""
        
        risk_score = 10  # Базовый риск
        risk_factors = []
        
        # 1. Высокорисковые источники
        high_risk_count = len(aml_checks.get('high_risk_sources', []))
        if high_risk_count > 0:
            risk_score += min(50, high_risk_count * 15)
            risk_factors.append(f"{high_risk_count} high-risk funding sources detected")
        
        # 2. Среднерисковые источники
        medium_risk_count = len(aml_checks.get('medium_risk_sources', []))
        if medium_risk_count > 0:
            risk_score += min(30, medium_risk_count * 5)
            risk_factors.append(f"{medium_risk_count} medium-risk sources detected")
        
        # 3. Количество уникальных источников (слишком много = подозрительно)
        unique_sources = source_analysis.get('total_sources', 0)
        if unique_sources > 100:
            risk_score += 20
            risk_factors.append(f"Excessive unique sources: {unique_sources}")
        elif unique_sources > 50:
            risk_score += 10
            risk_factors.append(f"High number of sources: {unique_sources}")
        
        # 4. Анализ паттернов транзакций
        incoming_txs = [tx for tx in transactions if tx.get('direction') == 'incoming']
        outgoing_txs = [tx for tx in transactions if tx.get('direction') == 'outgoing']
        
        # Высокая скорость входящих транзакций
        if len(incoming_txs) > 200:
            risk_score += 15
            risk_factors.append(f"High incoming transaction count: {len(incoming_txs)}")
        
        # Несоответствие входящих/исходящих
        if len(incoming_txs) > len(outgoing_txs) * 5:
            risk_score += 20
            risk_factors.append("Significant imbalance: many incoming, few outgoing")
        
        # 5. Округленные суммы (возможный структурированный перевод)
        round_amounts = sum(
            1 for tx in incoming_txs
            if tx.get('amount', 0) > 0 and (tx['amount'] % 1000 == 0 or tx['amount'] % 100 == 0)
        )
        if round_amounts > len(incoming_txs) * 0.3:
            risk_score += 15
            risk_factors.append(f"High percentage of round amounts: {round_amounts}/{len(incoming_txs)}")
        
        # 6. Микроплатежи (smurfing)
        micro_payments = sum(
            1 for tx in incoming_txs
            if 0 < tx.get('amount', 0) < 100
        )
        if micro_payments > 50:
            risk_score += 25
            risk_factors.append(f"Smurfing pattern: {micro_payments} micro-payments detected")
        
        # Ограничить максимальный риск
        risk_score = min(100, risk_score)
        
        if not risk_factors:
            risk_factors.append("No significant risk factors detected")
        
        return risk_score, risk_factors
    
    def _get_risk_level(self, risk_score: int) -> str:
        """Определить уровень риска"""
        if risk_score >= 80:
            return 'CRITICAL'
        elif risk_score >= 60:
            return 'HIGH'
        elif risk_score >= 40:
            return 'MEDIUM'
        elif risk_score >= 20:
            return 'LOW'
        else:
            return 'VERY_LOW'
    
    async def _save_analysis_to_db(
        self,
        address: str,
        transactions: List[Dict],
        source_analysis: Dict,
        aml_checks: Dict,
        risk_score: int
    ):
        """Сохранение результатов анализа в БД"""
        
        if not PSYCOPG2_AVAILABLE:
            logger.warning("psycopg2 not available, skipping database save")
            return
        
        conn = None
        try:
            # Пробуем подключиться к БД с обработкой ошибок кодировки
            # Если подключение не удается из-за кодировки, пропускаем сохранение в БД
            import os
            
            # Получаем параметры подключения
            host = str(self.db_config.get('host', 'localhost'))
            port = int(self.db_config.get('port', 5432))
            database = str(self.db_config.get('database', 'aml_platform_prod'))
            user = str(self.db_config.get('user', 'aml_admin'))
            password = str(self.db_config.get('password', ''))
            
            # Устанавливаем кодировку через переменные окружения
            old_encoding = os.environ.get('PGCLIENTENCODING')
            os.environ['PGCLIENTENCODING'] = 'UTF8'
            
            try:
                # Пробуем подключиться с параметрами
                # Если пароль содержит не-UTF8 символы, psycopg2 может выдать ошибку
                # В этом случае пропускаем сохранение в БД
                try:
                    conn = psycopg2.connect(
                        host=host,
                        port=port,
                        database=database,
                        user=user,
                        password=password,
                        connect_timeout=5
                    )
                except UnicodeDecodeError as e:
                    logger.warning(f"Cannot connect to database due to encoding issue in password: {e}")
                    # Пропускаем сохранение в БД, но продолжаем работу
                    return
                
                # Устанавливаем кодировку для текущего соединения
                with conn.cursor() as cur:
                    cur.execute("SET client_encoding TO 'UTF8'")
                    # Обновить или создать запись в aml.wallets
                    cur.execute("""
                        INSERT INTO aml.wallets (
                            address, first_seen_at, last_seen_at,
                            total_transactions, total_volume, risk_score
                        )
                        VALUES (%s, NOW(), NOW(), %s, %s, %s)
                        ON CONFLICT (address) DO UPDATE SET
                            last_seen_at = NOW(),
                            total_transactions = EXCLUDED.total_transactions,
                            total_volume = EXCLUDED.total_volume,
                            risk_score = EXCLUDED.risk_score
                    """, (
                        address,
                        len(transactions),
                        source_analysis.get('total_incoming', 0),
                        risk_score
                    ))
                    
                    # Сохранить транзакции в aml.transaction_log
                    if transactions:
                        tx_data = [
                            (
                                tx.get('tx_id', f"{address}_{i}"),
                                tx.get('from'),
                                tx.get('to'),
                                tx.get('amount', 0),
                                tx.get('token', 'USDT'),
                                'TRC-20',
                                datetime.fromtimestamp(tx.get('timestamp', 0) / 1000) if tx.get('timestamp') else datetime.now()
                            )
                            for i, tx in enumerate(transactions[:1000])  # Ограничим 1000 транзакциями
                        ]
                        
                        # Фильтруем только новые транзакции (избегаем дубликатов)
                        # Проверяем существующие transaction_id
                        cur.execute("""
                            SELECT transaction_id 
                            FROM aml.transaction_log 
                            WHERE transaction_id = ANY(%s)
                        """, ([tx[0] for tx in tx_data],))
                        existing_ids = {row[0] for row in cur.fetchall()}
                        
                        # Фильтруем только новые транзакции
                        new_tx_data = [tx for tx in tx_data if tx[0] not in existing_ids]
                        
                        if new_tx_data:
                            execute_values(
                                cur,
                                """
                                INSERT INTO aml.transaction_log (
                                    transaction_id, from_address, to_address,
                                    amount, currency, blockchain_network,
                                    transaction_timestamp
                                )
                                VALUES %s
                                """,
                                new_tx_data
                            )
                
                    conn.commit()
                    logger.info(f"Saved analysis for {address[:15]}... to database")
            finally:
                # Восстанавливаем старую кодировку
                if old_encoding:
                    os.environ['PGCLIENTENCODING'] = old_encoding
                elif 'PGCLIENTENCODING' in os.environ:
                    del os.environ['PGCLIENTENCODING']
        
        except Exception as e:
            logger.error(f"Failed to save analysis to DB: {e}", exc_info=True)
            if conn:
                conn.rollback()
        finally:
            if conn:
                conn.close()
    
    async def close(self):
        """Закрыть соединения"""
        await self.trongrid_client.close()


# Пример использования
async def example_usage():
    """Пример использования интеграции"""
    
    integration = AMLTronGridIntegration()
    
    try:
        # Анализ адреса
        result = await integration.analyze_address_with_history(
            "TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r",
            check_depth=2,
            max_transactions=500
        )
        
        print(f"Address: {result['address']}")
        print(f"Risk Score: {result['risk_score']}/100")
        print(f"Risk Level: {result['risk_level']}")
        print(f"Transactions: {result['transaction_count']}")
        print(f"High-risk sources: {result['high_risk_sources']}")
        print(f"Risk factors: {result['risk_factors']}")
        
    finally:
        await integration.close()


if __name__ == "__main__":
    import sys
    logging.basicConfig(level=logging.INFO)
    
    if len(sys.argv) > 1:
        address = sys.argv[1]
        asyncio.run(AMLTronGridIntegration().analyze_address_with_history(address))
    else:
        asyncio.run(example_usage())
