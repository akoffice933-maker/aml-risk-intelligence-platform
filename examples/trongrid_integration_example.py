"""
Пример интеграции TronGrid API с AML системой проверки

Этот пример показывает, как использовать TronGrid API для получения
истории транзакций и интеграции с системой AML проверки.
"""

import os
import sys
import asyncio
import logging
from datetime import datetime, timedelta
from collections import defaultdict

# Добавить корневую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.trongrid_client import TronGridClient, normalize_tron_address

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def analyze_address_transactions(address: str):
    """
    Полный анализ транзакций адреса с использованием TronGrid API
    
    Args:
        address: TRON адрес для анализа
    """
    # Нормализация адреса
    normalized = normalize_tron_address(address)
    if not normalized:
        print(f"[ERROR] Invalid TRON address: {address}")
        return None
    
    print(f"\n{'='*60}")
    print(f"Transaction Analysis for {normalized[:15]}...{normalized[-10:]}")
    print(f"{'='*60}\n")
    
    # Инициализация клиента
    client = TronGridClient(api_key=os.getenv('TRONGRID_API_KEY'))
    
    try:
        # 1. Получить баланс
        print("[1/5] Getting account balance...")
        balance = await client.get_account_balance(normalized)
        print(f"  ✓ TRX Balance: {balance['trx_balance']:,.6f} TRX")
        print(f"  ✓ TRC20 Tokens: {len(balance['trc20_tokens'])}")
        
        # 2. Получить полную историю транзакций
        print("\n[2/5] Getting transaction history...")
        all_transactions = await client.get_complete_transaction_history(
            normalized,
            limit=500,
            include_trx=True,
            include_trc20=True
        )
        print(f"  ✓ Total transactions: {len(all_transactions)}")
        
        if not all_transactions:
            print("  ⚠ No transactions found")
            return None
        
        # 3. Анализ транзакций
        print("\n[3/5] Analyzing transactions...")
        
        # Статистика по типам
        tx_types = defaultdict(int)
        for tx in all_transactions:
            tx_types[tx.get('type', 'UNKNOWN')] += 1
        
        print("  Transaction types:")
        for tx_type, count in sorted(tx_types.items(), key=lambda x: x[1], reverse=True):
            print(f"    • {tx_type}: {count}")
        
        # Статистика по направлениям
        incoming = [tx for tx in all_transactions if tx.get('direction') == 'incoming']
        outgoing = [tx for tx in all_transactions if tx.get('direction') == 'outgoing']
        
        print(f"\n  Directions:")
        print(f"    • Incoming: {len(incoming)}")
        print(f"    • Outgoing: {len(outgoing)}")
        
        # 4. Анализ объемов
        print("\n[4/5] Analyzing volumes...")
        
        # Группировка по токенам
        token_volumes = defaultdict(lambda: {'incoming': 0, 'outgoing': 0, 'count': 0})
        
        for tx in all_transactions:
            token = tx.get('token', 'UNKNOWN')
            amount = tx.get('amount', 0)
            direction = tx.get('direction', 'unknown')
            
            token_volumes[token]['count'] += 1
            if direction == 'incoming':
                token_volumes[token]['incoming'] += amount
            elif direction == 'outgoing':
                token_volumes[token]['outgoing'] += amount
        
        print("  Token volumes:")
        for token, volumes in sorted(token_volumes.items(), 
                                   key=lambda x: x[1]['incoming'] + x[1]['outgoing'], 
                                   reverse=True):
            net = volumes['incoming'] - volumes['outgoing']
            print(f"    • {token}:")
            print(f"      - Incoming: ${volumes['incoming']:,.2f}")
            print(f"      - Outgoing: ${volumes['outgoing']:,.2f}")
            print(f"      - Net: ${net:,.2f}")
            print(f"      - Transactions: {volumes['count']}")
        
        # 5. Анализ источников средств
        print("\n[5/5] Analyzing funding sources...")
        
        # Группировка входящих транзакций по источникам
        sources = defaultdict(lambda: {'amount': 0, 'count': 0, 'tokens': set()})
        
        for tx in incoming:
            source = tx.get('from', 'UNKNOWN')
            amount = tx.get('amount', 0)
            token = tx.get('token', 'UNKNOWN')
            
            sources[source]['amount'] += amount
            sources[source]['count'] += 1
            sources[source]['tokens'].add(token)
        
        # Топ источников
        top_sources = sorted(sources.items(), 
                           key=lambda x: x[1]['amount'], 
                           reverse=True)[:10]
        
        print(f"  Top {len(top_sources)} funding sources:")
        for source_addr, data in top_sources:
            print(f"    • {source_addr[:15]}...{source_addr[-10:]}:")
            print(f"      - Total: ${data['amount']:,.2f}")
            print(f"      - Transactions: {data['count']}")
            print(f"      - Tokens: {', '.join(data['tokens'])}")
        
        # Итоговая статистика
        print(f"\n{'='*60}")
        print("SUMMARY")
        print(f"{'='*60}")
        print(f"Address: {normalized}")
        print(f"TRX Balance: {balance['trx_balance']:,.6f} TRX")
        print(f"Total Transactions: {len(all_transactions)}")
        print(f"Unique Sources: {len(sources)}")
        print(f"Tokens: {', '.join(token_volumes.keys())}")
        
        total_incoming = sum(vol['incoming'] for vol in token_volumes.values())
        total_outgoing = sum(vol['outgoing'] for vol in token_volumes.values())
        print(f"Total Incoming: ${total_incoming:,.2f}")
        print(f"Total Outgoing: ${total_outgoing:,.2f}")
        print(f"Net Flow: ${total_incoming - total_outgoing:,.2f}")
        
        return {
            'address': normalized,
            'balance': balance,
            'transactions': all_transactions,
            'statistics': {
                'total_txs': len(all_transactions),
                'incoming_txs': len(incoming),
                'outgoing_txs': len(outgoing),
                'unique_sources': len(sources),
                'tokens': list(token_volumes.keys()),
                'total_incoming': total_incoming,
                'total_outgoing': total_outgoing,
                'net_flow': total_incoming - total_outgoing
            }
        }
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}", exc_info=True)
        return None
        
    finally:
        await client.close()


