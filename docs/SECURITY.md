# 🔒 AML Platform - Security Guide

## Overview

Этот документ описывает меры безопасности, реализованные в AML Risk Platform, и best practices для production развертывания.

## Security Architecture

### Defense in Depth

Платформа использует многоуровневую защиту:

```
┌─────────────────────────────────────────┐
│  Layer 1: Network (Firewall, Traefik)  │
│  - Rate limiting                         │
│  - SSL/TLS encryption                    │
│  - IP whitelisting                       │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Layer 2: Application (n8n, API)        │
│  - Authentication                        │
│  - Input validation                      │
│  - CSRF protection                       │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Layer 3: Data (PostgreSQL, Redis)      │
│  - Encryption at rest                    │
│  - Access control                        │
│  - WORM logging                          │
└─────────────────────────────────────────┘
           ↓
┌─────────────────────────────────────────┐
│  Layer 4: Infrastructure (Docker)        │
│  - Container isolation                   │
│  - Secrets management                    │
│  - Minimal attack surface                │
└─────────────────────────────────────────┘
```

## Authentication & Authorization

### Basic Authentication

n8n использует Basic Auth для всех API эндпоинтов:

```bash
# Header format
Authorization: Basic <base64(username:password)>
```

### Strong Password Policy

Требования к паролям:
- Минимум 16 символов
- Смесь букв, цифр и спецсимволов
- Не должен содержать очевидные паттерны
- Ротация каждые 90 дней

Генерация паролей:
```bash
# Генерация сильного пароля
openssl rand -base64 32 | tr -dc 'a-zA-Z0-9!@#$%^&*' | head -c 24
```

### API Keys

Для программного доступа используйте API ключи:

```bash
# Генерация API ключа
API_KEY=$(openssl rand -hex 32)
echo "API_KEY=$API_KEY" >> .env
```

## Secrets Management

### Docker Secrets

Production использует Docker Secrets для хранения чувствительных данных:

```yaml
# docker-compose.yml
secrets:
  db_password:
    file: ./secrets/db_password.txt
  redis_password:
    file: ./secrets/redis_password.txt
  
services:
  postgres:
    secrets:
      - db_password
    environment:
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
```

### Генерация секретов

```bash
# Использование скрипта
./scripts/generate-secrets.sh

# Ручная генерация
openssl rand -base64 48 > secrets/db_password.txt
chmod 600 secrets/db_password.txt
```

### Ротация секретов

```bash
# Регулярная ротация (каждые 90 дней)
./scripts/generate-secrets.sh --rotate

# Перезапуск с новыми секретами
docker-compose down
docker-compose up -d
```

## Network Security

### Firewall Configuration

```bash
# Только необходимые порты
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP (redirect)
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
```

### SSL/TLS

Production обязательно использует HTTPS:

```yaml
# Traefik автоматически получает сертификат
certificatesResolvers:
  letsencrypt:
    acme:
      email: admin@yourdomain.com
      storage: /letsencrypt/acme.json
      keyType: EC384  # Более безопасный
      httpChallenge:
        entryPoint: web
```

### Rate Limiting

Защита от DDoS и brute-force:

```yaml
# Traefik middleware
middlewares:
  rate-limit:
    rateLimit:
      average: 100      # requests per period
      period: 1m
      burst: 200
```

### Security Headers

Все responses содержат security headers:

```
Strict-Transport-Security: max-age=31536000; includeSubDomains; preload
X-Frame-Options: DENY
X-Content-Type-Options: nosniff
X-XSS-Protection: 1; mode=block
Content-Security-Policy: default-src 'self'
```

## Data Security

### Encryption at Rest

PostgreSQL данные могут быть зашифрованы:

```bash
# Включение encryption
# В postgresql.conf
ssl = on
ssl_cert_file = '/var/lib/postgresql/server.crt'
ssl_key_file = '/var/lib/postgresql/server.key'
```

### Encryption in Transit

Все подключения между сервисами используют TLS:

```yaml
# n8n to PostgreSQL
DB_POSTGRESDB_SSL_ENABLED: true
DB_POSTGRESDB_SSL_REJECT_UNAUTHORIZED: false
```

### WORM Logging

Транзакции хранятся в неизменяемом формате:

```sql
-- Защита от изменения
CREATE OR REPLACE FUNCTION prevent_modification()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'UPDATE' AND OLD.is_deleted = FALSE THEN
        RAISE EXCEPTION 'WORM Violation: Cannot modify transaction log';
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;
```

### Data Backup

Регулярные зашифрованные бэкапы:

```bash
# Бэкап с шифрованием
./scripts/backup.sh | gpg --encrypt --recipient admin@aml-platform.com > backup.gpg

# Восстановление
gpg --decrypt backup.gpg | ./scripts/restore.sh
```

## Container Security

### Minimal Images

Используем alpine images для минимальной attack surface:

```yaml
postgres:
  image: postgres:17.2-alpine

redis:
  image: redis:7.4-alpine
```

### Non-root User

Контейнеры запускаются от non-root:

