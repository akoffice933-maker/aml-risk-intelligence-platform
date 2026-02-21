# 🎯 AML Platform - Следующие шаги после установки

## ✅ Что уже сделано

Если вы здесь, значит:
- ✅ AML Platform развернута
- ✅ Все сервисы запущены и работают
- ✅ API ключи настроены
- ✅ n8n workflows импортированы

**Поздравляем! Основная работа выполнена.**

---

## 🚀 Что делать дальше?

### 1. Интеграция с вашим P2P ботом

Самое важное - начать отправлять реальные транзакции на проверку.

#### Пример интеграции (Python):

```python
import requests

def check_transaction(tx_id, wallet, amount, currency):
    """
    Отправка транзакции на AML проверку
    """
    url = "http://localhost:5678/webhook/aml-check"  # или ваш production URL
    
    payload = {
        "transaction_id": tx_id,
        "wallet_address": wallet,
        "amount": amount,
        "currency": currency,
        "network": "ethereum",
        "timestamp": datetime.utcnow().isoformat() + "Z"
    }
    
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        result = response.json()
        
        # Обработка решения
        if result['decision'] == 'BLOCK':
            # Блокировать транзакцию
            return False, result['explanation']
        elif result['decision'] == 'MANUAL_REVIEW':
            # Отправить на ручную проверку
            notify_compliance_team(result)
            return False, "Требуется ручная проверка"
        else:
            # Одобрить транзакцию
            return True, "Одобрено"
            
    except Exception as e:
        # Обработка ошибок
        logger.error(f"AML check failed: {e}")
        # Fail-safe: блокировать при ошибке
        return False, "AML service unavailable"

# Использование
is_approved, message = check_transaction(
    "tx_12345",
    "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
    1500.50,
    "USDT"
)

if is_approved:
    # Продолжить обработку транзакции
    process_transaction()
else:
    # Отклонить транзакцию
    reject_transaction(message)
```

#### Пример для Node.js:

```javascript
const axios = require('axios');

async function checkTransaction(txId, wallet, amount, currency) {
    const url = 'http://localhost:5678/webhook/aml-check';
    
    const payload = {
        transaction_id: txId,
        wallet_address: wallet,
        amount: amount,
        currency: currency,
        network: 'ethereum',
        timestamp: new Date().toISOString()
    };
    
    try {
        const response = await axios.post(url, payload, { timeout: 10000 });
        const result = response.data;
        
        if (result.decision === 'BLOCK') {
            return { approved: false, reason: result.explanation.join(', ') };
        } else if (result.decision === 'MANUAL_REVIEW') {
            await notifyComplianceTeam(result);
            return { approved: false, reason: 'Manual review required' };
        } else {
            return { approved: true, reason: 'Approved' };
        }
    } catch (error) {
        console.error('AML check failed:', error);
        // Fail-safe: block on error
        return { approved: false, reason: 'AML service unavailable' };
    }
}

// Usage
const result = await checkTransaction('tx_12345', '0x742d...', 1500.50, 'USDT');
if (result.approved) {
    await processTransaction();
} else {
    await rejectTransaction(result.reason);
}
```

---

### 2. Настройка AML правил под ваш бизнес

#### Изменение порогов риска:

```sql
-- Подключение к БД
docker exec -it aml-postgres psql -U aml_admin -d aml_platform_prod

-- Изменение порогов
UPDATE aml.system_config SET value = '20' WHERE key = 'risk_threshold_low';
UPDATE aml.system_config SET value = '50' WHERE key = 'risk_threshold_medium';
UPDATE aml.system_config SET value = '75' WHERE key = 'risk_threshold_high';

-- Изменение лимитов
UPDATE aml.system_config SET value = '15' WHERE key = 'velocity_hour_limit';
UPDATE aml.system_config SET value = '100' WHERE key = 'velocity_day_limit';
UPDATE aml.system_config SET value = '5000' WHERE key = 'amount_threshold_high';
```

#### Добавление собственных правил:

```sql
-- Добавить правило для VIP клиентов
INSERT INTO aml.risk_rules (
    name,
    description,
    rule_type,
    condition,
    risk_score_impact,
    priority,
    is_enabled
) VALUES (
    'VIP Whitelist',
    'VIP клиенты с пониженным риском',
    'whitelist',
    '{"vip_level": "gold"}',
    -20,  -- снижает риск на 20
    1000,
    TRUE
);

-- Добавить правило для определенных стран
INSERT INTO aml.risk_rules (
    name,
    description,
    rule_type,
    condition,
    risk_score_impact,
    priority,
    is_enabled
) VALUES (
    'High Risk Country',
    'Транзакции из стран высокого риска',
    'geolocation',
    '{"countries": ["AF", "IR", "KP", "SY"]}',
    40,
    900,
    TRUE
);
```

