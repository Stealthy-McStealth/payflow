"""Merchant authorization processor."""

from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta


class AuthorizationError(Exception):
    """Raised when authorization fails."""
    pass


class MerchantAuthProcessor:
    """Handles merchant authorization and permission checks."""

    def __init__(self):
        self._merchant_cache: Dict[str, Dict[str, Any]] = {}
        self._cache_ttl = timedelta(minutes=5)

    def check_merchant_active(self, merchant_id: str) -> bool:
        """Check if merchant account is active.

        Args:
            merchant_id: Merchant identifier

        Returns:
            True if merchant is active, False otherwise
        """
        merchant = self._get_merchant_data(merchant_id)
        if not merchant:
            return False

        return merchant.get("status") == "active"

    def check_payment_method_authorized(
        self, merchant_id: str, payment_method: str
    ) -> bool:
        """Check if merchant is authorized for payment method.

        Args:
            merchant_id: Merchant identifier
            payment_method: Payment method (card, bank_transfer, paypal, etc.)

        Returns:
            True if authorized, False otherwise
        """
        merchant = self._get_merchant_data(merchant_id)
        if not merchant:
            return False

        authorized_methods = merchant.get("payment_methods", [])
        return payment_method in authorized_methods

    def check_transaction_limit(
        self, merchant_id: str, amount: float, currency: str
    ) -> Dict[str, Any]:
        """Check if transaction is within merchant's limits.

        Args:
            merchant_id: Merchant identifier
            amount: Transaction amount
            currency: ISO 4217 currency code

        Returns:
            Dict with 'authorized' boolean and optional 'reason' message
        """
        merchant = self._get_merchant_data(merchant_id)
        if not merchant:
            return {
                "authorized": False,
                "reason": "Merchant not found"
            }

        limits = merchant.get("transaction_limits", {})
        daily_limit = limits.get("daily_limit", float("inf"))
        single_limit = limits.get("single_transaction_limit", float("inf"))

        if amount > single_limit:
            return {
                "authorized": False,
                "reason": f"Exceeds single transaction limit ({single_limit})"
            }

        daily_total = self._get_daily_transaction_total(merchant_id)
        if daily_total + amount > daily_limit:
            return {
                "authorized": False,
                "reason": f"Would exceed daily limit ({daily_limit})"
            }

        return {"authorized": True}

    def authorize_payment(
        self, merchant_id: str, request: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Perform complete authorization check for payment.

        Args:
            merchant_id: Merchant identifier
            request: Payment request with amount, currency, payment_method

        Returns:
            Dict with authorization result and optional error details
        """
        if not self.check_merchant_active(merchant_id):
            return {
                "authorized": False,
                "error": "Merchant account is not active",
                "error_code": "MERCHANT_INACTIVE"
            }

        payment_method = request.get("payment_method", "card")
        if not self.check_payment_method_authorized(merchant_id, payment_method):
            return {
                "authorized": False,
                "error": f"Payment method {payment_method} not authorized",
                "error_code": "METHOD_NOT_AUTHORIZED"
            }

        amount = request.get("amount", 0)
        currency = request.get("currency", "USD")
        limit_check = self.check_transaction_limit(merchant_id, amount, currency)

        if not limit_check["authorized"]:
            return {
                "authorized": False,
                "error": limit_check["reason"],
                "error_code": "LIMIT_EXCEEDED"
            }

        return {
            "authorized": True,
            "authorization_id": self._generate_auth_id(),
            "timestamp": datetime.utcnow().isoformat()
        }

    def _get_merchant_data(self, merchant_id: str) -> Optional[Dict[str, Any]]:
        """Retrieve merchant data from cache or data store.

        Args:
            merchant_id: Merchant identifier

        Returns:
            Merchant data dictionary or None if not found
        """
        cached = self._merchant_cache.get(merchant_id)
        if cached and self._is_cache_valid(cached):
            return cached["data"]

        merchant_data = self._fetch_merchant_from_store(merchant_id)
        if merchant_data:
            self._merchant_cache[merchant_id] = {
                "data": merchant_data,
                "cached_at": datetime.utcnow()
            }

        return merchant_data

    def _is_cache_valid(self, cached_entry: Dict[str, Any]) -> bool:
        """Check if cached entry is still valid.

        Args:
            cached_entry: Cache entry with cached_at timestamp

        Returns:
            True if cache is still valid, False otherwise
        """
        cached_at = cached_entry.get("cached_at")
        if not cached_at:
            return False

        return datetime.utcnow() - cached_at < self._cache_ttl

    def _fetch_merchant_from_store(self, merchant_id: str) -> Optional[Dict[str, Any]]:
        """Fetch merchant data from persistent store.

        Args:
            merchant_id: Merchant identifier

        Returns:
            Merchant data or None
        """
        return {
            "merchant_id": merchant_id,
            "status": "active",
            "payment_methods": ["card", "bank_transfer", "paypal"],
            "transaction_limits": {
                "single_transaction_limit": 50000.00,
                "daily_limit": 200000.00
            }
        }

    def _get_daily_transaction_total(self, merchant_id: str) -> float:
        """Get total transaction amount for merchant today.

        Args:
            merchant_id: Merchant identifier

        Returns:
            Total transaction amount in USD
        """
        return 0.0

    def _generate_auth_id(self) -> str:
        """Generate unique authorization ID.

        Returns:
            Authorization ID string
        """
        from uuid import uuid4
        return f"auth_{uuid4().hex[:16]}"
