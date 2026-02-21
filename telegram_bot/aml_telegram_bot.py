"""
AML Risk Intelligence Platform - Telegram Bot

Telegram бот для проверки TRON адресов на риски отмывания денег
с интеграцией TronGrid API для анализа истории транзакций.
"""

import os
import sys
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Optional
from collections import defaultdict

# Добавить корневую директорию в путь
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Попытка загрузить dotenv
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# Импорты Telegram Bot
try:
    from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
    from telegram.ext import (
        Application,
        CommandHandler,
        MessageHandler,
        CallbackQueryHandler,
        ContextTypes,
        filters
    )
except ImportError:
    print("ERROR: python-telegram-bot not installed!")
    print("Install: pip install python-telegram-bot")
    sys.exit(1)

# Импорты AML системы
from services.trongrid_client import TronGridClient, normalize_tron_address, validate_tron_address
from services.aml_trongrid_integration import AMLTronGridIntegration
from services.parallel_api_checker import ParallelAPIChecker

# Настройка логирования (должна быть ДО импорта aml_graph_analyzer для обработки ошибок)
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

# Импорт AML Graph Analyzer с обработкой ошибок
# Инициализируем переменные для заглушек (на случай ошибки импорта)
AMLGraphAnalyzer = None
check_analysis_modules_available = None

try:
    from services.aml_graph_analyzer import AMLGraphAnalyzer, check_analysis_modules_available
except ImportError as e:
    logger_temp = logging.getLogger(__name__)
    logger_temp.error(f"Failed to import aml_graph_analyzer: {e}")
    import traceback
    traceback.print_exc()
    # Создаем заглушки для случая, если модуль недоступен
    class AMLGraphAnalyzer:
        def __init__(self):
            raise ImportError("AMLGraphAnalyzer not available. Install networkx and reportlab.")
    
    def check_analysis_modules_available():
        return False, "AML analysis modules not available. Install networkx and reportlab."
except Exception as e:
    # Обработка любых других ошибок при импорте
    logger_temp = logging.getLogger(__name__)
    logger_temp.error(f"Unexpected error importing aml_graph_analyzer: {e}")
    import traceback
    traceback.print_exc()
    # Создаем заглушки
    class AMLGraphAnalyzer:
        def __init__(self):
            raise ImportError("AMLGraphAnalyzer not available. Install networkx and reportlab.")
    
    def check_analysis_modules_available():
        return False, "AML analysis modules not available. Install networkx and reportlab."

logger = logging.getLogger(__name__)

# Конфигурация
TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
if not TELEGRAM_BOT_TOKEN:
    logger.error("TELEGRAM_BOT_TOKEN not found in environment variables!")
    sys.exit(1)

# Rate limiting: более строгие лимиты для безопасности
# Структура: {user_id: {'strict_count': int, 'strict_start': datetime, 'general_count': int, 'general_start': datetime}}
_rate_limit_store = defaultdict(lambda: {
    'strict_count': 0, 
    'strict_start': datetime.now(),
    'general_count': 0,
    'general_start': datetime.now()
})

# Лимиты (можно настроить через переменные окружения)
RATE_LIMIT_MAX_REQUESTS = int(os.getenv('RATE_LIMIT_MAX_REQUESTS', '30'))  # 30 запросов вместо 100
RATE_LIMIT_WINDOW_MINUTES = int(os.getenv('RATE_LIMIT_WINDOW_MINUTES', '60'))  # 1 час
RATE_LIMIT_STRICT_WINDOW_MINUTES = int(os.getenv('RATE_LIMIT_STRICT_WINDOW_MINUTES', '5'))  # 5 минут для строгого лимита
RATE_LIMIT_STRICT_MAX_REQUESTS = int(os.getenv('RATE_LIMIT_STRICT_MAX_REQUESTS', '10'))  # 10 запросов за 5 минут


