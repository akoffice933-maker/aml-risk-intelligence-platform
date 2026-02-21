#!/bin/bash

# ============================================
# AML RISK PLATFORM - SECRETS GENERATOR
# ============================================
# Генерация всех секретов для production
# ============================================

set -euo pipefail

# Конфигурация
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "$SCRIPT_DIR")"
SECRETS_DIR="$PROJECT_ROOT/secrets"

# Цвета
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
CYAN='\033[0;36m'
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

info() {
    echo -e "${CYAN}[INFO]${NC} $@"
}

# Заголовок
print_header() {
    echo ""
    echo -e "${CYAN}╔════════════════════════════════════════════════════════╗${NC}"
    echo -e "${CYAN}║          AML PLATFORM SECRETS GENERATOR               ║${NC}"
    echo -e "${CYAN}╚════════════════════════════════════════════════════════╝${NC}"
    echo ""
}

# Функция генерации случайного пароля
generate_password() {
    local length="${1:-32}"
    openssl rand -base64 48 | tr -dc 'a-zA-Z0-9' | head -c "$length"
}

# Функция генерации ключа
generate_key() {
    local length="${1:-48}"
    openssl rand -base64 "$length"
}

# Создание структуры secrets
create_secrets_structure() {
    log "Создание структуры директории secrets..."
    
    mkdir -p "$SECRETS_DIR"
    chmod 700 "$SECRETS_DIR"
    
    # Создание .gitignore в secrets
    cat > "$SECRETS_DIR/.gitignore" << 'EOF'
# Ignore all files in secrets directory
*
!.gitignore
!README.md
EOF
    
    # Создание README
    cat > "$SECRETS_DIR/README.md" << 'EOF'
# Secrets Directory

⚠️ **CRITICAL**: This directory contains sensitive credentials!

## Security Guidelines

1. **Never commit secrets to git**
2. **Use strong, unique passwords**
3. **Rotate secrets regularly (every 90 days)**
4. **Backup secrets securely**
5. **Limit access to this directory**

## Files

- `db_password.txt` - PostgreSQL password
- `redis_password.txt` - Redis password
- `n8n_encryption_key.txt` - n8n encryption key
- `grafana_admin_password.txt` - Grafana admin password
- `telegram_bot_token.txt` - Telegram bot token
- `jwt_secret.txt` - JWT secret for API
- `master_key.txt` - Master encryption key

## Permissions

```bash
chmod 700 secrets/
chmod 600 secrets/*.txt
```

## Backup

```bash
tar -czf secrets_backup_$(date +%Y%m%d).tar.gz secrets/
gpg --encrypt --recipient admin@aml-platform.com secrets_backup_*.tar.gz
```
EOF
    
    log "Структура создана"
}

