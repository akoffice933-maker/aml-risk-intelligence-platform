#!/bin/bash

# ============================================
# AML RISK PLATFORM - BACKUP SCRIPT
# ============================================
# Автоматический бэкап PostgreSQL и конфигураций
# ============================================

set -euo pipefail

# Конфигурация
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
DATE=$(date +%Y-%m-%d)

# Загрузка переменных окружения
if [[ -f "$PROJECT_ROOT/.env" ]]; then
    source "$PROJECT_ROOT/.env"
else
    echo "Ошибка: .env файл не найден!"
    exit 1
fi

# Директории бэкапов
BACKUP_ROOT="$PROJECT_ROOT/backups"
DAILY_DIR="$BACKUP_ROOT/daily"
WEEKLY_DIR="$BACKUP_ROOT/weekly"
MONTHLY_DIR="$BACKUP_ROOT/monthly"

# Создание директорий
mkdir -p "$DAILY_DIR" "$WEEKLY_DIR" "$MONTHLY_DIR"

# Цвета
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log() {
    echo -e "${GREEN}[$(date '+%Y-%m-%d %H:%M:%S')]${NC} $@"
}

error() {
    echo -e "${RED}[ERROR]${NC} $@"
}

# Функция бэкапа PostgreSQL
backup_postgres() {
    log "Создание бэкапа PostgreSQL..."
    
    local backup_file="$DAILY_DIR/postgres_${TIMESTAMP}.sql.gz"
    
    # Выполнение pg_dump через Docker
    docker exec aml-postgres pg_dump \
        -U "${DB_USER}" \
        -d "${DB_NAME}" \
        --format=custom \
        --compress=9 \
        --file=/backups/postgres_${TIMESTAMP}.dump \
        2>&1 | grep -v "WARNING: password" || true
    
    # Создание SQL дампа для читаемости
    docker exec aml-postgres pg_dump \
        -U "${DB_USER}" \
        -d "${DB_NAME}" \
        --format=plain \
        2>&1 | gzip > "$backup_file"
    
    local size=$(du -h "$backup_file" | cut -f1)
    log "PostgreSQL бэкап создан: $backup_file ($size)"
    
    # Проверка целостности
    if gzip -t "$backup_file" 2>/dev/null; then
        log "Проверка целостности: OK"
    else
        error "Проверка целостности: FAILED"
        return 1
    fi
}

# Функция бэкапа Redis
backup_redis() {
    log "Создание бэкапа Redis..."
    
    # Форсируем сохранение Redis
    docker exec aml-redis redis-cli -a "${REDIS_PASSWORD}" SAVE 2>&1 | grep -v "Warning" || true
    
    # Копируем RDB файл
    local backup_file="$DAILY_DIR/redis_${TIMESTAMP}.rdb.gz"
    docker exec aml-redis cat /data/dump.rdb | gzip > "$backup_file"
    
    local size=$(du -h "$backup_file" | cut -f1)
    log "Redis бэкап создан: $backup_file ($size)"
}

# Функция бэкапа n8n workflows
backup_n8n_workflows() {
    log "Создание бэкапа n8n workflows..."
    
    local backup_file="$DAILY_DIR/n8n_workflows_${TIMESTAMP}.tar.gz"
    
    if [[ -d "$PROJECT_ROOT/data/n8n" ]]; then
        tar -czf "$backup_file" \
            -C "$PROJECT_ROOT" \
            data/n8n/.n8n/workflows \
            data/n8n/.n8n/credentials.json \
            2>/dev/null || true
        
        local size=$(du -h "$backup_file" | cut -f1)
        log "n8n workflows бэкап создан: $backup_file ($size)"
    else
        log "n8n data директория не найдена, пропускаем"
    fi
}

# Функция бэкапа конфигураций
backup_configs() {
    log "Создание бэкапа конфигураций..."
    
    local backup_file="$DAILY_DIR/configs_${TIMESTAMP}.tar.gz"
    
    tar -czf "$backup_file" \
        -C "$PROJECT_ROOT" \
        config/ \
        docker-compose.yml \
        .env \
        2>/dev/null || true
    
    local size=$(du -h "$backup_file" | cut -f1)
    log "Конфигурации сохранены: $backup_file ($size)"
}

# Функция бэкапа секретов
backup_secrets() {
    log "Создание бэкапа секретов..."
    
    local backup_file="$DAILY_DIR/secrets_${TIMESTAMP}.tar.gz.enc"
    
    # Создание зашифрованного архива секретов
    if [[ -d "$PROJECT_ROOT/secrets" ]]; then
        tar -czf - -C "$PROJECT_ROOT" secrets/ | \
            openssl enc -aes-256-cbc -salt -pbkdf2 -iter 100000 \
            -pass pass:"${ENCRYPTION_KEY}" > "$backup_file"
        
        chmod 600 "$backup_file"
        log "Секреты сохранены (зашифрованы): $backup_file"
    fi
}

