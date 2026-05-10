# Payflow

Payment processing platform for international e-commerce. Handles authorization, validation, fraud detection, and transaction processing for merchants worldwide.

## Architecture

Payflow is built as a microservices architecture with five core services:

### Payment Validator
Validates merchant payment requests before processing. Checks merchant authorization, country codes, and transaction amounts.

### Auth Processor
Handles merchant authorization and permission checks. Validates merchant status, payment method authorization, and transaction limits.

### Merchant Onboarding
Manages new merchant registration, KYC verification, compliance checks, and account approval.

### Fraud Detection
Real-time fraud analysis for all transactions. Monitors velocity, amount patterns, geographic anomalies, and device fingerprints.

### Transaction Processor
Processes validated payments through payment gateways (Stripe, PayPal, Adyen). Handles transaction lifecycle and refunds.

## Installation

```bash
pip install -r requirements.txt
```

## Usage

Each service can be imported and used independently:

```python
from services.payment_validator import validate_payment
from services.auth_processor import MerchantAuthProcessor
from services.fraud_detection import FraudDetector
from services.transaction_processor import TransactionProcessor

request = {
    "merchant_id": "MERCH12345",
    "country_code": "US",
    "amount": 150.00,
    "currency": "USD",
    "payment_method": "card"
}

validation_result = validate_payment(request)

if validation_result["valid"]:
    auth_processor = MerchantAuthProcessor()
    auth_result = auth_processor.authorize_payment(
        request["merchant_id"], request
    )
    
    if auth_result["authorized"]:
        fraud_detector = FraudDetector()
        fraud_result = fraud_detector.analyze_transaction(request)
        
        if fraud_result["recommendation"] != "block":
            processor = TransactionProcessor()
            tx_result = processor.process_payment(request)
```

## Configuration

Service configurations are located in each service's `config.py` or module.

## Development

Run tests:
```bash
pytest
```

## License

Proprietary