---

### 3. Добавление внутренних blacklist/whitelist

#### Добавление адресов в blacklist:

```sql
-- Добавить адрес вручную
INSERT INTO aml.blacklist (
    address,
    network,
    source,
    category,
    severity,
    reason,
    description,
    is_active
) VALUES (
    '0x1234567890abcdef1234567890abcdef12345678',
    'ethereum',
    'INTERNAL',
    'fraud',
    'HIGH',
    'Подтвержденное мошенничество',
    'Клиент провел scam операцию 2025-12-15',
    TRUE
);
```

#### Добавление адресов в whitelist:

```sql
-- Обновить существующий кошелек
UPDATE aml.wallets
SET is_whitelisted = TRUE,
    risk_score = 0
WHERE address = '0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb';

-- Или создать новый
INSERT INTO aml.wallets (
    address,
    network,
    is_whitelisted,
    risk_score,
    risk_level,
    labels
) VALUES (
    '0xabcdefabcdefabcdefabcdefabcdefabcdefabcd',
    'ethereum',
    TRUE,
    0,
    'VERY_LOW',
    ARRAY['exchange', 'verified']
);
```

---

### 4. Настройка дополнительных алертов

#### Создание Telegram канала для разных типов алертов:

1. **Critical Alerts** - только BLOCK решения
2. **Warnings** - MANUAL_REVIEW транзакции
3. **Reports** - ежедневная статистика

#### В n8n workflow добавьте условия:

```javascript
// В узле "Is High Risk?"
if (decision === 'BLOCK') {
    // Отправить в критический канал
    chatId = process.env.TELEGRAM_CRITICAL_CHAT_ID;
} else if (decision === 'MANUAL_REVIEW') {
    // Отправить в канал предупреждений
    chatId = process.env.TELEGRAM_WARNING_CHAT_ID;
}
```

---

### 5. Создание дашбордов в Grafana

#### Импорт готовых дашбордов:

1. Откройте Grafana: http://localhost:3000
2. **Dashboards** → **Import**
3. Введите ID дашборда:
   - **PostgreSQL**: 9628
   - **Redis**: 11835
   - **Docker Containers**: 893
   - **n8n**: (custom, создать самим)

#### Создание custom AML дашборда:

1. **Create Dashboard** → **Add Panel**
2. Выберите datasource: **PostgreSQL-AML**
3. Запросы для панелей:

**Транзакции за последний час:**
```sql
SELECT 
    DATE_TRUNC('minute', created_at) as time,
    COUNT(*) as count
FROM aml.transaction_log
WHERE created_at > NOW() - INTERVAL '1 hour'
GROUP BY time
ORDER BY time
```

**Распределение по риску:**
```sql
SELECT 
    aml_risk_level as risk_level,
    COUNT(*) as count
FROM aml.transaction_log
WHERE created_at > NOW() - INTERVAL '24 hours'
GROUP BY aml_risk_level
```

**Топ заблокированных адресов:**
```sql
SELECT 
    from_address,
    COUNT(*) as blocked_count,
    AVG(amount) as avg_amount
FROM aml.transaction_log
WHERE aml_decision = 'BLOCK'
  AND created_at > NOW() - INTERVAL '7 days'
GROUP BY from_address
ORDER BY blocked_count DESC
LIMIT 10
```

---

### 6. Настройка автоматических отчетов

#### Создание ежедневного отчета:

В n8n создайте новый workflow:

1. **Trigger**: Schedule (каждый день в 9:00)
2. **PostgreSQL**: Запрос статистики за вчера
3. **Code**: Форматирование отчета
4. **Telegram**: Отправка отчета

**SQL для отчета:**
```sql
SELECT 
    DATE(created_at) as date,
    COUNT(*) as total_transactions,
    COUNT(*) FILTER (WHERE aml_decision = 'APPROVE') as approved,
    COUNT(*) FILTER (WHERE aml_decision = 'BLOCK') as blocked,
    COUNT(*) FILTER (WHERE aml_decision = 'MANUAL_REVIEW') as manual_review,
    SUM(amount) as total_volume,
    AVG(aml_risk_score) as avg_risk_score,
    AVG(processing_time_ms) as avg_processing_time
FROM aml.transaction_log
WHERE DATE(created_at) = CURRENT_DATE - INTERVAL '1 day'
GROUP BY DATE(created_at)
```

