#!/bin/bash

# ============================================
# AML RISK PLATFORM - UPDATE SCRIPT
# ============================================
# Обновление всех компонентов системы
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

# Флаги
WITH_BACKUP=false
FORCE=false

# Функции логирования
log() {
    echo -e "${GREEN}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} $@"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $@"
}

error() {
    echo -e "${RED}[ERROR]${NC} $@"
}

info() {
    echo -e "${BLUE}[INFO]${NC} $@"
}

# Функция использования
usage() {
    cat << EOF
Использование: $0 [OPTIONS]

Обновление AML Platform до последних версий

OPTIONS:
    --with-backup        Создать бэкап перед обновлением
    --force              Пропустить подтверждение
    -h, --help           Показать эту справку

EXAMPLES:
    $0 --with-backup
    $0 --force

EOF
    exit 1
}

# Парсинг аргументов
while [[ $# -gt 0 ]]; do
    case $1 in
        --with-backup)
            WITH_BACKUP=true
            shift
            ;;
        --force)
            FORCE=true
            shift
            ;;
        -h|--help)
            usage
            ;;
        *)
            error "Неизвестная опция: $1"
            usage
            ;;
    esac
done

# Заголовок
print_header() {
    clear
    echo -e "${CYAN}"
    cat << "EOF"
    ╔═══════════════════════════════════════════════════════╗
    ║                                                       ║
    ║          AML RISK PLATFORM UPDATE SCRIPT             ║
    ║                   Version 3.0.0                       ║
    ║                                                       ║
    ╚═══════════════════════════════════════════════════════╝
EOF
    echo -e "${NC}"
}

# Проверка текущих версий
check_current_versions() {
    log "Проверка текущих версий контейнеров..."
    echo ""
    
    docker-compose ps --format "table {{.Name}}\t{{.Image}}\t{{.Status}}"
    
    echo ""
}

# Создание бэкапа
create_backup() {
    log "Создание бэкапа перед обновлением..."
    
    if [[ -f "$SCRIPT_DIR/backup.sh" ]]; then
        bash "$SCRIPT_DIR/backup.sh"
        
        if [[ $? -eq 0 ]]; then
            log "Бэкап создан успешно"
        else
            error "Ошибка при создании бэкапа"
            read -p "Продолжить без бэкапа? (y/N): " -n 1 -r
            echo
            if [[ ! $REPLY =~ ^[Yy]$ ]]; then
                exit 1
            fi
        fi
    else
        warning "Скрипт backup.sh не найден, пропускаем создание бэкапа"
    fi
}

# Остановка сервисов
stop_services() {
    log "Остановка сервисов..."
    
    cd "$PROJECT_ROOT"
    docker-compose down
    
    log "Сервисы остановлены"
}

# Загрузка новых образов
pull_images() {
    log "Загрузка обновленных образов Docker..."
    echo ""
    
    cd "$PROJECT_ROOT"
    
    # Показываем прогресс для каждого сервиса
    local services=("postgres" "redis" "n8n" "traefik" "prometheus" "grafana" "alertmanager")
    
    for service in "${services[@]}"; do
        info "Обновление $service..."
        docker-compose pull "$service" 2>/dev/null || warning "Не удалось обновить $service"
    done
    
    echo ""
    log "Загрузка образов завершена"
}

