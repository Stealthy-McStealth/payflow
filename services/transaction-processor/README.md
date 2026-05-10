# Transaction Processor Service

Processes validated payments through payment gateways. Handles transaction lifecycle including processing, status tracking, and refunds.

## Supported Gateways

- **Stripe**: Card payments (priority 1)
- **PayPal**: PayPal payments (priority 2)
- **Adyen**: Bank transfers and regional methods (priority 3)

## Usage

```python
from services.transaction_processor import TransactionProcessor

processor = TransactionProcessor()

request = {
    "merchant_id": "MERCH12345",
    "amount": 99.99,
    "currency": "USD",
    "payment_method": "card"
}

result = processor.process_payment(request)

if result["success"]:
    tx_id = result["transaction_id"]
    print(f"Payment completed: {tx_id}")
    print(f"Gateway: {result['gateway']}")
else:
    print(f"Payment failed: {result['error']}")
```

## Refunds

```python
refund_result = processor.refund_transaction(
    transaction_id="tx_abc123",
    amount=50.00  # Partial refund (None for full refund)
)
```

## Transaction Statuses

- `pending` - Transaction created, not yet processed
- `processing` - Currently being processed by gateway
- `completed` - Successfully processed
- `failed` - Processing failed
- `refunded` - Transaction refunded

## Gateway Selection

Gateway is automatically selected based on:
1. Payment method type (card → Stripe, paypal → PayPal, etc.)
2. Gateway availability and priority
3. Fallback to highest priority available gateway
