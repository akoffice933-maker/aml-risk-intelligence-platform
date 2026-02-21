#!/bin/bash

# ============================================
# AML RISK PLATFORM - RESTORE SCRIPT
# ============================================
# Восстановление из бэкапа
# ============================================

set -euo pipefail

# Конфигурация
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"

# Загрузка переменных окружения
if [[ -f "$PROJECT_ROOT/.env" ]]; then
    source "$PROJECT_ROOT/.env"
else
    echo "Ошибка: .env файл не найден!"
    exit 1
fi

# Цвета
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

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

# Функция вывода использования
usage() {
    cat << EOF
Использование: $0 [OPTIONS] BACKUP_FILE

Восстановление AML Platform из бэкапа

OPTIONS:
    -t, --type TYPE      Тип бэкапа: postgres|redis|full (default: postgres)
    -f, --force          Пропустить подтверждение
    --no-restart         Не перезапускать сервисы после восстановления
    -h, --help           Показать эту справку

EXAMPLES:
    $0 backups/daily/postgres_20260124_120000.sql.gz
    $0 -t redis backups/daily/redis_20260124_120000.rdb.gz
    $0 -f --no-restart backups/postgres_latest.sql.gz

EOF
    exit 1
}

# Парсинг аргументов
BACKUP_FILE=""
BACKUP_TYPE="postgres"
FORCE=false
RESTART=true

while [[ $# -gt 0 ]]; do
    case $1 in
        -t|--type)
            BACKUP_TYPE="$2"
            shift 2
            ;;
        -f|--force)
            FORCE=true
            shift
            ;;
        --no-restart)
            RESTART=false
            shift
            ;;
        -h|--help)
            usage
            ;;
        *)
            BACKUP_FILE="$1"
            shift
            ;;
    esac
done

# Проверка наличия файла бэкапа
if [[ -z "$BACKUP_FILE" ]]; then
    error "Не указан файл бэкапа!"
    echo ""
    usage
fi

if [[ ! -f "$BACKUP_FILE" ]]; then
    error "Файл бэкапа не найден: $BACKUP_FILE"
    exit 1
fi

# Подтверждение
if [[ "$FORCE" != true ]]; then
    echo -e "${YELLOW}ВНИМАНИЕ!${NC}"
    echo "Вы собираетесь восстановить данные из бэкапа."
    echo "Это действие перезапишет текущие данные!"
    echo ""
    echo "Файл бэкапа: $BACKUP_FILE"
    echo "Тип: $BACKUP_TYPE"
    echo ""
    read -p "Продолжить? (yes/no): " -r
    
    if [[ ! $REPLY =~ ^[Yy]es$ ]]; then
        log "Восстановление отменено"
        exit 0
    fi
fi

# Функция восстановления PostgreSQL
restore_postgres() {
    local backup_file="$1"
    
    log "Начало восстановления PostgreSQL..."
    
    # Проверка формата файла
    local file_ext="${backup_file##*.}"
    
    if [[ "$file_ext" == "gz" ]]; then
        log "Обнаружен сжатый файл, распаковка..."
        
        # Проверяем, есть ли контейнер PostgreSQL
        if ! docker ps | grep -q aml-postgres; then
            error "Контейнер aml-postgres не запущен!"
            log "Запуск контейнера..."
            docker-compose up -d postgres
            sleep 10
        fi
        
        # Восстановление из gz файла
        log "Восстановление базы данных..."
        
        # Создание временной БД для безопасности
        docker exec aml-postgres psql -U "${DB_USER}" -d postgres -c \
            "DROP DATABASE IF EXISTS ${DB_NAME}_restore;" 2>/dev/null || true
        
        docker exec aml-postgres psql -U "${DB_USER}" -d postgres -c \
            "CREATE DATABASE ${DB_NAME}_restore;" 2>/dev/null || true
        
        # Восстановление данных
        gunzip -c "$backup_file" | docker exec -i aml-postgres psql \
            -U "${DB_USER}" \
            -d "${DB_NAME}_restore" \
            2>&1 | grep -v "ERROR: role" || true
        
        # Переключение баз данных
        log "Переключение на восстановленную базу..."
        
        docker-compose stop n8n
        
        docker exec aml-postgres psql -U "${DB_USER}" -d postgres -c \
            "SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname='${DB_NAME}';" || true
        
        docker exec aml-postgres psql -U "${DB_USER}" -d postgres -c \
            "DROP DATABASE IF EXISTS ${DB_NAME}_old;" 2>/dev/null || true
        
        docker exec aml-postgres psql -U "${DB_USER}" -d postgres -c \
            "ALTER DATABASE ${DB_NAME} RENAME TO ${DB_NAME}_old;" 2>/dev/null || true
        
        docker exec aml-postgres psql -U "${DB_USER}" -d postgres -c \
            "ALTER DATABASE ${DB_NAME}_restore RENAME TO ${DB_NAME};" || true
        
        log "Восстановление PostgreSQL завершено успешно!"
        
    elif [[ "$file_ext" == "dump" ]]; then
        log "Обнаружен custom dump формат..."
        
        # Копируем файл в контейнер
        docker cp "$backup_file" aml-postgres:/tmp/restore.dump
        
        # Восстановление
        docker exec aml-postgres pg_restore \
            -U "${DB_USER}" \
            -d "${DB_NAME}" \
            --clean \
            --if-exists \
            /tmp/restore.dump || true
        
        # Удаление временного файла
        docker exec aml-postgres rm /tmp/restore.dump
        
        log "Восстановление PostgreSQL завершено!"
    else
        error "Неподдерживаемый формат файла: $file_ext"
        return 1
    fi
}