---

### 7. Обучение команды

#### Создайте внутреннюю документацию:

1. **Для операторов P2P:**
   - Как интерпретировать AML решения
   - Что делать с MANUAL_REVIEW
   - Как эскалировать проблемы

2. **Для compliance команды:**
   - Как просматривать WORM лог
   - Как генерировать отчеты для регуляторов
   - Как добавлять адреса в blacklist

3. **Для техподдержки:**
   - Как проверять статус системы
   - Как читать алерты
   - Куда эскалировать технические проблемы

---

### 8. Регулярное обслуживание

#### Настройте в cron:

```bash
# Редактировать crontab
crontab -e

# Добавить задачи
# Бэкап каждый день в 2:00
0 2 * * * /opt/aml-platform/scripts/backup.sh

# Очистка старых логов каждую неделю
0 3 * * 0 find /opt/aml-platform/logs -name "*.log" -mtime +30 -delete

# Проверка здоровья системы каждые 5 минут
*/5 * * * * /opt/aml-platform/scripts/monitor.sh --json > /dev/null || echo "AML DOWN" | mail -s "ALERT" admin@yourdomain.com

# Еженедельный отчет каждый понедельник в 9:00
0 9 * * 1 /opt/aml-platform/scripts/weekly-report.sh
```

---

### 9. Мониторинг ключевых метрик

#### KPI для отслеживания:

1. **Operational:**
   - Uptime системы (цель: >99.9%)
   - Время отклика API (цель: <500ms p95)
   - Успешность проверок (цель: >99%)

2. **Business:**
   - Транзакций в день
   - % блокировок (нормально: 1-5%)
   - % ручных проверок (нормально: 5-10%)
   - Топ причины блокировок

3. **Compliance:**
   - Обновление blacklist (цель: каждые 1-6 часов)
   - False positives rate
   - Time to resolution для manual review

---

### 10. Планирование масштабирования

Когда нужно масштабировать:

#### Признаки:
- API отвечает >1 секунды
- CPU usage >80% постоянно
- RAM usage >90%
- Очередь manual review >100 транзакций

#### Как масштабировать:

**Вертикальное (добавить ресурсов):**
```yaml
# В docker-compose.yml
services:
  n8n:
    deploy:
      resources:
        limits:
          cpus: '4'
          memory: 4G
```

**Горизонтальное (добавить инстансы):**
```bash
# Запустить 3 инстанса n8n
docker-compose up -d --scale n8n=3

# Traefik автоматически будет балансировать нагрузку
```

---

## 📚 Полезные ресурсы

### Документация:

- **API Reference**: `docs/API.md`
- **Security Guide**: `docs/SECURITY.md`
- **Troubleshooting**: `DEPLOYMENT_GUIDE.md` (раздел Troubleshooting)

### Команды для ежедневного использования:

```bash
# Проверка статуса
./scripts/monitor.sh

# Просмотр логов
docker-compose logs -f n8n

# Проверка БД
docker exec -it aml-postgres psql -U aml_admin -d aml_platform_prod

# Ручной бэкап
./scripts/backup.sh

# Тест API
./scripts/test-api.sh
```

---

## ✅ Финальный Checklist

Перед запуском в production:

- [ ] Интеграция с P2P ботом протестирована
- [ ] AML правила настроены под ваш бизнес
- [ ] Внутренние blacklist/whitelist добавлены
- [ ] Дополнительные алерты настроены
- [ ] Grafana дашборды созданы
- [ ] Автоматические отчеты настроены
- [ ] Команда обучена работе с системой
- [ ] Регулярное обслуживание настроено в cron
- [ ] KPI мониторинг установлен
- [ ] План масштабирования готов
- [ ] SSL сертификаты настроены для production
- [ ] Бэкапы тестированы (restore успешен)
- [ ] Документация обновлена под вашу компанию

---

## 🎉 Поздравляем!

Вы полностью готовы к запуску AML Platform в production!

**Успехов в борьбе с финансовыми преступлениями! 🛡️**

---

*AML Risk Intelligence Platform 2026*  
*Version 3.0.0*