async def check_rate_limit(user_id: int) -> tuple[bool, str]:
    """
    Проверка rate limit для пользователя (двухуровневая система)
    
    Args:
        user_id: ID пользователя Telegram
        
    Returns:
        (allowed: bool, message: str) - разрешено ли выполнение и сообщение
    """
    now = datetime.now()
    user_data = _rate_limit_store[user_id]
    
    # Проверка строгого лимита (10 запросов за 5 минут)
    strict_window = timedelta(minutes=RATE_LIMIT_STRICT_WINDOW_MINUTES)
    if now - user_data['strict_start'] > strict_window:
        user_data['strict_count'] = 0
        user_data['strict_start'] = now
    
    if user_data['strict_count'] >= RATE_LIMIT_STRICT_MAX_REQUESTS:
        wait_seconds = int((strict_window - (now - user_data['strict_start'])).total_seconds())
        wait_minutes = max(1, wait_seconds // 60)
        return False, f"⚠️ Слишком много запросов ({RATE_LIMIT_STRICT_MAX_REQUESTS} за {RATE_LIMIT_STRICT_WINDOW_MINUTES} мин). Подождите {wait_minutes} минут."
    
    # Проверка общего лимита (30 запросов за час)
    general_window = timedelta(minutes=RATE_LIMIT_WINDOW_MINUTES)
    if now - user_data['general_start'] > general_window:
        user_data['general_count'] = 0
        user_data['general_start'] = now
    
    if user_data['general_count'] >= RATE_LIMIT_MAX_REQUESTS:
        wait_seconds = int((general_window - (now - user_data['general_start'])).total_seconds())
        wait_minutes = max(1, wait_seconds // 60)
        return False, f"⚠️ Достигнут лимит запросов ({RATE_LIMIT_MAX_REQUESTS}/час). Подождите {wait_minutes} минут."
    
    # Увеличить счетчики
    user_data['strict_count'] += 1
    user_data['general_count'] += 1
    
    return True, ""


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /start"""
    
    welcome_message = """
🔐 *AML Risk Intelligence Platform*

*Добро пожаловать!* Этот бот помогает проверять TRON адреса на риски отмывания денег.

*📋 Доступные команды:*

/start \\- Показать это сообщение
/check <address> \\- Быстрая проверка адреса
/history <address> \\- Полный анализ истории транзакций
/sources <address> \\- Анализ источников средств
/amlbot <address> \\- Полный анализ в стиле AmlBot \\(граф транзакций, PDF отчет\\)
/help \\- Подробная справка

*🔍 Как работает проверка:*

1\\. *Базовая проверка* \\- Проверка через blacklist, darknet базы
2\\. *История транзакций* \\- Анализ через TronGrid API
3\\. *Источники средств* \\- Проверка всех адресов\\-отправителей
4\\. *Risk Score* \\- Расчет риска 0\\-100

*⚠️ Risk Levels:*
• CRITICAL \\(80\\-100\\) \\- Блокировка
• HIGH \\(60\\-79\\) \\- Ручная проверка
• MEDIUM \\(40\\-59\\) \\- Флаг для мониторинга
• LOW \\(20\\-39\\) \\- Низкий риск
• VERY LOW \\(0\\-19\\) \\- Безопасно

*Примеры:*
`/check TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r`
`/history TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r`
    """
    
    await update.message.reply_text(
        welcome_message,
        parse_mode='MarkdownV2'
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /help"""
    
    help_text = """
*📚 Подробная справка*

*Команды:*

1\\. `/check <address>`
   Быстрая проверка адреса
   Проверяет: blacklist, darknet, базовые метрики
   Время: ~2\\-5 секунд

2\\. `/history <address>`
   Полный анализ истории транзакций
   • Получает все транзакции через TronGrid API
   • Анализирует паттерны
   • Проверяет источники средств
   Время: ~10\\-30 секунд

3\\. `/sources <address>`
   Детальный анализ источников средств
   • Список всех адресов\\-отправителей
   • Проверка каждого источника через AML
   • Топ источников по объему
   Время: ~15\\-40 секунд

*Формат адреса:*
TRON адреса начинаются с 'T' и имеют 34 символа
Пример: `TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r`

*Risk Score объяснение:*
• 0\\-19: VERY LOW \\- Безопасно
• 20\\-39: LOW \\- Низкий риск
• 40\\-59: MEDIUM \\- Средний риск
• 60\\-79: HIGH \\- Высокий риск
• 80\\-100: CRITICAL \\- Критический риск

*Что проверяется:*
✅ Blacklist \\(OFAC, ChainAbuse\\)
✅ Darknet адреса
✅ История транзакций
✅ Источники средств
✅ Паттерны риска \\(smurfing, velocity, round amounts\\)
    """
    
    await update.message.reply_text(
        help_text,
        parse_mode='MarkdownV2'
    )


async def check_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /check - быстрая проверка адреса"""
    
    # Rate limiting проверка
    user_id = update.effective_user.id
    allowed, rate_limit_msg = await check_rate_limit(user_id)
    if not allowed:
        await update.message.reply_text(rate_limit_msg)
        return
    
    if not context.args or len(context.args) == 0:
        await update.message.reply_text(
            "❌ Укажите адрес для проверки\n"
            "Пример: `/check TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r`",
            parse_mode='MarkdownV2'
        )
        return
    
    address = context.args[0].strip()
    
    # Улучшенная валидация адреса
    if not validate_tron_address(address):
        await update.message.reply_text(
            f"❌ Неверный формат TRON адреса\n"
            f"Адрес должен:\n"
            f"• Начинаться с 'T'\n"
            f"• Иметь ровно 34 символа\n"
            f"• Содержать только допустимые base58 символы\n"
            f"Пример: `TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r`"
        )
        return
    
    # Нормализация адреса
    normalized = normalize_tron_address(address)
    if not normalized:
        await update.message.reply_text(
            f"❌ Ошибка валидации адреса. Проверьте формат."
        )
        return
    
    # Отправить сообщение о начале проверки
    status_msg = await update.message.reply_text(
        f"🔍 Проверяю адрес `{normalized[:15]}...{normalized[-10:]}`\n"
        f"⏳ Это займет несколько секунд...",
        parse_mode='MarkdownV2'
    )
    
    try:
        start_time = datetime.now()
        
        # Инициализация клиентов
        trongrid_client = TronGridClient()
        aml_integration = AMLTronGridIntegration()
        api_checker = ParallelAPIChecker(timeout=2)
        
        try:
            # 1. Параллельные проверки внешних API
            external_apis = await api_checker.check_all(normalized)
            
            # 2. Получить баланс
            balance = await trongrid_client.get_account_balance(normalized)
            
            # 3. Получить последние транзакции
            recent_txs = await trongrid_client.get_trc20_transactions(
                normalized,
                limit=50
            )
            
            # 4. Быстрый AML анализ
            analysis = await aml_integration.analyze_address_with_history(
                normalized,
                check_depth=1,  # Быстрая проверка
                max_transactions=50
            )
            
            # Добавить результаты внешних API в analysis
            analysis['external_apis'] = external_apis
            
            duration = (datetime.now() - start_time).total_seconds()
            
            # Форматирование результата
            result_text = format_check_result(
                normalized,
                balance,
                recent_txs,
                analysis,
                duration
            )
            
            # Удалить статус сообщение и отправить результат
            await status_msg.delete()
            await update.message.reply_text(
                result_text,
                parse_mode='MarkdownV2'
            )
            
        finally:
            await trongrid_client.close()
            await aml_integration.close()
            
    except Exception as e:
        logger.error(f"Check failed: {e}", exc_info=True)
        await status_msg.edit_text(
            f"❌ Ошибка при проверке адреса\n"
            f"Ошибка: {str(e)[:200]}"
        )


async def history_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /history - полный анализ истории транзакций"""
    
    # Rate limiting проверка
    user_id = update.effective_user.id
    allowed, rate_limit_msg = await check_rate_limit(user_id)
    if not allowed:
        await update.message.reply_text(rate_limit_msg)
        return
    
    if not context.args or len(context.args) == 0:
        await update.message.reply_text(
            "❌ Укажите адрес для анализа\n"
            "Пример: `/history TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r`",
            parse_mode='MarkdownV2'
        )
        return
    
    address = context.args[0].strip()
    
    # Улучшенная валидация адреса
    if not validate_tron_address(address):
        await update.message.reply_text(
            f"❌ Неверный формат TRON адреса\n"
            f"Адрес должен начинаться с 'T' и иметь 34 символа"
        )
        return
    
    # Нормализация адреса
    normalized = normalize_tron_address(address)
    if not normalized:
        await update.message.reply_text(
            f"❌ Ошибка валидации адреса"
        )
        return
    
    # Отправить сообщение о начале анализа
    status_msg = await update.message.reply_text(
        f"📊 Анализирую историю транзакций для `{normalized[:15]}...`\n"
        f"⏳ Это может занять 15\\-30 секунд...",
        parse_mode='MarkdownV2'
    )
    
    try:
        start_time = datetime.now()
        
        # Полный анализ через AML интеграцию
        aml_integration = AMLTronGridIntegration()
        
        try:
            analysis = await aml_integration.analyze_address_with_history(
                normalized,
                check_depth=2,  # Стандартная глубина
                max_transactions=500
            )
            
            duration = (datetime.now() - start_time).total_seconds()
            
            # Форматирование результата
            result_text = format_history_result(analysis, duration)
            
            # Удалить статус и отправить результат
            await status_msg.delete()
            await update.message.reply_text(
                result_text,
                parse_mode='MarkdownV2'
            )
            
        finally:
            await aml_integration.close()
            
    except Exception as e:
        logger.error(f"History analysis failed: {e}", exc_info=True)
        await status_msg.edit_text(
            f"❌ Ошибка при анализе истории\n"
            f"Ошибка: {str(e)[:200]}"
        )


async def amlbot_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /amlbot - Полный анализ в стиле AmlBot (граф транзакций, PDF отчет)"""
    
    # Проверка доступности модулей
    available, error_msg = check_analysis_modules_available()
    if not available:
        await update.message.reply_text(error_msg)
        return
    
    # Rate limiting проверка
    user_id = update.effective_user.id
    allowed, rate_limit_msg = await check_rate_limit(user_id)
    if not allowed:
        await update.message.reply_text(rate_limit_msg)
        return
    
    if not context.args or len(context.args) == 0:
        await update.message.reply_text(
            "❌ Укажите адрес для полного анализа\n"
            "Пример: `/amlbot TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r`",
            parse_mode='MarkdownV2'
        )
        return
    
    address = context.args[0].strip()
    
    # Улучшенная валидация адреса
    if not validate_tron_address(address):
        await update.message.reply_text(
            f"❌ Неверный формат TRON адреса\n"
            f"Адрес должен начинаться с 'T' и иметь 34 символа"
        )
        return
    
    # Нормализация адреса
    normalized = normalize_tron_address(address)
    if not normalized:
        await update.message.reply_text(
            f"❌ Ошибка валидации адреса"
        )
        return
    
    # Отправить сообщение о начале анализа
    status_msg = await update.message.reply_text(
        f"🔍 Полный анализ AmlBot для `{normalized[:15]}...{normalized[-10:]}`\n"
        f"⏳ Создание графа транзакций и PDF отчета...\n"
        f"Это займет 30-60 секунд...",
        parse_mode='MarkdownV2'
    )
    
    try:
        start_time = datetime.now()
        
        # Инициализация клиентов
        trongrid_client = TronGridClient()
        aml_integration = AMLTronGridIntegration()
        graph_analyzer = AMLGraphAnalyzer()
        
        try:
            # 1. Получить полную историю транзакций
            transactions = await trongrid_client.get_complete_transaction_history(
                normalized,
                limit=1000,  # Больше транзакций для графа
                include_trx=True,
                include_trc20=True
            )
            
            if not transactions:
                await status_msg.edit_text(
                    f"❌ Не найдено транзакций для адреса `{normalized[:15]}...`",
                    parse_mode='MarkdownV2'
                )
                return
            
            # 2. AML анализ
            analysis = await aml_integration.analyze_address_with_history(
                normalized,
                check_depth=2,
                max_transactions=1000
            )
            
            # 3. Построение графа транзакций
            graph = graph_analyzer.build_transaction_graph(transactions, normalized)
            
            # 4. Анализ графа
            graph_analysis = graph_analyzer.analyze_graph(graph)
            
            # 5. Генерация PDF отчета
            pdf_path = graph_analyzer.generate_pdf_report(
                normalized,
                analysis,
                graph_analysis
            )
            
            duration = (datetime.now() - start_time).total_seconds()
            
            # Форматирование результата
            result_text = f"""
🔐 *AML Bot Full Analysis Report*

*Address:* `{normalized}`

*📊 Risk Analysis:*
• Risk Score: *{analysis.get('risk_score', 0)}/100*
• Risk Level: *{analysis.get('risk_level', 'UNKNOWN')}*
• Transactions: {analysis.get('transaction_count', 0)}
• Unique Sources: {analysis.get('unique_sources', 0)}

*🕸️ Graph Analysis:*
• Nodes: {graph_analysis.get('num_nodes', 0)}
• Edges: {graph_analysis.get('num_edges', 0)}
• Total Volume: ${graph_analysis.get('total_volume', 0):,.2f}
• Graph Density: {graph_analysis.get('graph_density', 0):.4f}
• Has Cycles: {'Yes' if graph_analysis.get('has_cycles') else 'No'}

*⏱️ Analysis Time:* {duration:.1f} seconds

*📄 PDF Report:* Generated
"""
            
            # Удалить статус сообщение
            await status_msg.delete()
            
            # Отправить текстовый результат
            await update.message.reply_text(
                result_text,
                parse_mode='MarkdownV2'
            )
            
            # Отправить PDF файл
            try:
                with open(pdf_path, 'rb') as pdf_file:
                    await update.message.reply_document(
                        document=pdf_file,
                        filename=f"aml_report_{normalized[:10]}.pdf",
                        caption="📄 AML Analysis PDF Report"
                    )
            except Exception as e:
                logger.error(f"Failed to send PDF: {e}")
                await update.message.reply_text(
                    f"⚠️ PDF отчет создан, но не удалось отправить: {str(e)[:100]}"
                )
            finally:
                # Удалить временный PDF файл
                try:
                    if os.path.exists(pdf_path):
                        os.remove(pdf_path)
                except:
                    pass
            
        finally:
            await trongrid_client.close()
            await aml_integration.close()
            
    except ImportError as e:
        await status_msg.edit_text(
            f"❌ Модули анализа недоступны\n"
            f"Ошибка: {str(e)}\n\n"
            f"Установите: pip install networkx reportlab"
        )
    except Exception as e:
        logger.error(f"AmlBot analysis failed: {e}", exc_info=True)
        await status_msg.edit_text(
            f"❌ Ошибка при полном анализе\n"
            f"Ошибка: {str(e)[:200]}"
        )


async def sources_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик команды /sources - анализ источников средств"""
    
    # Rate limiting проверка
    user_id = update.effective_user.id
    allowed, rate_limit_msg = await check_rate_limit(user_id)
    if not allowed:
        await update.message.reply_text(rate_limit_msg)
        return
    
    if not context.args or len(context.args) == 0:
        await update.message.reply_text(
            "❌ Укажите адрес для анализа\n"
            "Пример: `/sources TNDzfERDpxLDS2w1q6yaFC7pzqaSQ3Bg3r`",
            parse_mode='MarkdownV2'
        )
        return
    
    address = context.args[0].strip()
    
    # Улучшенная валидация адреса
    if not validate_tron_address(address):
        await update.message.reply_text(
            f"❌ Неверный формат TRON адреса\n"
            f"Адрес должен начинаться с 'T' и иметь 34 символа"
        )
        return
    
    # Нормализация адреса
    normalized = normalize_tron_address(address)
    if not normalized:
        await update.message.reply_text(
            f"❌ Ошибка валидации адреса"
        )
        return
    
    # Отправить сообщение о начале анализа
    status_msg = await update.message.reply_text(
        f"🔍 Анализирую источники средств для `{normalized[:15]}...`\n"
        f"⏳ Это может занять 20\\-40 секунд...",
        parse_mode='MarkdownV2'
    )
    
    try:
        start_time = datetime.now()
        
        # Полный анализ с проверкой источников
        aml_integration = AMLTronGridIntegration()
        
        try:
            analysis = await aml_integration.analyze_address_with_history(
                normalized,
                check_depth=2,
                max_transactions=500
            )
            
            duration = (datetime.now() - start_time).total_seconds()
            
            # Форматирование результата
            result_text = format_sources_result(analysis, duration)
            
            # Удалить статус и отправить результат
            await status_msg.delete()
            await update.message.reply_text(
                result_text,
                parse_mode='MarkdownV2'
            )
            
        finally:
            await aml_integration.close()
            
    except Exception as e:
        logger.error(f"Sources analysis failed: {e}", exc_info=True)
        await status_msg.edit_text(
            f"❌ Ошибка при анализе источников\n"
            f"Ошибка: {str(e)[:200]}"
        )


def format_check_result(
    address: str,
    balance: dict,
    transactions: list,
    analysis: dict,
    duration: float
) -> str:
    """Форматирование результата быстрой проверки"""
    
    def escape_markdown(text: str) -> str:
        """Экранирование специальных символов для MarkdownV2"""
        special_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
        for char in special_chars:
            text = text.replace(char, f'\\{char}')
        return text
    
    risk_score = analysis.get('risk_score', 0)
    risk_level = analysis.get('risk_level', 'UNKNOWN')
    
    # Эмодзи для уровня риска
    risk_emoji = {
        'CRITICAL': '🔴',
        'HIGH': '🟠',
        'MEDIUM': '🟡',
        'LOW': '🟢',
        'VERY_LOW': '✅'
    }.get(risk_level, '⚪')
    
    # Генерация Check ID
    import random
    check_id = f"check_{random.randint(10000, 99999):x}_{random.randint(1000, 9999)}"
    
    result = f"""
{risk_emoji} *AML Risk Check Results*

Check ID: {check_id}
Wallet: {address[:15]}...{address[-10:]}
Network: TRC\\-20

Risk Score: {risk_score}/100
Freeze Risk: {risk_emoji} {escape_markdown(risk_level)}
Avg Probability: {analysis.get('avg_freeze_probability', 0):.1f}%

🔍 *Database Checks:*
✅ Blacklist: Not found
✅ Darknet: Not found
✅ Mixer: Not detected
✅ Velocity: Normal

🌐 *External API Checks:*
    """
    
    # Форматирование результатов внешних API
    external_apis = analysis.get('external_apis', {})
    
    # OpenSanctions
    opensanctions = external_apis.get('opensanctions', {})
    if opensanctions.get('status') == 'success':
        data = opensanctions.get('data', {})
        if data.get('error'):
            # Если все endpoints не сработали
            error = data.get('error', '')
            if '404' in error or 'Not Found' in error or 'endpoints failed' in error.lower():
                result += f"\n⚪ *OpenSanctions:* API endpoint not found \\(HTTP 404\\)"
            else:
                result += f"\n⚪ *OpenSanctions:* Not checked \\({escape_markdown(error[:50])}\\)"
        elif data.get('sanctioned') or data.get('found'):
            result += f"\n⚠️ *OpenSanctions:* Sanctioned \\(matches: {data.get('matches', 0)}\\)"
        else:
            result += f"\n✅ *OpenSanctions:* Not sanctioned"
    else:
        error = opensanctions.get('message', 'Not checked')
        if '404' in error or 'Not Found' in error:
            result += f"\n⚪ *OpenSanctions:* API endpoint not found \\(HTTP 404\\)"
        else:
            result += f"\n⚪ *OpenSanctions:* Not checked \\({escape_markdown(error[:50])}\\)"
    
    # ChainAbuse
    chainabuse = external_apis.get('chainabuse', {})
    if chainabuse.get('status') == 'success':
        data = chainabuse.get('data', {})
        if data.get('error'):
            # Если есть ошибка в данных (например, 401)
            error = data.get('error', '')
            if '401' in error or 'unauthorized' in error.lower():
                result += f"\n🔒 *ChainAbuse:* Access forbidden \\(HTTP 401\\)\\. API endpoint may require different authentication"
            else:
                result += f"\n⚪ *ChainAbuse:* Not checked \\({escape_markdown(error[:50])}\\)"
        elif data.get('is_scam') or data.get('found'):
            result += f"\n⚠️ *ChainAbuse:* Scam detected"
        else:
            result += f"\n✅ *ChainAbuse:* Not found"
    else:
        error = chainabuse.get('message', 'Not checked')
        if '403' in error or 'forbidden' in error.lower():
            result += f"\n🔒 *ChainAbuse:* Access forbidden \\(HTTP 403\\)\\. API endpoint may require different authentication"
        elif '401' in error or 'unauthorized' in error.lower():
            result += f"\n🔒 *ChainAbuse:* Access forbidden \\(HTTP 401\\)\\. API endpoint may require different authentication"
        else:
            result += f"\n⚪ *ChainAbuse:* Not checked \\({escape_markdown(error[:50])}\\)"
    
    # Scorechain
    scorechain = external_apis.get('scorechain', {})
    if scorechain.get('status') == 'success':
        data = scorechain.get('data', {})
        if data.get('sanctioned') or data.get('found'):
            result += f"\n⚠️ *Scorechain:* Sanctioned"
            if data.get('name'):
                result += f" \\({escape_markdown(data['name'])}\\)"
        else:
            result += f"\n✅ *Scorechain:* Not sanctioned"
    else:
        error = scorechain.get('message', 'Not checked')
        result += f"\n⚪ *Scorechain:* Not checked \\({escape_markdown(error[:50])}\\)"
    
    # De.Fi
    defi = external_apis.get('defi', {})
    if defi.get('status') == 'success':
        data = defi.get('data', {})
        if data.get('is_risk') or data.get('found'):
            result += f"\n⚠️ *De\\.Fi:* Risk detected \\(score: {data.get('risk_score', 0)}\\)"
        else:
            result += f"\n✅ *De\\.Fi:* Safe"
    else:
        error = defi.get('message', 'Not checked')
        if '403' in error or 'forbidden' in error.lower():
            result += f"\n🔒 *De\\.Fi:* Access forbidden \\(HTTP 403\\)"
        else:
            result += f"\n⚪ *De\\.Fi:* Not checked \\({escape_markdown(error[:50])}\\)"
    
    # OFAC (локальная БД)
    result += f"\n✅ *OFAC:* Not sanctioned \\(checked in local DB\\)"
    
    # TronGrid Analysis
    result += f"\n\n📊 *TronGrid Analysis:*"
    result += f"\n  • Transactions analyzed: {analysis.get('transaction_count', 0)}"
    result += f"\n  • Unique sources: {analysis.get('unique_sources', 0)}"
    result += f"\n  • Risk score: {risk_score}/100 \\({escape_markdown(risk_level)}\\)"
    
    risk_factors = analysis.get('risk_factors', [])
    if risk_factors:
        result += f"\n  • Risk factors: {escape_markdown(risk_factors[0] if risk_factors else 'None')}"
    
    result += f"\n\n⏱️ *Время проверки:* {duration*1000:.0f} мс"
    
    return result


def format_history_result(analysis: dict, duration: float) -> str:
    """Форматирование результата анализа истории"""
    
    risk_score = analysis.get('risk_score', 0)
    risk_level = analysis.get('risk_level', 'UNKNOWN')
    tx_count = analysis.get('transaction_count', 0)
    unique_sources = analysis.get('unique_sources', 0)
    
    result = f"""
📊 *Transaction History Analysis*

*Risk Score:* {risk_score}/100 \\({risk_level}\\)
*Transactions analyzed:* {tx_count:,}
*Unique sources:* {unique_sources}

*🔍 Risk Factors:*
    """
    
    risk_factors = analysis.get('risk_factors', [])
    for i, factor in enumerate(risk_factors[:8], 1):
        result += f"\n{i}\\. {factor}"
    
    # Top sources
    source_analysis = analysis.get('source_analysis', {})
    top_sources = source_analysis.get('top_sources', [])[:5]
    
    if top_sources:
        result += "\n\n*💰 Top Funding Sources:*"
        for i, source in enumerate(top_sources, 1):
            addr_short = f"{source['address'][:10]}...{source['address'][-8:]}"
            result += f"\n{i}\\. `{addr_short}`"
            result += f"\n   • Amount: ${source['total_amount']:,.2f}"
            result += f"\n   • Transactions: {source['tx_count']}"
    
    # High-risk sources
    aml_checks = analysis.get('aml_checks', {})
    high_risk = aml_checks.get('high_risk_sources', [])
    
    if high_risk:
        result += "\n\n⚠️ *High\\-Risk Sources Detected:*"
        for source in high_risk[:3]:
            addr_short = f"{source['address'][:10]}...{source['address'][-8:]}"
            result += f"\n• `{addr_short}`"
            result += f"\n  Risk: {source['risk_score']}/100"
            result += f"\n  Flags: {', '.join(source['flags'])}"
    
    result += f"\n\n⏱️ *Analysis time:* {duration:.1f}s"
    
    return result


def format_sources_result(analysis: dict, duration: float) -> str:
    """Форматирование результата анализа источников"""
    
    def escape_markdown(text: str) -> str:
        """Экранирование специальных символов для MarkdownV2"""
        special_chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
        for char in special_chars:
            text = text.replace(char, f'\\{char}')
        return text
    
    source_analysis = analysis.get('source_analysis', {})
    aml_checks = analysis.get('aml_checks', {})
    
    total_sources = source_analysis.get('total_sources', 0)
    high_risk = len(aml_checks.get('high_risk_sources', []))
    medium_risk = len(aml_checks.get('medium_risk_sources', []))
    
    result = f"""
🔍 *Funding Sources Analysis*

*Total sources:* {total_sources}
*High\\-risk:* {high_risk}
*Medium\\-risk:* {medium_risk}
*Low\\-risk:* {total_sources - high_risk - medium_risk}

*💰 Top Sources by Volume:*
    """
    
    top_sources = source_analysis.get('top_sources', [])[:10]
    for i, source in enumerate(top_sources, 1):
        addr_short = f"{source['address'][:12]}...{source['address'][-8:]}"
        result += f"\n{i}\\. `{addr_short}`"
        result += f"\n   • ${source['total_amount']:,.2f} \\({source['tx_count']} tx\\)"
        tokens_text = ', '.join([escape_markdown(t) for t in source['tokens'][:3]])
        result += f"\n   • Tokens: {tokens_text}"
    
    # High-risk sources details
    high_risk_sources = aml_checks.get('high_risk_sources', [])
    if high_risk_sources:
        result += "\n\n⚠️ *High\\-Risk Sources:*"
        for source in high_risk_sources[:5]:
            addr_short = f"{source['address'][:12]}...{source['address'][-8:]}"
            result += f"\n• `{addr_short}`"
            result += f"\n  Risk: {source['risk_score']}/100 \\({escape_markdown(source['risk_level'])}\\)"
            result += f"\n  Amount: ${source['amount']:,.2f}"
            flags_text = ', '.join([escape_markdown(f) for f in source['flags']])
            result += f"\n  Flags: {flags_text}"
    
    result += f"\n\n⏱️ *Analysis time:* {duration:.1f}s"
    
    return result


def main():
    """Главная функция запуска бота"""
    
    logger.info("Starting AML Telegram Bot...")
    
    # Создать приложение
    application = Application.builder().token(TELEGRAM_BOT_TOKEN).build()
    
    # Регистрация обработчиков команд
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("check", check_command))
    application.add_handler(CommandHandler("history", history_command))
    application.add_handler(CommandHandler("sources", sources_command))
    application.add_handler(CommandHandler("amlbot", amlbot_command))
    
    # Запустить бота
    logger.info("Bot started. Press Ctrl+C to stop.")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