```dockerfile
# В Dockerfile
USER 1000:1000
```

### Resource Limits

Защита от resource exhaustion:

```yaml
services:
  n8n:
    deploy:
      resources:
        limits:
          cpus: '2'
          memory: 2G
        reservations:
          cpus: '1'
          memory: 1G
```

### Security Scanning

Регулярное сканирование образов:

```bash
# Сканирование Trivy
trivy image postgres:17.2-alpine

# Сканирование Clair
docker run --rm -v /var/run/docker.sock:/var/run/docker.sock \
  arminc/clair-scanner --ip localhost postgres:17.2-alpine
```

## Application Security

### Input Validation

Все входные данные валидируются:

```javascript
// Валидация адреса Ethereum
const isValidAddress = (address) => {
  return /^0x[a-fA-F0-9]{40}$/.test(address);
};

// Валидация суммы
const isValidAmount = (amount) => {
  return typeof amount === 'number' && amount > 0 && amount < 1000000000;
};
```

### SQL Injection Prevention

Использование параметризованных запросов:

```sql
-- Безопасно (параметры)
SELECT * FROM aml.wallets WHERE address = $1

-- Небезопасно (конкатенация)
-- SELECT * FROM aml.wallets WHERE address = '" + address + "'"
```

### XSS Protection

Санитизация вывода:

```javascript
// Экранирование HTML
const escapeHtml = (str) => {
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;');
};
```

### CSRF Protection

n8n включает CSRF защиту по умолчанию.

## Monitoring & Alerting

### Security Monitoring

Мониторинг подозрительной активности:

```yaml
# Prometheus alert
- alert: SuspiciousActivity
  expr: rate(http_requests_total{code="401"}[5m]) > 10
  annotations:
    summary: "High rate of failed authentication attempts"
```

### Intrusion Detection

Настройка fail2ban:

```ini
# /etc/fail2ban/jail.local
[sshd]
enabled = true
maxretry = 3
bantime = 3600

[nginx-http-auth]
enabled = true
maxretry = 5
bantime = 7200
```

### Audit Logging

Все действия логируются:

```sql
-- Audit log
INSERT INTO aml.audit_log (
  event_type,
  action,
  user_id,
  user_ip,
  details,
  status
) VALUES (
  'API_CALL',
  'AML_CHECK',
  $1, $2, $3, 'SUCCESS'
);
```

## Compliance

### GDPR

- Право на удаление (soft delete)
- Право на экспорт данных
- Псевдонимизация PII

### PCI DSS

Если обрабатываете платежные карты:
- Network segmentation
- Encryption at rest and in transit
- Regular security audits
- Access control

### AML/KYC

- WORM logging (7 лет)
- Audit trail
- Suspicious activity reporting
- Regular compliance checks

## Incident Response

### Security Breach Protocol

1. **Detect**: Мониторинг алертов
2. **Contain**: Изоляция скомпрометированных систем
3. **Eradicate**: Удаление угрозы
4. **Recover**: Восстановление из бэкапа
5. **Lessons**: Post-mortem анализ

### Emergency Contacts

```bash
# В случае инцидента
SECURITY_EMAIL=security@aml-platform.com
ONCALL_PHONE=+1-xxx-xxx-xxxx
TELEGRAM=@aml_security_team
```

### Backup Recovery

```bash
# Быстрое восстановление
./scripts/restore.sh backups/latest.sql.gz

# Проверка целостности
./scripts/verify-integrity.sh
```

## Security Checklist

### Pre-deployment

- [ ] Все пароли изменены
- [ ] SSL сертификаты настроены
- [ ] Firewall настроен
- [ ] Secrets не в git
- [ ] Бэкапы настроены
- [ ] Мониторинг работает
- [ ] fail2ban включен

### Post-deployment

- [ ] Сканирование уязвимостей
- [ ] Penetration testing
- [ ] Security audit
- [ ] Compliance check
- [ ] Documentation updated

### Regular Maintenance

- [ ] Ротация паролей (90 дней)
- [ ] Обновление образов (monthly)
- [ ] Проверка логов (daily)
- [ ] Тест восстановления (quarterly)
- [ ] Security training (annually)

## Best Practices

1. **Principle of Least Privilege**: Минимальные необходимые права
2. **Defense in Depth**: Многоуровневая защита
3. **Fail Secure**: При ошибке блокировать, а не разрешать
4. **Audit Everything**: Логировать все действия
5. **Regular Updates**: Своевременные обновления
6. **Security by Design**: Безопасность с самого начала
7. **Encrypt Sensitive Data**: Шифрование PII
8. **Zero Trust**: Не доверять по умолчанию
9. **Monitoring**: Постоянный мониторинг
10. **Training**: Обучение команды

## Resources

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [CIS Docker Benchmark](https://www.cisecurity.org/benchmark/docker)
- [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework)
- [Docker Security Best Practices](https://docs.docker.com/engine/security/)

## Contact

Security вопросы:
- **Email**: security@aml-platform.com
- **PGP Key**: [public key]
- **Bug Bounty**: https://bugcrowd.com/aml-platform
