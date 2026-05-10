# Payment Validator Service

Validates merchant payment requests before processing. Ensures merchants are authorized to operate in their registered country and that transaction amounts are within acceptable limits.

## Validation Rules

- Merchant ID must be 8-16 alphanumeric characters
- Country code must be in authorized list (PSD2 compliance)
- Transaction amount must be between $0.01 and $50,000.00
- Currency code must be valid ISO 4217 format

## Usage

```python
from services.payment_validator import validate_payment

request = {
    "merchant_id": "MERCH12345",
    "country_code": "US",
    "amount": 99.99,
    "currency": "USD"
}

result = validate_payment(request)
if result["valid"]:
    # Proceed with authorization
    pass
else:
    # Handle validation error
    print(result["error"])
```

## Configuration

See `config.py` for:
- `ALLOWED_COUNTRY_CODES` - Authorized merchant countries
- `MAX_TRANSACTION_AMOUNT` - Maximum transaction size
- `MIN_TRANSACTION_AMOUNT` - Minimum transaction size
