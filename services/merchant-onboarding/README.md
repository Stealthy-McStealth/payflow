# Merchant Onboarding Service

Handles new merchant registration, KYC verification, compliance checks, and account approval.

## Onboarding Flow

1. **Registration**: Submit merchant application
2. **KYC Verification**: Upload and verify business documents
3. **Compliance Checks**: Sanctions, AML, PEP screening
4. **Approval**: Create merchant account

## Usage

```python
from services.merchant_onboarding import MerchantOnboarding

onboarding = MerchantOnboarding()

application = {
    "business_name": "Acme Corp",
    "country": "US",
    "contact_email": "contact@acme.com",
    "legal_entity": "Corporation"
}

app_id = onboarding.register_merchant(application)

documents = {
    "business_registration": {...},
    "tax_id": {...},
    "proof_of_address": {...}
}

kyc_result = onboarding.verify_kyc(app_id, documents)

if kyc_result["verified"]:
    compliance_result = onboarding.run_compliance_checks(app_id)
    
    if compliance_result["passed"]:
        merchant_id = onboarding.approve_merchant(app_id)
```

## Application Statuses

- `pending` - Application submitted, awaiting KYC
- `kyc_verification` - KYC documents verified
- `approved` - Application approved, merchant account created
- `rejected` - Application rejected

## Required Documents

- Business registration certificate
- Tax identification number
- Proof of business address
