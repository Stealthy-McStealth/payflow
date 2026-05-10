# Auth Processor Service

Handles merchant authorization and permission checks for payment processing. Validates merchant status, payment method authorization, and transaction limits.

## Features

- Merchant account status verification
- Payment method authorization checks
- Transaction limit enforcement (single and daily)
- Merchant data caching (5-minute TTL)

## Usage

```python
from services.auth_processor import MerchantAuthProcessor

processor = MerchantAuthProcessor()

request = {
    "amount": 150.00,
    "currency": "USD",
    "payment_method": "card"
}

result = processor.authorize_payment("MERCH12345", request)

if result["authorized"]:
    auth_id = result["authorization_id"]
    # Proceed with transaction
else:
    print(f"Authorization failed: {result['error']}")
```

## Authorization Checks

1. **Merchant Status**: Account must be active
2. **Payment Method**: Method must be in authorized list
3. **Transaction Limits**: 
   - Single transaction limit
   - Daily cumulative limit

## Error Codes

- `MERCHANT_INACTIVE` - Merchant account not active
- `METHOD_NOT_AUTHORIZED` - Payment method not supported
- `LIMIT_EXCEEDED` - Transaction or daily limit exceeded
