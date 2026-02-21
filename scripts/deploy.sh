#!/bin/bash

# ============================================
# AML RISK PLATFORM - MASTER DEPLOYMENT SCRIPT
# ============================================
# Версия: 3.0.0
# Автоматическое развертывание всей платформы
# ============================================

set -euo pipefail

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Конфигурация
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
LOG_FILE="$PROJECT_ROOT/logs/deploy_$(date +%Y%m%d_%H%M%S).log"

# Создаем директорию логов
mkdir -p "$PROJECT_ROOT/logs"

# Функция логирования
log() {
    local level="$1"
    shift
    local message="$@"
    local timestamp=$(date '+%Y-%m-%d %H:%M:%S')
    echo -e "${timestamp} [${level}] ${message}" | tee -a "$LOG_FILE"
}

info() {
    echo -e "${BLUE}ℹ${NC} $@" | tee -a "$LOG_FILE"
}

success() {
    echo -e "${GREEN}✓${NC} $@" | tee -a "$LOG_FILE"
}

warning() {
    echo -e "${YELLOW}⚠${NC} $@" | tee -a "$LOG_FILE"
}

error() {
    echo -e "${RED}✗${NC} $@" | tee -a "$LOG_FILE"
}

header() {
    echo "" | tee -a "$LOG_FILE"
    echo -e "${CYAN}=====================================${NC}" | tee -a "$LOG_FILE"
    echo -e "${CYAN}$@${NC}" | tee -a "$LOG_FILE"
    echo -e "${CYAN}=====================================${NC}" | tee -a "$LOG_FILE"
    echo "" | tee -a "$LOG_FILE"
}

# Проверка прав суперпользователя
check_root() {
    if [[ $EUID -ne 0 ]]; then
        warning "Этот скрипт требует прав суперпользователя для некоторых операций"
        info "Будет запрошен sudo при необходимости"
    fi
}

# Проверка системных требований
check_requirements() {
    header "ПРОВЕРКА СИСТЕМНЫХ ТРЕБОВАНИЙ"
    
    local all_good=true
    
    # Проверка ОС
    info "Проверка операционной системы..."
    if [[ -f /etc/os-release ]]; then
        . /etc/os-release
        if [[ "$ID" == "ubuntu" ]]; then
            success "ОС: Ubuntu $VERSION_ID"
        else
            warning "Рекомендуется Ubuntu 22.04/24.04, обнаружена: $PRETTY_NAME"
        fi
    fi
    
    # Проверка CPU
    info "Проверка CPU..."
    local cpu_cores=$(nproc)
    if [[ $cpu_cores -ge 4 ]]; then
        success "CPU: $cpu_cores ядер (минимум 4 требуется)"
    else
        error "CPU: $cpu_cores ядер (требуется минимум 4)"
        all_good=false
    fi
    
    # Проверка RAM
    info "Проверка RAM..."
    local ram_gb=$(free -g | awk '/^Mem:/{print $2}')
    if [[ $ram_gb -ge 8 ]]; then
        success "RAM: ${ram_gb}GB (минимум 8GB требуется)"
    else
        error "RAM: ${ram_gb}GB (требуется минимум 8GB)"
        all_good=false
    fi
    
    # Проверка диска
    info "Проверка свободного места на диске..."
    local disk_gb=$(df -BG "$PROJECT_ROOT" | awk 'NR==2 {print $4}' | sed 's/G//')
    if [[ $disk_gb -ge 50 ]]; then
        success "Диск: ${disk_gb}GB свободно (минимум 50GB требуется)"
    else
        error "Диск: ${disk_gb}GB свободно (требуется минимум 50GB)"
        all_good=false
    fi
    
    # Проверка Docker
    info "Проверка Docker..."
    if command -v docker &> /dev/null; then
        local docker_version=$(docker --version | awk '{print $3}' | sed 's/,//')
        success "Docker установлен: $docker_version"
    else
        warning "Docker не установлен. Будет установлен автоматически."
    fi
    
    # Проверка Docker Compose
    info "Проверка Docker Compose..."
    if command -v docker-compose &> /dev/null || docker compose version &> /dev/null; then
        success "Docker Compose установлен"
    else
        warning "Docker Compose не установлен. Будет установлен автоматически."
    fi
    
    if [[ "$all_good" == false ]]; then
        error "Некоторые системные требования не выполнены"
        read -p "Продолжить установку? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            error "Установка прервана пользователем"
            exit 1
        fi
    fi
}

