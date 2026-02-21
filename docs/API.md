# 🔌 AML Platform API Documentation

## Overview

AML Risk Platform предоставляет RESTful API для проверки транзакций на предмет рисков отмывания денег.

**Base URL**: `https://aml.yourdomain.com` (или `http://localhost:5678` для development)

**Authentication**: Basic Auth (username/password из n8n)

## Endpoints

### 1. AML Transaction Check

Основной эндпоинт для проверки транзакции на риски.

**Endpoint**: `POST /webhook/aml-check`

**Request Headers**:
```
Content-Type: application/json
Authorization: Basic <base64_encoded_credentials>
```

**Request Body**:
```json
{
  "transaction_id": "string",          // Уникальный ID транзакции
  "wallet_address": "string",          // Ethereum адрес (0x...)
  "to_address": "string",              // Опционально: адрес получателя
  "amount": number,                    // Сумма транзакции
  "currency": "string",                // Валюта (USDT, BTC, ETH, etc)
  "network": "string",                 // Опционально: ethereum (default), bsc, polygon
  "timestamp": "string",               // Опционально: ISO 8601
  "metadata": {object}                 // Опционально: дополнительные данные
}
```

**Example Request**:
```bash
curl -X POST https://aml.yourdomain.com/webhook/aml-check \
  -H "Content-Type: application/json" \
  -u "admin:password" \
  -d '{
    "transaction_id": "tx_123456789",
    "wallet_address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
    "to_address": "0x8626f6940E2eb28930eFb4CeF49B2d1F2C9C1199",
    "amount": 1500.50,
    "currency": "USDT",
    "network": "ethereum",
    "timestamp": "2026-01-24T12:00:00Z"
  }'
```

**Response** (200 OK):
```json
{
  "transaction_id": "tx_123456789",
  "risk_score": 75,
  "risk_level": "HIGH",
  "decision": "BLOCK",
  "explanation": [
    "Address found in OFAC sanctions list",
    "Connection to known scam project (ChainAbuse ID: 12345)",
    "Velocity rule triggered: >10 transactions in last hour"
  ],
  "triggered_rules": [
    "BLACKLIST_MATCH",
    "VELOCITY_HOUR_LIMIT",
    "HIGH_AMOUNT"
  ],
  "evidence": {
    "blacklist_match": true,
    "blacklist_source": "OFAC_SDN",
    "scam_reports": 3,
    "velocity_count": 12,
    "wallet_age_days": 5
  },
  "recommendations": [
    "Block transaction immediately",
    "Conduct manual review",
    "Notify compliance department"
  ],
  "transaction_log_id": "log_789012",
  "processing_time_ms": 324
}
```

**Response Fields**:

| Field | Type | Description |
|-------|------|-------------|
| `transaction_id` | string | ID транзакции из запроса |
| `risk_score` | integer | Оценка риска 0-100 |
| `risk_level` | string | VERY_LOW, LOW, MEDIUM, HIGH |
| `decision` | string | APPROVE, FLAG, MANUAL_REVIEW, BLOCK |
| `explanation` | array | Человекочитаемые объяснения |
| `triggered_rules` | array | Сработавшие правила |
| `evidence` | object | Доказательства для аудита |
| `recommendations` | array | Рекомендуемые действия |
| `transaction_log_id` | string | ID записи в WORM логе |
| `processing_time_ms` | integer | Время обработки в мс |

**Error Responses**:

```json
// 400 Bad Request - Invalid input
{
  "error": "Missing required field: wallet_address",
  "code": "INVALID_INPUT"
}

// 401 Unauthorized
{
  "error": "Authentication required",
  "code": "UNAUTHORIZED"
}

// 500 Internal Server Error
{
  "error": "Database connection failed",
  "code": "INTERNAL_ERROR"
}
```

---

### 2. Risk Profile Lookup

Получить профиль риска для конкретного адреса.

**Endpoint**: `GET /webhook/risk-profile/:address`

**Example**:
```bash
curl -X GET https://aml.yourdomain.com/webhook/risk-profile/0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb \
  -u "admin:password"
```

**Response**:
```json
{
  "address": "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
  "network": "ethereum",
  "risk_score": 45,
  "risk_level": "MEDIUM",
  "is_blacklisted": false,
  "is_whitelisted": false,
  "total_transactions": 127,
  "total_volume": 54320.50,
  "first_seen": "2025-12-15T10:30:00Z",
  "last_seen": "2026-01-24T11:45:00Z",
  "labels": ["exchange", "high_volume"],
  "risk_factors": [
    "High transaction frequency",
    "Connected to suspicious addresses"
  ]
}
```

---

### 3. Health Check

Проверка доступности API.

**Endpoint**: `GET /healthz`

**Example**:
```bash
curl -X GET https://aml.yourdomain.com/healthz
```

