#!/bin/bash

# ============================================
# AML RISK PLATFORM - API KEYS TESTER
# ============================================
# Проверка всех настроенных API ключей
# ============================================

set -euo pipefail

# Конфигурация
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Цвета
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# Загрузка .env
if [[ -f "$PROJECT_ROOT/.env" ]]; then
    source "$PROJECT_ROOT/.env"
else
    echo -e "${RED}Ошибка: .env файл не найден!${NC}"
    exit 1
fi

# Заголовок
echo ""
echo -e "${CYAN}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║         AML PLATFORM API KEYS VALIDATION              ║${NC}"
echo -e "${CYAN}╚════════════════════════════════════════════════════════╝${NC}"
echo ""

# Счетчики
TOTAL=0
SUCCESS=0
FAILED=0
SKIPPED=0

# Функция тестирования
test_api() {
    local name="$1"
    local test_command="$2"
    
    TOTAL=$((TOTAL + 1))
    echo -ne "Testing ${name}... "
    
    if eval "$test_command" &>/dev/null; then
        echo -e "${GREEN}✓ OK${NC}"
        SUCCESS=$((SUCCESS + 1))
        return 0
    else
        echo -e "${RED}✗ FAILED${NC}"
        FAILED=$((FAILED + 1))
        return 1
    fi
}

# Функция пропуска
skip_api() {
    local name="$1"
    local reason="$2"
    
    TOTAL=$((TOTAL + 1))
    SKIPPED=$((SKIPPED + 1))
    echo -e "Testing ${name}... ${YELLOW}⊘ SKIPPED${NC} ($reason)"
}

echo -e "${BLUE}━━━ Core Services ━━━${NC}"
echo ""

# 1. Telegram Bot
if [[ -n "${TELEGRAM_BOT_TOKEN:-}" ]]; then
    TELEGRAM_TEST='curl -s "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/getMe" | grep -q "\"ok\":true"'
    test_api "Telegram Bot API" "$TELEGRAM_TEST"
    
    # Дополнительная проверка Chat ID
    if [[ -n "${TELEGRAM_ALERTS_CHAT_ID:-}" ]]; then
        TELEGRAM_CHAT_TEST='curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" -d "chat_id=${TELEGRAM_ALERTS_CHAT_ID}" -d "text=✅ AML Platform API test" | grep -q "\"ok\":true"'
        test_api "Telegram Chat ID" "$TELEGRAM_CHAT_TEST"
    else
        skip_api "Telegram Chat ID" "not configured"
    fi
else
    skip_api "Telegram Bot API" "not configured"
    skip_api "Telegram Chat ID" "bot not configured"
fi

echo ""
echo -e "${BLUE}━━━ Blockchain Intelligence APIs ━━━${NC}"
echo ""

# 2. ChainAbuse
if [[ -n "${CHAINABUSE_API_KEY:-}" ]]; then
    CHAINABUSE_TEST='curl -s -H "Authorization: Bearer ${CHAINABUSE_API_KEY}" "https://api.chainabuse.com/v1/scams?limit=1" | grep -q "scams"'
    test_api "ChainAbuse API" "$CHAINABUSE_TEST"
else
    skip_api "ChainAbuse API" "not configured"
fi

# 3. Arkham Intelligence
if [[ -n "${ARKHAM_API_KEY:-}" ]]; then
    ARKHAM_TEST='curl -s -H "API-Key: ${ARKHAM_API_KEY}" "https://api.arkhamintelligence.com/health" -o /dev/null -w "%{http_code}" | grep -q "200"'
    test_api "Arkham Intelligence" "$ARKHAM_TEST"
else
    skip_api "Arkham Intelligence" "not configured"
fi

# 4. Covalent
if [[ -n "${COVALENT_API_KEY:-}" ]]; then
    COVALENT_TEST='curl -s "https://api.covalenthq.com/v1/1/address/0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb/balances_v2/?key=${COVALENT_API_KEY}" | grep -q "data"'
    test_api "Covalent API" "$COVALENT_TEST"
else
    skip_api "Covalent API" "not configured"
fi

# 5. Nansen
if [[ -n "${NANSEN_API_KEY:-}" ]]; then
    NANSEN_TEST='curl -s -H "X-API-KEY: ${NANSEN_API_KEY}" "https://api.nansen.ai/v1/health" -o /dev/null -w "%{http_code}" | grep -q "200"'
    test_api "Nansen API" "$NANSEN_TEST"
else
    skip_api "Nansen API" "not configured"
fi

echo ""
echo -e "${BLUE}━━━ Blockchain Data APIs ━━━${NC}"
echo ""

# 6. Etherscan
if [[ -n "${ETHERSCAN_API_KEY:-}" ]]; then
    ETHERSCAN_TEST='curl -s "https://api.etherscan.io/api?module=account&action=balance&address=0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb&tag=latest&apikey=${ETHERSCAN_API_KEY}" | grep -q "\"status\":\"1\""'
    test_api "Etherscan API" "$ETHERSCAN_TEST"
else
    skip_api "Etherscan API" "not configured"
fi

