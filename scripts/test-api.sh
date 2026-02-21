#!/bin/bash

# ============================================
# AML RISK PLATFORM - API TESTING SCRIPT
# ============================================
# Тестирование AML API эндпоинтов
# ============================================

set -euo pipefail

# Конфигурация
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Загрузка переменных окружения
if [[ -f "$PROJECT_ROOT/.env" ]]; then
    source "$PROJECT_ROOT/.env"
fi

# Настройки
N8N_URL="${WEBHOOK_URL:-http://localhost:5678}"
N8N_USER="${N8N_USER:-admin}"
N8N_PASSWORD="${N8N_PASSWORD:-}"

# Цвета
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m'

# Счетчики
TESTS_PASSED=0
TESTS_FAILED=0
TESTS_TOTAL=0

# Функция для вывода заголовка
print_header() {
    echo ""
    echo -e "${CYAN}╔════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║              AML PLATFORM API TESTS                    ║${NC}"
    echo -e "${CYAN}╚════════════════════════════════════════════════════════╝${NC}"
    echo ""
}

# Функция тестирования
test_api() {
    local test_name="$1"
    local method="$2"
    local endpoint="$3"
    local data="$4"
    local expected_code="${5:-200}"
    
    TESTS_TOTAL=$((TESTS_TOTAL + 1))
    
    echo -ne "Testing: ${test_name}... "
    
    local response
    local http_code
    
    if [[ "$method" == "POST" ]]; then
        response=$(curl -s -w "\n%{http_code}" \
            -X POST \
            -H "Content-Type: application/json" \
            -u "${N8N_USER}:${N8N_PASSWORD}" \
            -d "$data" \
            "${N8N_URL}${endpoint}" 2>/dev/null || echo -e "\n000")
    else
        response=$(curl -s -w "\n%{http_code}" \
            -u "${N8N_USER}:${N8N_PASSWORD}" \
            "${N8N_URL}${endpoint}" 2>/dev/null || echo -e "\n000")
    fi
    
    http_code=$(echo "$response" | tail -1)
    body=$(echo "$response" | sed '$d')
    
    if [[ "$http_code" == "$expected_code" ]]; then
        echo -e "${GREEN}✓ PASSED${NC} (HTTP $http_code)"
        TESTS_PASSED=$((TESTS_PASSED + 1))
        
        if [[ -n "$body" ]] && [[ "$body" != "000" ]]; then
            echo "$body" | jq '.' 2>/dev/null || echo "$body"
        fi
        return 0
    else
        echo -e "${RED}✗ FAILED${NC} (Expected: $expected_code, Got: $http_code)"
        TESTS_FAILED=$((TESTS_FAILED + 1))
        
        if [[ -n "$body" ]]; then
            echo "Response: $body"
        fi
        return 1
    fi
}

# Тест 1: Health Check
test_health_check() {
    echo ""
    echo -e "${BLUE}━━━ Health Check Tests ━━━${NC}"
    echo ""
    
    test_api "n8n health check" "GET" "/healthz" "" "200"
}

# Тест 2: AML Check - Clean Address
test_aml_clean() {
    echo ""
    echo -e "${BLUE}━━━ AML Check - Clean Address ━━━${NC}"
    echo ""
    
    local test_data='{
  "transaction_id": "test_tx_001",
  "wallet_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
  "amount": 100.50,
  "currency": "USDT",
  "network": "ethereum",
  "counterparty": "0x8626f6940E2eb28930eFb4CeF49B2d1F2C9C1199",
  "timestamp": "'$(date -u +%Y-%m-%dT%H:%M:%SZ)'"
}'
    
    test_api "Clean address check" "POST" "/webhook/aml-check" "$test_data" "200"
}

# Тест 3: AML Check - Blacklisted Address
test_aml_blacklisted() {
    echo ""
    echo -e "${BLUE}━━━ AML Check - Blacklisted Address ━━━${NC}"
    echo ""
    
    # Используем известный санкционный адрес из OFAC (Tornado Cash)
    local test_data='{
  "transaction_id": "test_tx_002",
  "wallet_address": "0x8589427373D6D84E98730D7795D8f6f8731FDA16",
  "amount": 1000.00,
  "currency": "ETH",
  "network": "ethereum",
  "counterparty": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
  "timestamp": "'$(date -u +%Y-%m-%dT%H:%M:%SZ)'"
}'
    
    test_api "Blacklisted address check" "POST" "/webhook/aml-check" "$test_data" "200"
}