# Ротация бэкапов
rotate_backups() {
    log "Ротация бэкапов..."
    
    local day_of_week=$(date +%u)
    local day_of_month=$(date +%d)
    
    # Еженедельный бэкап (по воскресеньям)
    if [[ "$day_of_week" == "7" ]]; then
        log "Создание еженедельного бэкапа..."
        cp "$DAILY_DIR"/postgres_${TIMESTAMP}.sql.gz "$WEEKLY_DIR/" 2>/dev/null || true
        cp "$DAILY_DIR"/redis_${TIMESTAMP}.rdb.gz "$WEEKLY_DIR/" 2>/dev/null || true
    fi
    
    # Ежемесячный бэкап (1-го числа)
    if [[ "$day_of_month" == "01" ]]; then
        log "Создание ежемесячного бэкапа..."
        cp "$DAILY_DIR"/postgres_${TIMESTAMP}.sql.gz "$MONTHLY_DIR/" 2>/dev/null || true
        cp "$DAILY_DIR"/redis_${TIMESTAMP}.rdb.gz "$MONTHLY_DIR/" 2>/dev/null || true
    fi
    
    # Удаление старых дневных бэкапов (старше 7 дней)
    find "$DAILY_DIR" -name "*.sql.gz" -mtime +7 -delete 2>/dev/null || true
    find "$DAILY_DIR" -name "*.rdb.gz" -mtime +7 -delete 2>/dev/null || true
    find "$DAILY_DIR" -name "*.tar.gz" -mtime +7 -delete 2>/dev/null || true
    
    # Удаление старых еженедельных бэкапов (старше 28 дней)
    find "$WEEKLY_DIR" -name "*.sql.gz" -mtime +28 -delete 2>/dev/null || true
    find "$WEEKLY_DIR" -name "*.rdb.gz" -mtime +28 -delete 2>/dev/null || true
    
    # Удаление старых ежемесячных бэкапов (старше 365 дней)
    find "$MONTHLY_DIR" -name "*.sql.gz" -mtime +365 -delete 2>/dev/null || true
    find "$MONTHLY_DIR" -name "*.rdb.gz" -mtime +365 -delete 2>/dev/null || true
    
    log "Ротация бэкапов завершена"
}

# Отправка уведомления
send_notification() {
    local status="$1"
    local message="$2"
    
    if [[ -n "${TELEGRAM_BOT_TOKEN:-}" ]] && [[ -n "${TELEGRAM_ALERTS_CHAT_ID:-}" ]]; then
        local emoji="✅"
        [[ "$status" == "error" ]] && emoji="❌"
        
        curl -s -X POST "https://api.telegram.org/bot${TELEGRAM_BOT_TOKEN}/sendMessage" \
            -d chat_id="${TELEGRAM_ALERTS_CHAT_ID}" \
            -d text="${emoji} AML Platform Backup: ${message}" \
            > /dev/null 2>&1 || true
    fi
}

# Проверка статуса бэкапа
verify_backups() {
    log "Проверка созданных бэкапов..."
    
    local latest_pg=$(ls -t "$DAILY_DIR"/postgres_*.sql.gz 2>/dev/null | head -1)
    local latest_redis=$(ls -t "$DAILY_DIR"/redis_*.rdb.gz 2>/dev/null | head -1)
    
    local all_ok=true
    
    if [[ -f "$latest_pg" ]]; then
        local pg_size=$(stat -f%z "$latest_pg" 2>/dev/null || stat -c%s "$latest_pg" 2>/dev/null)
        if [[ $pg_size -gt 1024 ]]; then
            log "PostgreSQL бэкап: OK ($(du -h "$latest_pg" | cut -f1))"
        else
            error "PostgreSQL бэкап слишком маленький!"
            all_ok=false
        fi
    else
        error "PostgreSQL бэкап не найден!"
        all_ok=false
    fi
    
    if [[ -f "$latest_redis" ]]; then
        log "Redis бэкап: OK ($(du -h "$latest_redis" | cut -f1))"
    else
        error "Redis бэкап не найден!"
        all_ok=false
    fi
    
    if [[ "$all_ok" == true ]]; then
        log "Все бэкапы созданы успешно!"
        return 0
    else
        error "Некоторые бэкапы не созданы!"
        return 1
    fi
}

# Главная функция
main() {
    log "==========================================  "
    log "AML Platform Backup Started"
    log "=========================================="
    
    local start_time=$(date +%s)
    
    # Выполнение бэкапов
    backup_postgres || error "Ошибка при бэкапе PostgreSQL"
    backup_redis || error "Ошибка при бэкапе Redis"
    backup_n8n_workflows || error "Ошибка при бэкапе n8n"
    backup_configs || error "Ошибка при бэкапе конфигураций"
    backup_secrets || error "Ошибка при бэкапе секретов"
    
    # Ротация
    rotate_backups
    
    # Проверка
    if verify_backups; then
        send_notification "success" "Бэкап завершен успешно"
    else
        send_notification "error" "Бэкап завершен с ошибками"
    fi
    
    local end_time=$(date +%s)
    local duration=$((end_time - start_time))
    
    log "=========================================="
    log "Backup Completed in ${duration} seconds"
    log "=========================================="
    
    # Вывод статистики
    log "Статистика бэкапов:"
    log "  Daily backups:   $(ls -1 "$DAILY_DIR" | wc -l) файлов"
    log "  Weekly backups:  $(ls -1 "$WEEKLY_DIR" | wc -l) файлов"
    log "  Monthly backups: $(ls -1 "$MONTHLY_DIR" | wc -l) файлов"
    
    local total_size=$(du -sh "$BACKUP_ROOT" | cut -f1)
    log "  Total size: $total_size"
}

# Запуск
main "$@"