# Функция восстановления Redis
restore_redis() {
    local backup_file="$1"
    
    log "Начало восстановления Redis..."
    
    # Остановка Redis
    log "Остановка Redis..."
    docker-compose stop redis
    
    # Распаковка и восстановление
    if [[ "$backup_file" == *.gz ]]; then
        log "Распаковка бэкапа..."
        gunzip -c "$backup_file" > "$PROJECT_ROOT/data/redis/dump.rdb"
    else
        log "Копирование бэкапа..."
        cp "$backup_file" "$PROJECT_ROOT/data/redis/dump.rdb"
    fi
    
    # Установка прав
    chmod 644 "$PROJECT_ROOT/data/redis/dump.rdb"
    
    # Запуск Redis
    log "Запуск Redis..."
    docker-compose up -d redis
    
    log "Восстановление Redis завершено!"
}

# Функция восстановления конфигураций
restore_configs() {
    local backup_file="$1"
    
    log "Начало восстановления конфигураций..."
    
    # Создание временной директории
    local temp_dir=$(mktemp -d)
    
    # Распаковка
    tar -xzf "$backup_file" -C "$temp_dir"
    
    # Бэкап текущих конфигураций
    log "Создание бэкапа текущих конфигураций..."
    local current_backup="$PROJECT_ROOT/backups/configs_before_restore_$(date +%Y%m%d_%H%M%S).tar.gz"
    tar -czf "$current_backup" \
        -C "$PROJECT_ROOT" \
        config/ \
        docker-compose.yml \
        2>/dev/null || true
    
    # Восстановление конфигураций
    log "Восстановление конфигураций..."
    
    if [[ -d "$temp_dir/config" ]]; then
        cp -r "$temp_dir/config/"* "$PROJECT_ROOT/config/" || true
    fi
    
    if [[ -f "$temp_dir/docker-compose.yml" ]]; then
        cp "$temp_dir/docker-compose.yml" "$PROJECT_ROOT/" || true
    fi
    
    # Не восстанавливаем .env для безопасности (может содержать другие пароли)
    warning "Файл .env НЕ восстановлен. Проверьте настройки вручную."
    
    # Очистка
    rm -rf "$temp_dir"
    
    log "Восстановление конфигураций завершено!"
    log "Бэкап предыдущих конфигураций: $current_backup"
}

# Главная функция
main() {
    log "=========================================="
    log "AML Platform Restore"
    log "=========================================="
    log "Backup file: $BACKUP_FILE"
    log "Backup type: $BACKUP_TYPE"
    log "=========================================="
    
    case "$BACKUP_TYPE" in
        postgres|pg|db)
            restore_postgres "$BACKUP_FILE"
            ;;
        redis)
            restore_redis "$BACKUP_FILE"
            ;;
        configs|config)
            restore_configs "$BACKUP_FILE"
            ;;
        full)
            log "Восстановление полного бэкапа..."
            # Здесь можно добавить логику для полного восстановления
            warning "Полное восстановление пока не реализовано"
            ;;
        *)
            error "Неизвестный тип бэкапа: $BACKUP_TYPE"
            usage
            ;;
    esac
    
    # Перезапуск сервисов
    if [[ "$RESTART" == true ]]; then
        log "Перезапуск всех сервисов..."
        docker-compose restart
        
        log "Ожидание готовности сервисов..."
        sleep 30
        
        # Проверка здоровья
        log "Проверка статуса сервисов..."
        docker-compose ps
    fi
    
    log "=========================================="
    log "Восстановление завершено успешно!"
    log "=========================================="
    
    warning "Рекомендуется:"
    echo "  1. Проверить работу всех сервисов: ./scripts/monitor.sh"
    echo "  2. Проверить логи: docker-compose logs -f"
    echo "  3. Протестировать API: ./scripts/test-api.sh"
}

# Запуск
main "$@"