# 7. Dune Analytics
if [[ -n "${DUNE_API_KEY:-}" ]]; then
    DUNE_TEST='curl -s -H "X-Dune-API-Key: ${DUNE_API_KEY}" "https://api.dune.com/api/v1/health" -o /dev/null -w "%{http_code}" | grep -q "200"'
    test_api "Dune Analytics" "$DUNE_TEST"
else
    skip_api "Dune Analytics" "not configured"
fi

# 8. Bitquery
if [[ -n "${BITQUERY_API_KEY:-}" ]]; then
    BITQUERY_TEST='curl -s -H "X-API-KEY: ${BITQUERY_API_KEY}" "https://graphql.bitquery.io/health" -o /dev/null -w "%{http_code}" | grep -q "200"'
    test_api "Bitquery API" "$BITQUERY_TEST"
else
    skip_api "Bitquery API" "not configured"
fi

echo ""
echo -e "${BLUE}━━━ Email Configuration ━━━${NC}"
echo ""

# 9. SMTP (если включен)
if [[ "${SMTP_ENABLED:-false}" == "true" ]]; then
    if [[ -n "${SMTP_HOST:-}" ]] && [[ -n "${SMTP_USER:-}" ]] && [[ -n "${SMTP_PASSWORD:-}" ]]; then
        # Простая проверка подключения к SMTP серверу
        SMTP_TEST='nc -zv ${SMTP_HOST} ${SMTP_PORT:-587} 2>&1 | grep -q "succeeded"'
        test_api "SMTP Server" "$SMTP_TEST"
    else
        skip_api "SMTP Server" "incomplete configuration"
    fi
else
    skip_api "SMTP Server" "disabled"
fi

# Итоговая статистика
echo ""
echo -e "${CYAN}╔════════════════════════════════════════════════════════╗${NC}"
echo -e "${CYAN}║                   TEST SUMMARY                         ║${NC}"
echo -e "${CYAN}╠════════════════════════════════════════════════════════╣${NC}"
echo -e "${CYAN}║${NC} Total APIs tested:    ${TOTAL}"
echo -e "${CYAN}║${NC} ${GREEN}✓ Successful:${NC}         ${SUCCESS}"
echo -e "${CYAN}║${NC} ${RED}✗ Failed:${NC}             ${FAILED}"
echo -e "${CYAN}║${NC} ${YELLOW}⊘ Skipped:${NC}            ${SKIPPED}"

if [[ $TOTAL -gt 0 ]]; then
    SUCCESS_RATE=$((SUCCESS * 100 / TOTAL))
    echo -e "${CYAN}║${NC} Success Rate:         ${SUCCESS_RATE}%"
fi

echo -e "${CYAN}╚════════════════════════════════════════════════════════╝${NC}"
echo ""

# Рекомендации
if [[ $FAILED -gt 0 ]]; then
    echo -e "${YELLOW}⚠️  Рекомендации:${NC}"
    echo ""
    echo "1. Проверьте API ключи в .env файле"
    echo "2. Убедитесь, что ключи активны в dashboard провайдеров"
    echo "3. Проверьте лимиты использования API"
    echo "4. См. документацию: docs/SETUP_API_KEYS.md"
    echo ""
fi

if [[ $SUCCESS -ge 2 ]]; then
    echo -e "${GREEN}✅ Минимальная конфигурация готова для работы!${NC}"
    echo ""
    echo "Обязательные API настроены:"
    if [[ -n "${TELEGRAM_BOT_TOKEN:-}" ]]; then
        echo "  ✓ Telegram Bot (для алертов)"
    fi
    if [[ -n "${CHAINABUSE_API_KEY:-}" ]]; then
        echo "  ✓ ChainAbuse (для scam detection)"
    fi
    echo ""
fi

if [[ $SKIPPED -gt 0 ]]; then
    echo -e "${BLUE}💡 Опциональные API не настроены:${NC}"
    echo ""
    [[ -z "${ARKHAM_API_KEY:-}" ]] && echo "  • Arkham Intelligence - для enrichment данных"
    [[ -z "${COVALENT_API_KEY:-}" ]] && echo "  • Covalent - для multi-chain support"
    [[ -z "${NANSEN_API_KEY:-}" ]] && echo "  • Nansen - для профессиональной аналитики"
    [[ -z "${ETHERSCAN_API_KEY:-}" ]] && echo "  • Etherscan - для Ethereum данных"
    [[ -z "${DUNE_API_KEY:-}" ]] && echo "  • Dune Analytics - для custom queries"
    echo ""
    echo "См. docs/SETUP_API_KEYS.md для инструкций по настройке"
    echo ""
fi

# Следующие шаги
echo -e "${CYAN}📋 Следующие шаги:${NC}"
echo ""
echo "1. Импортировать workflows в n8n:"
echo "   См. docs/IMPORT_WORKFLOWS.md"
echo ""
echo "2. Настроить credentials в n8n:"
echo "   - PostgreSQL credential"
echo "   - Telegram Bot credential"
echo "   - ChainAbuse credential"
echo ""
echo "3. Активировать workflows в n8n dashboard"
echo ""
echo "4. Протестировать AML API:"
echo "   ./scripts/test-api.sh"
echo ""

# Exit код
if [[ $FAILED -gt 0 ]]; then
    exit 1
else
    exit 0
fi
