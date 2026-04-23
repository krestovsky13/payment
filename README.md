# Payment Service

Асинхронный микросервис обработки платежей на `FastAPI + SQLAlchemy async + RabbitMQ(FastStream)` с гарантиями:

- `Idempotency-Key` для защиты от дублей;
- `Outbox pattern` для гарантированной публикации событий;
- `Exponential retry` (3 попытки, exponential backoff) при ошибках обработки платежа (ошибки отправки webhook при
  обработанном платеже считаются за успешное выполнение);
- `Dead Letter Queue` для сообщений, которые не обработались после 3 попыток.

## Архитектура

### API `cmd/main.py`

- `POST /api/v1/payments` создаёт платеж в статусе `pending`;
- в той же транзакции сохраняет событие в таблицу `outbox`;
- фоновой задачей отправляет outbox-события в очередь `payments.new`.

### Consumer `cmd/consumer.py`

- читает `payments.new`;
- эмулирует обработку (2-5 сек, 90% успех / 10% ошибка);
- обновляет статус платежа (`succeeded|failed`);
- отправляет webhook;
- если обработка сообщения падает 3 раза, кладет сообщение в `payments.new.dlq` и платеж переходит в статус
  `failed`.

### Жизненный цикл платежа

```
pending  ──► succeeded
   │
   └──────► failed  (после 3 неудачных попыток → DLQ)
```

## Быстрый старт

Создать файл .env в deployment по примеру deployment/.env.example

```bash
make run
```

## Примеры API

Все эндпоинты требуют заголовок аутентификации:

```
X-API-Key: <your-api-key>
```

### Создание платежа

```
POST /api/v1/payments
```

**Заголовки:**

| Заголовок         | Обязателен | Описание                                                                          |
|-------------------|------------|-----------------------------------------------------------------------------------|
| `X-API-Key`       | ✓          | Статический API-ключ                                                              |
| `Idempotency-Key` | ✓          | UUID для защиты от дублей (повторный запрос с тем же ключом вернёт тот же платёж) |

**Тело запроса:**

```json
{
  "amount": 1500.50,
  "currency": "RUB",
  "description": "Order #42",
  "metadata": {
    "order_id": "42"
  },
  "webhook_url": "https://webhook.site/your-id"
}
```

Допустимые валюты: `RUB`, `USD`, `EUR`.

**Ответ `202 Accepted`:**

```json
{
  "data": {
    "payment_id": "3548e640-6c79-4e1c-b1ef-4f05caae3ea6",
    "status": "pending",
    "created_at": "1970-01-01T12:00:00.000000+00:00"
  },
  "error": null
}
```

**Пример:**

```bash
curl -X POST "http://localhost:8000/api/v1/payments" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: secret-api-key" \
  -H "Idempotency-Key: 142a1cbd-b23c-46c4-aef8-62d699d11c3e" \
  -d '{
    "amount": 1500.50,
    "currency": "RUB",
    "description": "Order #42",
    "metadata": {"order_id": "42"},
    "webhook_url": "https://webhook.site/your-id"
  }'
```

### Получение платежа

```
GET /api/v1/payments/{payment_id}
```

**Ответ `200 OK`:**

```json
{
  "data": {
    "payment_id": "e6e371ae-f460-468a-b8b4-b21b3b6e035c",
    "amount": "11.00",
    "currency": "USD",
    "description": "string",
    "metadata": {
      "order_id": "42"
    },
    "status": "pending",
    "created_at": "1970-01-01T12:00:00.000000+00:00",
    "processed_at": null
  },
  "error": null
}
```

Возможные статусы: `pending`, `succeeded`, `failed`.

**Пример:**

```bash
curl "http://localhost:8000/api/v1/payments/3548e640-6c79-4e1c-b1ef-4f05caae3ea6" \
  -H "X-API-Key: secret-api-key"
```

## RabbitMQ

---

| Очередь            | Назначение                                                 |
|--------------------|------------------------------------------------------------|
| `payments.new`     | Новые платежи для обработки                                |
| `payments.retry.1` | Платежи, не обработанные после 1 попытки (задержка 10 сек) |
| `payments.retry.2` | Платежи, не обработанные после 2 попыток (задержка 30 сек) |
| `payments.retry.3` | Платежи, не обработанные после 3 попыток (задержка 60 сек) |
| `payments.dlq`     | Необработанные платежи                                     |

---