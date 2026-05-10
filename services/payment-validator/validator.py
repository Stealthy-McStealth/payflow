"""Payment request validation service."""

from typing import Dict, Any, Optional
from decimal import Decimal
import re

from .config import (
    ALLOWED_COUNTRY_CODES,
    MAX_TRANSACTION_AMOUNT,
    MIN_TRANSACTION_AMOUNT,
    ENABLE_STRICT_VALIDATION,
)


class ValidationError(Exception):
    """Raised when validation fails."""
    pass


class PaymentValidator:
    """Validates payment requests before processing."""

    def __init__(self, strict_mode: bool = ENABLE_STRICT_VALIDATION):
        self.strict_mode = strict_mode

    def validate_merchant_country(self, country_code: str) -> bool:
        """Validate that merchant country is authorized.

        Args:
            country_code: ISO 3166-1 alpha-2 country code

        Returns:
            True if country is authorized, False otherwise
        """
        if not country_code:
            return False

        return country_code.upper() in ALLOWED_COUNTRY_CODES

    def validate_transaction_amount(
        self, amount: float, currency: str
    ) -> Dict[str, Any]:
        """Validate transaction amount is within limits.

        Args:
            amount: Transaction amount
            currency: ISO 4217 currency code

        Returns:
            Dict with 'valid' boolean and optional 'error' message
        """
        try:
            amount_decimal = Decimal(str(amount))
        except (ValueError, TypeError):
            return {
                "valid": False,
                "error": "Invalid amount format"
            }

        if amount_decimal < Decimal(str(MIN_TRANSACTION_AMOUNT)):
            return {
                "valid": False,
                "error": f"Amount below minimum ({MIN_TRANSACTION_AMOUNT})"
            }

        if amount_decimal > Decimal(str(MAX_TRANSACTION_AMOUNT)):
            return {
                "valid": False,
                "error": f"Amount exceeds maximum ({MAX_TRANSACTION_AMOUNT})"
            }

        if not currency or len(currency) != 3:
            return {
                "valid": False,
                "error": "Invalid currency code"
            }

        return {"valid": True}

    def validate_merchant_id(self, merchant_id: str) -> Dict[str, Any]:
        """Validate merchant ID format.

        Args:
            merchant_id: Merchant identifier

        Returns:
            Dict with 'valid' boolean and optional 'error' message
        """
        if not merchant_id:
            return {
                "valid": False,
                "error": "merchant_id is required"
            }

        if not re.match(r"^[A-Z0-9]{8,16}$", merchant_id):
            return {
                "valid": False,
                "error": "Invalid merchant_id format"
            }

        return {"valid": True}

    def validate_payment_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Validate complete payment request.

        Args:
            request: Payment request with merchant_id, country_code, amount, currency

        Returns:
            Dict with 'valid' boolean and optional 'error' message
        """
        merchant_id = request.get("merchant_id")
        merchant_validation = self.validate_merchant_id(merchant_id)
        if not merchant_validation["valid"]:
            return merchant_validation

        country_code = request.get("country_code")
        if not country_code:
            return {
                "valid": False,
                "error": "country_code is required"
            }

        if not self.validate_merchant_country(country_code):
            return {
                "valid": False,
                "error": f"Country {country_code} not authorized for processing"
            }

        amount = request.get("amount")
        currency = request.get("currency")

        if amount is None:
            return {
                "valid": False,
                "error": "amount is required"
            }

        amount_validation = self.validate_transaction_amount(amount, currency)
        if not amount_validation["valid"]:
            return amount_validation

        return {"valid": True}


def validate_payment(request: Dict[str, Any]) -> Dict[str, Any]:
    """Convenience function for validating payment requests.

    Args:
        request: Payment request dictionary

    Returns:
        Dict with validation result
    """
    validator = PaymentValidator()
    return validator.validate_payment_request(request)
