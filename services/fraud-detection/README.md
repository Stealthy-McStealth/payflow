# Fraud Detection Service

Real-time fraud analysis for payment transactions. Analyzes patterns and behaviors to identify potentially fraudulent activity.

## Detection Methods

- **Velocity Abuse**: Too many transactions in short time window
- **Amount Patterns**: Unusual transaction amounts or spikes
- **Geographic Anomalies**: Unexpected location changes
- **Device Fingerprinting**: Missing or suspicious device data

## Usage

```python
from services.fraud_detection import FraudDetector

detector = FraudDetector()

transaction = {
    "merchant_id": "MERCH12345",
    "amount": 250.00,
    "currency": "USD",
    "country_code": "US",
    "ip_address": "192.168.1.1",
    "user_agent": "Mozilla/5.0..."
}

result = detector.analyze_transaction(transaction)

print(f"Risk Level: {result['risk_level']}")
print(f"Risk Score: {result['risk_score']}")
print(f"Recommendation: {result['recommendation']}")

if result['indicators']:
    print(f"Flagged for: {', '.join(result['indicators'])}")
```

## Risk Levels

- **Low** (0-24 points): Approve automatically
- **Medium** (25-49 points): Manual review recommended
- **High** (50+ points): Block or require additional verification

## Risk Indicators

- `velocity_exceeded` - Too many transactions (5+ in 15 minutes)
- `amount_spike` - Amount 5x higher than average
- `round_amount` - Suspiciously round amount ≥$1000
- `geographic_anomaly` - New country within 1 hour
- `missing_ip` - No IP address provided
- `missing_user_agent` - No user agent provided