# Обновление Docker Compose
update_docker_compose() {
    log "Проверка версии Docker Compose..."
    
    local current_version=$(docker-compose version --short 2>/dev/null || echo "0.0.0")
    info "Текущая версия: $current_version"
    
    # Получение последней версии
    local latest_version=$(curl -s https://api.github.com/repos/docker/compose/releases/latest | grep '"tag_name"' | sed -E 's/.*"v([^"]+)".*/\1/')
    
    if [[ -n "$latest_version" ]]; then
        info "Последняя версия: $latest_version"
        
        if [[ "$current_version" != "$latest_version" ]]; then
            read -p "Обновить Docker Compose до версии $latest_version? (y/N): " -n 1 -r
            echo
            
            if [[ $REPLY =~ ^[Yy]$ ]]; then
                log "Обновление Docker Compose..."
                
                sudo curl -L "https://github.com/docker/compose/releases/download/v${latest_version}/docker-compose-$(uname -s)-$(uname -m)" \
                    -o /usr/local/bin/docker-compose
                
                sudo chmod +x /usr/local/bin/docker-compose
                
                log "Docker Compose обновлен до версии $latest_version"
            fi
        else
            log "Docker Compose уже последней версии"
        fi
    else
        warning "Не удалось определить последнюю версию Docker Compose"
    fi
}

# Очистка старых образов
cleanup_old_images() {
    log "Очистка старых образов Docker..."
    
    # Удаляем dangling images
    local dangling=$(docker images -f "dangling=true" -q | wc -l)
    
    if [[ $dangling -gt 0 ]]; then
        info "Найдено $dangling неиспользуемых образов"
        docker image prune -f
        log "Старые образы удалены"
    else
        log "Неиспользуемых образов не найдено"
    fi
    
    # Показываем освобожденное место
    info "Освобождение места на диске..."
    docker system prune -f --volumes=false
}

# Миграция базы данных
migrate_database() {
    log "Проверка необходимости миграции базы данных..."
    
    # Запускаем только PostgreSQL для миграции
    docker-compose up -d postgres
    
    sleep 10
    
    # Проверяем версию схемы
    local schema_version=$(docker exec aml-postgres psql -U "${DB_USER:-aml_admin}" -d "${DB_NAME:-aml_platform_prod}" -t -c "SELECT value FROM system_config WHERE key='schema_version';" 2>/dev/null | tr -d ' ' || echo "0")
    
    info "Текущая версия схемы: ${schema_version:-unknown}"
    
    # Здесь можно добавить логику миграций при необходимости
    # if [[ "$schema_version" == "1.0" ]]; then
    #     log "Применение миграции 1.0 -> 2.0..."
    #     docker exec aml-postgres psql -U "${DB_USER}" -d "${DB_NAME}" -f /migrations/1.0_to_2.0.sql
    # fi
    
    docker-compose stop postgres
}

# Запуск обновленных сервисов
start_services() {
    log "Запуск обновленных сервисов..."
    
    cd "$PROJECT_ROOT"
    docker-compose up -d
    
    log "Ожидание готовности сервисов (60 секунд)..."
    sleep 60
    
    log "Проверка статуса сервисов..."
    docker-compose ps
}

# Проверка здоровья после обновления
health_check() {
    log "Проверка здоровья обновленных сервисов..."
    echo ""
    
    local services=("postgres" "redis" "n8n")
    local all_healthy=true
    
    for service in "${services[@]}"; do
        local container="aml-$service"
        
        if docker ps --format '{{.Names}}' | grep -q "^${container}$"; then
            local health=$(docker inspect --format='{{.State.Health.Status}}' "$container" 2>/dev/null || echo "none")
            
            printf "%-15s" "$service:"
            
            if [[ "$health" == "healthy" ]]; then
                echo -e "${GREEN}✓ Healthy${NC}"
            elif [[ "$health" == "starting" ]]; then
                echo -e "${YELLOW}⏳ Starting${NC}"
                all_healthy=false
            elif [[ "$health" == "none" ]]; then
                echo -e "${BLUE}○ No health check${NC}"
            else
                echo -e "${RED}✗ Unhealthy${NC}"
                all_healthy=false
            fi
        else
            printf "%-15s" "$service:"
            echo -e "${RED}✗ Not running${NC}"
            all_healthy=false
        fi
    done
    
    echo ""
    
    if [[ "$all_healthy" == true ]]; then
        log "Все сервисы работают корректно"
        return 0
    else
        warning "Некоторые сервисы требуют внимания"
        return 1
    fi
}

# Вывод новых версий
show_updated_versions() {
    log "Обновленные версии компонентов:"
    echo ""
    
    docker-compose ps --format "table {{.Name}}\t{{.Image}}\t{{.Status}}"
    
    echo ""
}

# Финальные инструкции
final_instructions() {
    echo ""
    echo -e "${CYAN}╔════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║              ОБНОВЛЕНИЕ ЗАВЕРШЕНО                      ║${NC}"
    echo -e "${CYAN}╚════════════════════════════════════════════════════════╝${NC}"
    echo ""
    
    echo "Рекомендуемые действия после обновления:"
    echo ""
    echo "1. Проверить логи на наличие ошибок:"
    echo "   docker-compose logs -f --tail=100"
    echo ""
    echo "2. Запустить тесты API:"
    echo "   ./scripts/test-api.sh"
    echo ""
    echo "3. Проверить мониторинг:"
    echo "   ./scripts/monitor.sh"
    echo ""
    echo "4. Проверить Grafana дашборды:"
    echo "   http://localhost:${GRAFANA_PORT:-3000}"
    echo ""
    
    if [[ "$WITH_BACKUP" == true ]]; then
        echo "Бэкап был создан перед обновлением."
        echo "В случае проблем можно откатиться:"
        echo "   ./scripts/restore.sh backups/daily/postgres_*.sql.gz"
        echo ""
    fi
}

# Главная функция
main() {
    print_header
    
    cd "$PROJECT_ROOT"
    
    # Подтверждение
    if [[ "$FORCE" != true ]]; then
        warning "Вы собираетесь обновить все компоненты AML Platform"
        echo ""
        read -p "Продолжить? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            log "Обновление отменено"
            exit 0
        fi
    fi
    
    # Проверка текущих версий
    check_current_versions
    
    # Создание бэкапа
    if [[ "$WITH_BACKUP" == true ]]; then
        create_backup
    fi
    
    # Обновление Docker Compose
    update_docker_compose
    
    # Остановка сервисов
    stop_services
    
    # Загрузка новых образов
    pull_images
    
    # Миграция БД (если нужна)
    # migrate_database
    
    # Запуск обновленных сервисов
    start_services
    
    # Проверка здоровья
    health_check
    
    # Очистка старых образов
    cleanup_old_images
    
    # Показать новые версии
    show_updated_versions
    
    # Финальные инструкции
    final_instructions
    
    log "Обновление завершено успешно!"
}

# Запуск
main "$@"