**Response**:
```json
{
  "status": "healthy",
  "version": "3.0.0",
  "uptime": 86400,
  "services": {
    "database": "up",
    "cache": "up",
    "queue": "up"
  }
}
```

---

### 4. Metrics (Prometheus)

Метрики для мониторинга.

**Endpoint**: `GET /metrics`

**Example**:
```bash
curl -X GET https://aml.yourdomain.com/metrics
```

**Response** (Prometheus format):
```
# HELP aml_checks_total Total number of AML checks
# TYPE aml_checks_total counter
aml_checks_total{decision="APPROVE"} 12345
aml_checks_total{decision="BLOCK"} 789

# HELP aml_check_duration_seconds Duration of AML check
# TYPE aml_check_duration_seconds histogram
aml_check_duration_seconds_bucket{le="0.1"} 5000
aml_check_duration_seconds_bucket{le="0.5"} 8000
```

---

## Decision Matrix

| Risk Score | Risk Level | Decision | Action |
|------------|-----------|----------|--------|
| 0-29 | VERY_LOW | APPROVE | Allow transaction |
| 30-59 | LOW | FLAG | Allow but monitor |
| 60-79 | MEDIUM | MANUAL_REVIEW | Hold for review |
| 80-100 | HIGH | BLOCK | Block transaction |

## Rate Limiting

- **Development**: Unlimited
- **Production**: 100 requests/minute per IP
- **Burst**: 200 requests/minute

Rate limit headers:
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1706094000
```

## Best Practices

1. **Always handle errors**: API может вернуть 5xx при проблемах с БД
2. **Retry logic**: Используйте exponential backoff для retry
3. **Timeout**: Устанавливайте timeout >= 10 секунд
4. **Idempotency**: Используйте уникальные `transaction_id`
5. **Async processing**: Для высоких нагрузок рассмотрите очереди

## Code Examples

### Python
```python
import requests

def check_transaction(tx_id, wallet, amount, currency):
    url = "https://aml.yourdomain.com/webhook/aml-check"
    
    payload = {
        "transaction_id": tx_id,
        "wallet_address": wallet,
        "amount": amount,
        "currency": currency
    }
    
    response = requests.post(
        url,
        json=payload,
        auth=('admin', 'password'),
        timeout=10
    )
    
    if response.status_code == 200:
        result = response.json()
        return result['decision']
    else:
        raise Exception(f"AML check failed: {response.text}")

# Usage
decision = check_transaction(
    "tx_123",
    "0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb",
    1500.50,
    "USDT"
)
print(f"Decision: {decision}")
```

### Node.js
```javascript
const axios = require('axios');

async function checkTransaction(txId, wallet, amount, currency) {
  const url = 'https://aml.yourdomain.com/webhook/aml-check';
  
  const payload = {
    transaction_id: txId,
    wallet_address: wallet,
    amount: amount,
    currency: currency
  };
  
  try {
    const response = await axios.post(url, payload, {
      auth: {
        username: 'admin',
        password: 'password'
      },
      timeout: 10000
    });
    
    return response.data.decision;
  } catch (error) {
    throw new Error(`AML check failed: ${error.message}`);
  }
}

// Usage
checkTransaction(
  'tx_123',
  '0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb',
  1500.50,
  'USDT'
).then(decision => {
  console.log(`Decision: ${decision}`);
});
```

### PHP
```php
<?php

function checkTransaction($txId, $wallet, $amount, $currency) {
    $url = 'https://aml.yourdomain.com/webhook/aml-check';
    
    $payload = [
        'transaction_id' => $txId,
        'wallet_address' => $wallet,
        'amount' => $amount,
        'currency' => $currency
    ];
    
    $ch = curl_init($url);
    curl_setopt($ch, CURLOPT_POST, 1);
    curl_setopt($ch, CURLOPT_POSTFIELDS, json_encode($payload));
    curl_setopt($ch, CURLOPT_RETURNTRANSFER, true);
    curl_setopt($ch, CURLOPT_HTTPHEADER, [
        'Content-Type: application/json'
    ]);
    curl_setopt($ch, CURLOPT_USERPWD, 'admin:password');
    curl_setopt($ch, CURLOPT_TIMEOUT, 10);
    
    $response = curl_exec($ch);
    $httpCode = curl_getinfo($ch, CURLINFO_HTTP_CODE);
    curl_close($ch);
    
    if ($httpCode == 200) {
        $result = json_decode($response, true);
        return $result['decision'];
    } else {
        throw new Exception("AML check failed: $response");
    }
}

// Usage
$decision = checkTransaction(
    'tx_123',
    '0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb',
    1500.50,
    'USDT'
);
echo "Decision: $decision\n";
?>
```

## Support

- **Documentation**: https://docs.aml-platform.com
- **API Status**: https://status.aml-platform.com
- **Support Email**: api-support@aml-platform.com
- **Telegram**: @aml_platform_support