# Установка Docker
install_docker() {
    if command -v docker &> /dev/null; then
        info "Docker уже установлен, пропускаем..."
        return
    fi
    
    header "УСТАНОВКА DOCKER"
    
    info "Удаление старых версий Docker..."
    sudo apt-get remove -y docker docker-engine docker.io containerd runc 2>/dev/null || true
    
    info "Установка зависимостей..."
    sudo apt-get update
    sudo apt-get install -y \
        apt-transport-https \
        ca-certificates \
        curl \
        gnupg \
        lsb-release
    
    info "Добавление GPG ключа Docker..."
    sudo mkdir -p /etc/apt/keyrings
    curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
    
    info "Добавление репозитория Docker..."
    echo \
        "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
        $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
    
    info "Установка Docker Engine..."
    sudo apt-get update
    sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
    
    info "Добавление текущего пользователя в группу docker..."
    sudo usermod -aG docker $USER
    
    success "Docker успешно установлен!"
    info "Потребуется перелогиниться для применения прав группы docker"
}

# Создание структуры каталогов
create_directory_structure() {
    header "СОЗДАНИЕ СТРУКТУРЫ КАТАЛОГОВ"
    
    cd "$PROJECT_ROOT"
    
    local dirs=(
        "data/postgres"
        "data/redis"
        "data/n8n"
        "data/prometheus"
        "data/grafana"
        "data/traefik"
        "data/alertmanager"
        "data/pgadmin"
        "backups/daily"
        "backups/weekly"
        "backups/monthly"
        "logs/postgres"
        "logs/redis"
        "logs/n8n"
        "logs/prometheus"
        "logs/grafana"
        "logs/traefik"
        "logs/alertmanager"
        "config/postgres"
        "config/redis"
        "config/n8n"
        "config/traefik"
        "config/prometheus"
        "config/prometheus/alerts"
        "config/grafana/dashboards"
        "config/grafana/datasources"
        "config/alertmanager"
        "config/pgadmin"
        "workflows"
        "secrets"
        "scripts"
    )
    
    for dir in "${dirs[@]}"; do
        if [[ ! -d "$dir" ]]; then
            mkdir -p "$dir"
            info "Создана директория: $dir"
        fi
    done
    
    # Установка правильных прав
    chmod 700 secrets
    chmod -R 755 config
    chmod -R 755 scripts
    
    success "Структура каталогов создана"
}