# Тест 4: AML Check - High Amount
test_aml_high_amount() {
    echo ""
    echo -e "${BLUE}━━━ AML Check - High Amount Transaction ━━━${NC}"
    echo ""
    
    local test_data='{
  "transaction_id": "test_tx_003",
  "wallet_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
  "amount": 50000.00,
  "currency": "USDT",
  "network": "ethereum",
  "counterparty": "0x8626f6940E2eb28930eFb4CeF49B2d1F2C9C1199",
  "timestamp": "'$(date -u +%Y-%m-%dT%H:%M:%SZ)'"
}'
    
    test_api "High amount check" "POST" "/webhook/aml-check" "$test_data" "200"
}

# Тест 5: AML Check - Invalid Data
test_aml_invalid() {
    echo ""
    echo -e "${BLUE}━━━ AML Check - Invalid Data ━━━${NC}"
    echo ""
    
    local test_data='{
  "transaction_id": "test_tx_004",
  "wallet_address": "invalid_address",
  "amount": -100,
  "currency": "USDT"
}'
    
    test_api "Invalid data check" "POST" "/webhook/aml-check" "$test_data" "400"
}

# Тест 6: Risk Profile Lookup
test_risk_profile() {
    echo ""
    echo -e "${BLUE}━━━ Risk Profile Lookup ━━━${NC}"
    echo ""
    
    local address="0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb"
    
    test_api "Get risk profile" "GET" "/webhook/risk-profile/${address}" "" "200"
}

# Тест 7: Velocity Check
test_velocity() {
    echo ""
    echo -e "${BLUE}━━━ Velocity Check (Multiple Transactions) ━━━${NC}"
    echo ""
    
    local wallet="0x$(openssl rand -hex 20)"
    
    for i in {1..5}; do
        local test_data='{
  "transaction_id": "test_velocity_'$i'",
  "wallet_address": "'$wallet'",
  "amount": 100.00,
  "currency": "USDT",
  "network": "ethereum",
  "timestamp": "'$(date -u +%Y-%m-%dT%H:%M:%SZ)'"
}'
        
        test_api "Velocity test $i/5" "POST" "/webhook/aml-check" "$test_data" "200"
        sleep 1
    done
}

# Тест 8: Performance Test
test_performance() {
    echo ""
    echo -e "${BLUE}━━━ Performance Test ━━━${NC}"
    echo ""
    
    local total_time=0
    local iterations=10
    
    echo "Sending $iterations requests..."
    
    for i in $(seq 1 $iterations); do
        local test_data='{
  "transaction_id": "perf_test_'$i'",
  "wallet_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
  "amount": '$i'00.00,
  "currency": "USDT",
  "network": "ethereum",
  "timestamp": "'$(date -u +%Y-%m-%dT%H:%M:%SZ)'"
}'
        
        local start_time=$(date +%s%N)
        
        curl -s -X POST \
            -H "Content-Type: application/json" \
            -u "${N8N_USER}:${N8N_PASSWORD}" \
            -d "$test_data" \
            "${N8N_URL}/webhook/aml-check" > /dev/null 2>&1
        
        local end_time=$(date +%s%N)
        local elapsed=$((($end_time - $start_time) / 1000000))
        
        total_time=$(($total_time + $elapsed))
        
        echo -ne "Request $i/$iterations: ${elapsed}ms\r"
    done
    
    echo ""
    local avg_time=$(($total_time / $iterations))
    
    echo -ne "Average response time: "
    if [[ $avg_time -lt 500 ]]; then
        echo -e "${GREEN}${avg_time}ms${NC} (< 500ms target)"
    elif [[ $avg_time -lt 1000 ]]; then
        echo -e "${YELLOW}${avg_time}ms${NC} (acceptable)"
    else
        echo -e "${RED}${avg_time}ms${NC} (> 1000ms, needs optimization)"
    fi
}