async def check_address_with_aml_integration(address: str):
    """
    Проверка адреса с интеграцией AML системы
    
    Этот пример показывает, как использовать TronGrid для получения
    истории транзакций и затем проверять источники через AML систему.
    """
    print(f"\n{'='*60}")
    print("AML Integration Example")
    print(f"{'='*60}\n")
    
    normalized = normalize_tron_address(address)
    if not normalized:
        print(f"[ERROR] Invalid TRON address: {address}")
        return
    
    client = TronGridClient(api_key=os.getenv('TRONGRID_API_KEY'))
    
    try:
        # 1. Получить входящие транзакции
        print("[1/3] Getting incoming transactions...")
        incoming_txs = await client.get_trc20_transactions(
            normalized,
            limit=200,
            only_to=True  # Только входящие
        )
        print(f"  ✓ Found {len(incoming_txs)} incoming transactions")
        
        # 2. Извлечь уникальные источники
        sources = {}
        for tx in incoming_txs:
            source = tx.get('from')
            if source and source not in sources:
                sources[source] = {
                    'total_amount': 0,
                    'tx_count': 0,
                    'first_seen': tx.get('timestamp', 0),
                    'last_seen': tx.get('timestamp', 0)
                }
            
            if source in sources:
                sources[source]['total_amount'] += tx.get('amount', 0)
                sources[source]['tx_count'] += 1
                sources[source]['last_seen'] = max(
                    sources[source]['last_seen'],
                    tx.get('timestamp', 0)
                )
        
        print(f"  ✓ Found {len(sources)} unique sources")
        
        # 3. Проверить источники через AML систему
        print("\n[2/3] Checking sources with AML system...")
        print("  (This would integrate with your AML check system)")
        
        # Пример интеграции (закомментировано, т.к. требует импорта)
        # from examples.python_example import check_wallet_address_in_db
        # 
        # high_risk_sources = []
        # for source_addr, data in sources.items():
        #     result = check_wallet_address_in_db(
        #         source_addr,
        #         amount=data['total_amount']
        #     )
        #     risk_score = result.get('calculated_risk_score', 0)
        #     if risk_score >= 60:
        #         high_risk_sources.append({
        #             'address': source_addr,
        #             'risk_score': risk_score,
        #             'amount': data['total_amount'],
        #             'tx_count': data['tx_count']
        #         })
        
        print("  ✓ AML checks completed (simulated)")
        
        # 4. Итоговый отчет
        print("\n[3/3] Generating report...")
        
        # Топ источников по объему
        top_sources = sorted(
            sources.items(),
            key=lambda x: x[1]['total_amount'],
            reverse=True
        )[:5]
        
        print("\n  Top 5 funding sources by volume:")
        for source_addr, data in top_sources:
            print(f"    • {source_addr[:15]}...{source_addr[-10:]}:")
            print(f"      - Total: ${data['total_amount']:,.2f}")
            print(f"      - Transactions: {data['tx_count']}")
        
        print(f"\n{'='*60}")
        print("AML Integration Example Complete")
        print(f"{'='*60}")
        
    except Exception as e:
        logger.error(f"AML integration check failed: {e}", exc_info=True)
        
    finally:
        await client.close()


async def main():
    """Главная функция"""
    import sys
    
    # Получить адрес из аргументов или использовать тестовый
    if len(sys.argv) > 1:
        address = sys.argv[1]
    else:
        # Тестовый адрес (Binance hot wallet)
        address = "TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r"
        print("Using default test address (Binance hot wallet)")
    
    # Запустить анализ
    result = await analyze_address_transactions(address)
    
    if result:
        # Дополнительный пример с AML интеграцией
        print("\n" + "="*60)
        print("Running AML integration example...")
        print("="*60)
        await check_address_with_aml_integration(address)


if __name__ == "__main__":
    asyncio.run(main())