# Генерация всех секретов
generate_all_secrets() {
    log "Генерация секретов..."
    
    # PostgreSQL
    local DB_PASSWORD=$(generate_password 32)
    echo "$DB_PASSWORD" > "$SECRETS_DIR/db_password.txt"
    info "PostgreSQL password: ******"
    
    # Redis
    local REDIS_PASSWORD=$(generate_password 32)
    echo "$REDIS_PASSWORD" > "$SECRETS_DIR/redis_password.txt"
    info "Redis password: ******"
    
    # n8n
    local N8N_PASSWORD=$(generate_password 24)
    echo "$N8N_PASSWORD" > "$SECRETS_DIR/n8n_password.txt"
    
    local N8N_ENCRYPTION_KEY=$(generate_key 48)
    echo "$N8N_ENCRYPTION_KEY" > "$SECRETS_DIR/n8n_encryption_key.txt"
    info "n8n credentials generated"
    
    # Grafana
    local GRAFANA_PASSWORD=$(generate_password 24)
    echo "$GRAFANA_PASSWORD" > "$SECRETS_DIR/grafana_admin_password.txt"
    
    local GRAFANA_SECRET=$(generate_key 32)
    echo "$GRAFANA_SECRET" > "$SECRETS_DIR/grafana_secret_key.txt"
    info "Grafana credentials generated"
    
    # Traefik
    local TRAEFIK_PASSWORD=$(generate_password 24)
    echo "$TRAEFIK_PASSWORD" > "$SECRETS_DIR/traefik_dashboard_password.txt"
    
    # Хеширование для Basic Auth (для Traefik)
    local TRAEFIK_HASH=$(echo "$TRAEFIK_PASSWORD" | openssl passwd -apr1 -stdin)
    echo "admin:$TRAEFIK_HASH" > "$SECRETS_DIR/traefik_users.txt"
    info "Traefik credentials generated"
    
    # JWT Secret
    local JWT_SECRET=$(generate_key 64)
    echo "$JWT_SECRET" > "$SECRETS_DIR/jwt_secret.txt"
    info "JWT secret generated"
    
    # AML Platform Master Key
    local MASTER_KEY=$(generate_key 64)
    echo "$MASTER_KEY" > "$SECRETS_DIR/master_encryption_key.txt"
    info "Master encryption key generated"
    
    # Salt для хеширования
    local AML_SALT=$(generate_key 64)
    echo "$AML_SALT" > "$SECRETS_DIR/aml_secret_salt.txt"
    info "AML salt generated"
    
    # Установка правильных прав
    chmod 600 "$SECRETS_DIR"/*.txt
    chmod 644 "$SECRETS_DIR/README.md"
    
    log "Все секреты сгенерированы"
}

# Создание .env файла
create_env_file() {
    log "Создание .env файла..."
    
    if [[ -f "$PROJECT_ROOT/.env" ]]; then
        warning ".env файл уже существует"
        read -p "Перезаписать? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            info "Пропускаем создание .env"
            return
        fi
        
        # Backup старого .env
        cp "$PROJECT_ROOT/.env" "$PROJECT_ROOT/.env.backup.$(date +%Y%m%d_%H%M%S)"
        log "Создан бэкап старого .env"
    fi
    
    # Чтение секретов
    local DB_PASSWORD=$(cat "$SECRETS_DIR/db_password.txt")
    local REDIS_PASSWORD=$(cat "$SECRETS_DIR/redis_password.txt")
    local N8N_PASSWORD=$(cat "$SECRETS_DIR/n8n_password.txt")
    local N8N_ENCRYPTION_KEY=$(cat "$SECRETS_DIR/n8n_encryption_key.txt")
    local GRAFANA_PASSWORD=$(cat "$SECRETS_DIR/grafana_admin_password.txt")
    local GRAFANA_SECRET=$(cat "$SECRETS_DIR/grafana_secret_key.txt")
    local JWT_SECRET=$(cat "$SECRETS_DIR/jwt_secret.txt")
    local MASTER_KEY=$(cat "$SECRETS_DIR/master_encryption_key.txt")
    local AML_SALT=$(cat "$SECRETS_DIR/aml_secret_salt.txt")
    
    # Создание .env
    cat > "$PROJECT_ROOT/.env" << EOF
# ============================================
# AML RISK PLATFORM - PRODUCTION CONFIGURATION
# ============================================
# Generated: $(date)
# WARNING: Keep this file secure!
# ============================================

# Version
AML_VERSION=3.0.0
DEPLOY_ENV=production
TIMEZONE=Europe/Moscow

# ========== POSTGRESQL ==========
DB_NAME=aml_platform_prod
DB_USER=aml_admin
DB_PASSWORD=$DB_PASSWORD
POSTGRES_PORT=5432

# Performance
POSTGRES_MAX_CONNECTIONS=200
POSTGRES_SHARED_BUFFERS=2GB
POSTGRES_EFFECTIVE_CACHE_SIZE=6GB
POSTGRES_WORK_MEM=16MB
POSTGRES_MAINTENANCE_WORK_MEM=512MB

# ========== REDIS ==========
REDIS_PASSWORD=$REDIS_PASSWORD
REDIS_PORT=6379
REDIS_MAX_MEMORY=1gb
REDIS_MAX_MEMORY_POLICY=allkeys-lru

# ========== n8n ==========
N8N_USER=admin
N8N_PASSWORD=$N8N_PASSWORD
N8N_PORT=5678
N8N_PROTOCOL=http
N8N_HOST=localhost
WEBHOOK_URL=http://localhost:5678
N8N_LOG_LEVEL=info
N8N_EXECUTIONS_DATA_PRUNE_MAX_AGE=168
N8N_EXECUTIONS_DATA_PRUNE_MAX_COUNT=10000

# ========== TRAEFIK ==========
TRAEFIK_LOG_LEVEL=INFO
ACME_EMAIL=admin@example.com
DOMAIN=aml.local

# ========== PROMETHEUS ==========
PROMETHEUS_PORT=9090
PROMETHEUS_RETENTION_TIME=30d
PROMETHEUS_RETENTION_SIZE=10GB

# ========== GRAFANA ==========
GRAFANA_PORT=3000
GRAFANA_ADMIN_USER=admin
GRAFANA_ADMIN_PASSWORD=$GRAFANA_PASSWORD
GRAFANA_SECRET_KEY=$GRAFANA_SECRET
GRAFANA_DOMAIN=grafana.aml.local

# ========== ALERTMANAGER ==========
ALERTMANAGER_PORT=9093

# ========== SECURITY ==========
ENCRYPTION_KEY=$N8N_ENCRYPTION_KEY
AML_SECRET_SALT=$AML_SALT
JWT_SECRET=$JWT_SECRET
MASTER_ENCRYPTION_KEY=$MASTER_KEY

# ========== OPTIONAL SERVICES ==========
PGADMIN_EMAIL=admin@aml.local
PGADMIN_PASSWORD=$(generate_password 24)
PGADMIN_PORT=5050

RC_USER=admin
RC_PASSWORD=$(generate_password 24)
RC_PORT=8081

# ========== EXTERNAL APIS ==========
# Uncomment and fill when available
# ARKHAM_API_KEY=
# NANSEN_API_KEY=
# CHAINABUSE_API_KEY=
# COVALENT_API_KEY=

# ========== TELEGRAM ==========
# TELEGRAM_BOT_TOKEN=
# TELEGRAM_ALERTS_CHAT_ID=

# ========== EMAIL ==========
# SMTP_ENABLED=false
# SMTP_HOST=smtp.gmail.com
# SMTP_PORT=587
# SMTP_USER=
# SMTP_PASSWORD=

# ========== AML CONFIGURATION ==========
RISK_THRESHOLD_LOW=30
RISK_THRESHOLD_MEDIUM=60
RISK_THRESHOLD_HIGH=80
DAILY_TRANSACTION_LIMIT=50
HOURLY_TRANSACTION_LIMIT=10
AMOUNT_THRESHOLD_HIGH_RISK=10000
BLACKLIST_UPDATE_INTERVAL=3600
WORM_TABLE_ENABLED=true
WORM_RETENTION_DAYS=2555

# ========== DOCKER ==========
DOCKER_NETWORK_SUBNET=172.20.0.0/16
HEALTH_CHECK_INTERVAL=30s
HEALTH_CHECK_TIMEOUT=10s
HEALTH_CHECK_RETRIES=3
RESTART_POLICY=unless-stopped
EOF

    chmod 600 "$PROJECT_ROOT/.env"
    log ".env файл создан"
}

# Создание credentials файла для пользователя
create_credentials_file() {
    log "Создание файла учетных данных..."
    
    local N8N_PASSWORD=$(cat "$SECRETS_DIR/n8n_password.txt")
    local GRAFANA_PASSWORD=$(cat "$SECRETS_DIR/grafana_admin_password.txt")
    local DB_PASSWORD=$(cat "$SECRETS_DIR/db_password.txt")
    local REDIS_PASSWORD=$(cat "$SECRETS_DIR/redis_password.txt")
    
    cat > "$PROJECT_ROOT/CREDENTIALS.txt" << EOF
╔════════════════════════════════════════════════════════╗
║        AML RISK PLATFORM - CREDENTIALS                 ║
╚════════════════════════════════════════════════════════╝

Generated: $(date)

⚠️  IMPORTANT: Store this file securely and delete after copying!

════════════════════════════════════════════════════════

n8n Dashboard:
  URL: http://localhost:5678
  Username: admin
  Password: $N8N_PASSWORD

════════════════════════════════════════════════════════

Grafana:
  URL: http://localhost:3000
  Username: admin
  Password: $GRAFANA_PASSWORD

════════════════════════════════════════════════════════

PostgreSQL:
  Host: localhost:5432
  Database: aml_platform_prod
  Username: aml_admin
  Password: $DB_PASSWORD

════════════════════════════════════════════════════════

Redis:
  Host: localhost:6379
  Password: $REDIS_PASSWORD

════════════════════════════════════════════════════════

Prometheus:
  URL: http://localhost:9090
  (No authentication)

════════════════════════════════════════════════════════

Alertmanager:
  URL: http://localhost:9093
  (No authentication)

════════════════════════════════════════════════════════

SECURITY REMINDERS:

1. Change default passwords for production
2. Store credentials in password manager
3. Enable 2FA where possible
4. Restrict network access
5. Regular security audits
6. Delete this file after setup

════════════════════════════════════════════════════════
EOF

    chmod 600 "$PROJECT_ROOT/CREDENTIALS.txt"
    log "Файл учетных данных создан: CREDENTIALS.txt"
}

# Проверка секретов
verify_secrets() {
    log "Проверка сгенерированных секретов..."
    
    local all_ok=true
    local required_files=(
        "db_password.txt"
        "redis_password.txt"
        "n8n_password.txt"
        "n8n_encryption_key.txt"
        "grafana_admin_password.txt"
        "grafana_secret_key.txt"
        "jwt_secret.txt"
        "master_encryption_key.txt"
        "aml_secret_salt.txt"
    )
    
    for file in "${required_files[@]}"; do
        if [[ -f "$SECRETS_DIR/$file" ]]; then
            local size=$(stat -f%z "$SECRETS_DIR/$file" 2>/dev/null || stat -c%s "$SECRETS_DIR/$file")
            if [[ $size -gt 10 ]]; then
                info "✓ $file"
            else
                error "✗ $file (too small)"
                all_ok=false
            fi
        else
            error "✗ $file (missing)"
            all_ok=false
        fi
    done
    
    if [[ "$all_ok" == true ]]; then
        log "Все секреты в порядке"
        return 0
    else
        error "Некоторые секреты отсутствуют или повреждены"
        return 1
    fi
}

# Ротация секретов
rotate_secrets() {
    warning "Ротация секретов..."
    
    # Backup текущих секретов
    local backup_file="$PROJECT_ROOT/backups/secrets_backup_$(date +%Y%m%d_%H%M%S).tar.gz"
    mkdir -p "$PROJECT_ROOT/backups"
    
    tar -czf "$backup_file" -C "$PROJECT_ROOT" secrets/ .env
    log "Бэкап создан: $backup_file"
    
    # Генерация новых секретов
    generate_all_secrets
    create_env_file
    
    warning "Секреты обновлены. Необходимо перезапустить все сервисы!"
    echo "  docker-compose down"
    echo "  docker-compose up -d"
}

# Главная функция
main() {
    print_header
    
    cd "$PROJECT_ROOT"
    
    # Проверка аргументов
    case "${1:-}" in
        --rotate)
            rotate_secrets
            ;;
        --verify)
            verify_secrets
            ;;
        --help|-h)
            cat << EOF
Usage: $0 [OPTIONS]

Generate all secrets for AML Platform

OPTIONS:
    (none)          Generate new secrets
    --rotate        Rotate existing secrets (with backup)
    --verify        Verify existing secrets
    -h, --help      Show this help

EXAMPLES:
    $0              # Generate new secrets
    $0 --rotate     # Rotate secrets
    $0 --verify     # Verify secrets

EOF
            exit 0
            ;;
        *)
            # Обычная генерация
            create_secrets_structure
            generate_all_secrets
            create_env_file
            create_credentials_file
            verify_secrets
            
            echo ""
            echo -e "${GREEN}╔════════════════════════════════════════════════════════╗${NC}"
            echo -e "${GREEN}║              SECRETS GENERATED SUCCESSFULLY            ║${NC}"
            echo -e "${GREEN}╚════════════════════════════════════════════════════════╝${NC}"
            echo ""
            
            echo "Следующие шаги:"
            echo "1. Проверьте CREDENTIALS.txt"
            echo "2. Сохраните пароли в безопасное место"
            echo "3. Удалите CREDENTIALS.txt после копирования"
            echo "4. Настройте .env для production (SSL, домен, API ключи)"
            echo "5. Запустите платформу: docker-compose up -d"
            echo ""
            
            warning "ВАЖНО: Файлы в директории secrets/ НЕ должны попадать в git!"
            ;;
    esac
}

# Запуск
main "$@"