# Тест 9: Concurrent Requests
test_concurrent() {
    echo ""
    echo -e "${BLUE}━━━ Concurrent Requests Test ━━━${NC}"
    echo ""
    
    local concurrent=5
    echo "Sending $concurrent concurrent requests..."
    
    for i in $(seq 1 $concurrent); do
        (
            local test_data='{
  "transaction_id": "concurrent_'$i'",
  "wallet_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
  "amount": '$i'00.00,
  "currency": "USDT",
  "network": "ethereum",
  "timestamp": "'$(date -u +%Y-%m-%dT%H:%M:%SZ)'"
}'
            
            curl -s -X POST \
                -H "Content-Type: application/json" \
                -u "${N8N_USER}:${N8N_PASSWORD}" \
                -d "$test_data" \
                "${N8N_URL}/webhook/aml-check" > /dev/null 2>&1
        ) &
    done
    
    wait
    echo -e "${GREEN}✓${NC} All concurrent requests completed"
}

# Тест 10: Metrics Endpoint
test_metrics() {
    echo ""
    echo -e "${BLUE}━━━ Metrics Endpoint Test ━━━${NC}"
    echo ""
    
    test_api "Prometheus metrics" "GET" "/metrics" "" "200"
}

# Вывод отчета
print_report() {
    echo ""
    echo -e "${CYAN}╔════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║                    TEST SUMMARY                        ║${NC}"
    echo -e "${CYAN}╠════════════════════════════════════════════════════════╣${NC}"
    echo -e "${CYAN}║${NC} Total Tests:     $TESTS_TOTAL"
    echo -e "${CYAN}║${NC} ${GREEN}Passed:${NC}          $TESTS_PASSED"
    echo -e "${CYAN}║${NC} ${RED}Failed:${NC}          $TESTS_FAILED"
    
    local success_rate=0
    if [[ $TESTS_TOTAL -gt 0 ]]; then
        success_rate=$((TESTS_PASSED * 100 / TESTS_TOTAL))
    fi
    
    echo -ne "${CYAN}║${NC} Success Rate:    "
    if [[ $success_rate -ge 90 ]]; then
        echo -e "${GREEN}${success_rate}%${NC}"
    elif [[ $success_rate -ge 70 ]]; then
        echo -e "${YELLOW}${success_rate}%${NC}"
    else
        echo -e "${RED}${success_rate}%${NC}"
    fi
    
    echo -e "${CYAN}╚════════════════════════════════════════════════════════╝${NC}"
    echo ""
    
    if [[ $TESTS_FAILED -eq 0 ]]; then
        echo -e "${GREEN}🎉 All tests passed!${NC}"
        return 0
    else
        echo -e "${RED}Some tests failed. Check the output above for details.${NC}"
        return 1
    fi
}

# Главная функция
main() {
    print_header
    
    # Проверка доступности n8n
    echo "Checking n8n availability..."
    if ! curl -s "${N8N_URL}/healthz" > /dev/null 2>&1; then
        echo -e "${RED}✗${NC} n8n is not accessible at ${N8N_URL}"
        echo "Please make sure n8n is running:"
        echo "  docker-compose ps aml-n8n"
        exit 1
    fi
    echo -e "${GREEN}✓${NC} n8n is accessible"
    
    # Запуск тестов
    test_health_check
    test_aml_clean
    test_aml_blacklisted
    test_aml_high_amount
    test_aml_invalid
    test_risk_profile
    test_velocity
    test_performance
    test_concurrent
    test_metrics
    
    # Вывод отчета
    print_report
}

# Обработка аргументов
case "${1:-}" in
    --quick|-q)
        print_header
        test_health_check
        test_aml_clean
        print_report
        ;;
    --performance|-p)
        print_header
        test_performance
        test_concurrent
        ;;
    --help|-h)
        echo "AML Platform API Test Suite"
        echo ""
        echo "Usage: $0 [OPTIONS]"
        echo ""
        echo "Options:"
        echo "  (none)           Run all tests"
        echo "  -q, --quick      Run quick smoke tests"
        echo "  -p, --performance  Run performance tests only"
        echo "  -h, --help       Show this help"
        echo ""
        ;;
    *)
        main
        ;;
esac