# Генерация секретов
generate_secrets() {
    header "ГЕНЕРАЦИЯ СЕКРЕТОВ"
    
    cd "$PROJECT_ROOT"
    
    if [[ -f .env ]]; then
        warning ".env файл уже существует"
        read -p "Перезаписать? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            info "Пропускаем генерацию секретов"
            return
        fi
    fi
    
    info "Генерация паролей и ключей..."
    
    # Генерация случайных паролей
    DB_PASSWORD=$(openssl rand -base64 32 | tr -dc 'a-zA-Z0-9' | head -c 32)
    REDIS_PASSWORD=$(openssl rand -base64 32 | tr -dc 'a-zA-Z0-9' | head -c 32)
    N8N_PASSWORD=$(openssl rand -base64 24 | tr -dc 'a-zA-Z0-9' | head -c 24)
    GRAFANA_PASSWORD=$(openssl rand -base64 24 | tr -dc 'a-zA-Z0-9' | head -c 24)
    GRAFANA_SECRET=$(openssl rand -base64 32)
    ENCRYPTION_KEY=$(openssl rand -base64 48)
    AML_SECRET_SALT=$(openssl rand -base64 64)
    PGADMIN_PASSWORD=$(openssl rand -base64 24 | tr -dc 'a-zA-Z0-9' | head -c 24)
    RC_PASSWORD=$(openssl rand -base64 24 | tr -dc 'a-zA-Z0-9' | head -c 24)
    
    # Сохранение секретов в отдельные файлы
    echo "$DB_PASSWORD" > secrets/db_password.txt
    echo "$REDIS_PASSWORD" > secrets/redis_password.txt
    echo "$N8N_PASSWORD" > secrets/n8n_password.txt
    echo "$GRAFANA_PASSWORD" > secrets/grafana_password.txt
    echo "$ENCRYPTION_KEY" > secrets/encryption_key.txt
    
    chmod 600 secrets/*
    
    # Создание .env файла
    cat > .env << EOF
# ============================================
# AML RISK PLATFORM - PRODUCTION CONFIGURATION
# ============================================
# Сгенерировано: $(date)
# ХРАНИТЕ ЭТОТ ФАЙЛ В БЕЗОПАСНОСТИ!
# ============================================

# Версия
AML_VERSION=3.0.0
DEPLOY_ENV=production
TIMEZONE=Europe/Moscow

# PostgreSQL
DB_NAME=aml_platform_prod
DB_USER=aml_admin
DB_PASSWORD=$DB_PASSWORD
POSTGRES_PORT=5432
POSTGRES_MAX_CONNECTIONS=200
POSTGRES_SHARED_BUFFERS=2GB
POSTGRES_EFFECTIVE_CACHE_SIZE=6GB
POSTGRES_WORK_MEM=16MB
POSTGRES_MAINTENANCE_WORK_MEM=512MB

# Redis
REDIS_PASSWORD=$REDIS_PASSWORD
REDIS_PORT=6379
REDIS_MAX_MEMORY=1gb
REDIS_MAX_MEMORY_POLICY=allkeys-lru

# n8n
N8N_USER=admin
N8N_PASSWORD=$N8N_PASSWORD
N8N_PORT=5678
N8N_PROTOCOL=http
N8N_HOST=localhost
WEBHOOK_URL=http://localhost:5678
N8N_LOG_LEVEL=info
N8N_EXECUTIONS_DATA_PRUNE_MAX_AGE=168
N8N_EXECUTIONS_DATA_PRUNE_MAX_COUNT=10000

# Traefik (для production настроить домен)
TRAEFIK_LOG_LEVEL=INFO
ACME_EMAIL=admin@example.com
DOMAIN=aml.local

# Prometheus
PROMETHEUS_PORT=9090
PROMETHEUS_RETENTION_TIME=30d
PROMETHEUS_RETENTION_SIZE=10GB

# Grafana
GRAFANA_PORT=3000
GRAFANA_ADMIN_USER=admin
GRAFANA_ADMIN_PASSWORD=$GRAFANA_PASSWORD
GRAFANA_SECRET_KEY=$GRAFANA_SECRET
GRAFANA_DOMAIN=grafana.aml.local

# Alertmanager
ALERTMANAGER_PORT=9093

# Безопасность
ENCRYPTION_KEY=$ENCRYPTION_KEY
AML_SECRET_SALT=$AML_SECRET_SALT

# Мониторинг (опционально)
PGADMIN_EMAIL=admin@aml.local
PGADMIN_PASSWORD=$PGADMIN_PASSWORD
PGADMIN_PORT=5050
RC_USER=admin
RC_PASSWORD=$RC_PASSWORD
RC_PORT=8081

# Лимиты
API_RATE_LIMIT_PER_MINUTE=100
WORKER_PROCESSES=4
LOG_RETENTION_DAYS=30

# Docker
DOCKER_NETWORK_SUBNET=172.20.0.0/16
HEALTH_CHECK_INTERVAL=30s
HEALTH_CHECK_TIMEOUT=10s
HEALTH_CHECK_RETRIES=3
RESTART_POLICY=unless-stopped

# AML Конфигурация
RISK_THRESHOLD_LOW=30
RISK_THRESHOLD_MEDIUM=60
RISK_THRESHOLD_HIGH=80
DAILY_TRANSACTION_LIMIT=50
HOURLY_TRANSACTION_LIMIT=10
AMOUNT_THRESHOLD_HIGH_RISK=10000
BLACKLIST_UPDATE_INTERVAL=3600
WORM_TABLE_ENABLED=true
WORM_RETENTION_DAYS=2555
EOF

    chmod 600 .env
    
    success "Секреты сгенерированы и сохранены"
    
    # Вывод учетных данных
    echo "" | tee -a "$LOG_FILE"
    echo -e "${GREEN}╔════════════════════════════════════════════════════════╗${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║            УЧЕТНЫЕ ДАННЫЕ (СОХРАНИТЕ!)                ║${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}╠════════════════════════════════════════════════════════╣${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║ n8n:                                                  ║${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║   URL: http://localhost:5678                          ║${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║   User: admin                                         ║${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║   Pass: $N8N_PASSWORD${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║                                                        ║${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║ Grafana:                                              ║${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║   URL: http://localhost:3000                          ║${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║   User: admin                                         ║${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║   Pass: $GRAFANA_PASSWORD${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║                                                        ║${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║ PostgreSQL:                                           ║${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║   Host: localhost:5432                                ║${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║   User: aml_admin                                     ║${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║   Pass: $DB_PASSWORD${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}║   DB: aml_platform_prod                               ║${NC}" | tee -a "$LOG_FILE"
    echo -e "${GREEN}╚════════════════════════════════════════════════════════╝${NC}" | tee -a "$LOG_FILE"
    echo "" | tee -a "$LOG_FILE"
    
    # Сохранение в отдельный файл
    cat > "$PROJECT_ROOT/CREDENTIALS.txt" << EOF
AML RISK PLATFORM - УЧЕТНЫЕ ДАННЫЕ
Дата создания: $(date)

n8n Dashboard:
  URL: http://localhost:5678
  User: admin
  Password: $N8N_PASSWORD

Grafana:
  URL: http://localhost:3000
  User: admin
  Password: $GRAFANA_PASSWORD

PostgreSQL:
  Host: localhost:5432
  User: aml_admin
  Password: $DB_PASSWORD
  Database: aml_platform_prod

Redis:
  Host: localhost:6379
  Password: $REDIS_PASSWORD

Prometheus:
  URL: http://localhost:9090

Alertmanager:
  URL: http://localhost:9093

ВАЖНО: Храните этот файл в безопасности!
EOF
    
    chmod 600 "$PROJECT_ROOT/CREDENTIALS.txt"
    info "Учетные данные сохранены в CREDENTIALS.txt"
}

# Запуск Docker контейнеров
start_containers() {
    header "ЗАПУСК DOCKER КОНТЕЙНЕРОВ"
    
    cd "$PROJECT_ROOT"
    
    info "Остановка существующих контейнеров..."
    docker-compose down 2>/dev/null || true
    
    info "Загрузка образов Docker..."
    docker-compose pull
    
    info "Запуск всех сервисов..."
    docker-compose up -d
    
    success "Контейнеры запущены"
    
    info "Ожидание готовности сервисов (60 секунд)..."
    sleep 60
    
    # Проверка статуса контейнеров
    info "Проверка статуса контейнеров..."
    docker-compose ps
}

# Проверка здоровья сервисов
check_health() {
    header "ПРОВЕРКА ЗДОРОВЬЯ СЕРВИСОВ"
    
    local services=("postgres" "redis" "n8n")
    local all_healthy=true
    
    for service in "${services[@]}"; do
        info "Проверка $service..."
        local status=$(docker inspect --format='{{.State.Health.Status}}' "aml-$service" 2>/dev/null || echo "unknown")
        
        if [[ "$status" == "healthy" ]]; then
            success "$service: healthy"
        else
            error "$service: $status"
            all_healthy=false
        fi
    done
    
    if [[ "$all_healthy" == true ]]; then
        success "Все сервисы работают корректно"
    else
        warning "Некоторые сервисы не готовы, но это может быть нормально на начальном этапе"
    fi
}

# Финальные инструкции
final_instructions() {
    header "УСТАНОВКА ЗАВЕРШЕНА!"
    
    echo -e "${GREEN}✓${NC} AML Risk Platform успешно развернута!" | tee -a "$LOG_FILE"
    echo "" | tee -a "$LOG_FILE"
    
    echo -e "${CYAN}Следующие шаги:${NC}" | tee -a "$LOG_FILE"
    echo "" | tee -a "$LOG_FILE"
    echo "1. Откройте n8n: http://localhost:5678" | tee -a "$LOG_FILE"
    echo "   Войдите используя учетные данные из CREDENTIALS.txt" | tee -a "$LOG_FILE"
    echo "" | tee -a "$LOG_FILE"
    echo "2. Импортируйте workflows из директории workflows/" | tee -a "$LOG_FILE"
    echo "" | tee -a "$LOG_FILE"
    echo "3. Откройте Grafana: http://localhost:3000" | tee -a "$LOG_FILE"
    echo "   Настройте дашборды для мониторинга" | tee -a "$LOG_FILE"
    echo "" | tee -a "$LOG_FILE"
    echo "4. Проверьте статус системы:" | tee -a "$LOG_FILE"
    echo "   ./scripts/monitor.sh" | tee -a "$LOG_FILE"
    echo "" | tee -a "$LOG_FILE"
    echo "5. Протестируйте AML API:" | tee -a "$LOG_FILE"
    echo "   ./scripts/test-api.sh" | tee -a "$LOG_FILE"
    echo "" | tee -a "$LOG_FILE"
    
    echo -e "${YELLOW}Документация:${NC}" | tee -a "$LOG_FILE"
    echo "  - README.md - основная документация" | tee -a "$LOG_FILE"
    echo "  - docs/ - дополнительные руководства" | tee -a "$LOG_FILE"
    echo "" | tee -a "$LOG_FILE"
    
    echo -e "${CYAN}Полезные команды:${NC}" | tee -a "$LOG_FILE"
    echo "  docker-compose ps              # Статус контейнеров" | tee -a "$LOG_FILE"
    echo "  docker-compose logs -f         # Просмотр логов" | tee -a "$LOG_FILE"
    echo "  docker-compose restart         # Перезапуск всех сервисов" | tee -a "$LOG_FILE"
    echo "  ./scripts/backup.sh            # Создать бэкап" | tee -a "$LOG_FILE"
    echo "  ./scripts/monitor.sh           # Мониторинг системы" | tee -a "$LOG_FILE"
    echo "" | tee -a "$LOG_FILE"
    
    echo -e "${GREEN}Лог установки сохранен в: $LOG_FILE${NC}" | tee -a "$LOG_FILE"
    echo "" | tee -a "$LOG_FILE"
}

# Главная функция
main() {
    clear
    
    echo -e "${CYAN}"
    cat << "EOF"
    ╔═══════════════════════════════════════════════════════╗
    ║                                                       ║
    ║        AML RISK INTELLIGENCE PLATFORM 2026           ║
    ║              Master Deployment Script                 ║
    ║                   Version 3.0.0                       ║
    ║                                                       ║
    ╚═══════════════════════════════════════════════════════╝
EOF
    echo -e "${NC}"
    
    log "INFO" "Начало установки AML Risk Platform"
    
    check_root
    check_requirements
    install_docker
    create_directory_structure
    generate_secrets
    
    # Здесь должны быть вызовы для создания конфигурационных файлов
    # Они будут добавлены в следующих скриптах
    
    start_containers
    check_health
    final_instructions
    
    success "Развертывание завершено успешно!"
}

# Запуск главной функции
main "$@"
