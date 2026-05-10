"""Transaction processing service."""

from typing import Dict, Any, Optional
from datetime import datetime
from enum import Enum


class TransactionStatus(Enum):
    """Transaction status states."""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"


class ProcessingError(Exception):
    """Raised when transaction processing fails."""
    pass


class TransactionProcessor:
    """Processes payments through payment gateways."""

    def __init__(self):
        self._transactions: Dict[str, Dict[str, Any]] = {}
        self._gateway_config = {
            "stripe": {"enabled": True, "priority": 1},
            "paypal": {"enabled": True, "priority": 2},
            "adyen": {"enabled": True, "priority": 3}
        }

    def process_payment(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Process payment through appropriate gateway.

        Args:
            request: Payment request with merchant_id, amount, currency, payment_method

        Returns:
            Dict with transaction_id, status, and gateway response

        Raises:
            ProcessingError: If processing fails
        """
        merchant_id = request.get("merchant_id")
        amount = request.get("amount")
        currency = request.get("currency")
        payment_method = request.get("payment_method", "card")

        if not all([merchant_id, amount, currency]):
            raise ProcessingError("Missing required fields")

        transaction_id = self._generate_transaction_id()

        transaction = {
            "transaction_id": transaction_id,
            "merchant_id": merchant_id,
            "amount": amount,
            "currency": currency,
            "payment_method": payment_method,
            "status": TransactionStatus.PENDING.value,
            "created_at": datetime.utcnow().isoformat()
        }

        self._transactions[transaction_id] = transaction

        gateway = self._select_gateway(payment_method)

        try:
            transaction["status"] = TransactionStatus.PROCESSING.value
            gateway_result = self._process_with_gateway(gateway, request)

            transaction["status"] = TransactionStatus.COMPLETED.value
            transaction["gateway"] = gateway
            transaction["gateway_transaction_id"] = gateway_result["gateway_tx_id"]
            transaction["completed_at"] = datetime.utcnow().isoformat()

            return {
                "success": True,
                "transaction_id": transaction_id,
                "status": transaction["status"],
                "gateway": gateway,
                "gateway_transaction_id": gateway_result["gateway_tx_id"]
            }

        except Exception as e:
            transaction["status"] = TransactionStatus.FAILED.value
            transaction["error"] = str(e)
            transaction["failed_at"] = datetime.utcnow().isoformat()

            raise ProcessingError(f"Payment processing failed: {str(e)}")

    def refund_transaction(
        self, transaction_id: str, amount: Optional[float] = None
    ) -> Dict[str, Any]:
        """Refund a completed transaction.

        Args:
            transaction_id: Transaction ID to refund
            amount: Partial refund amount (None for full refund)

        Returns:
            Dict with refund status

        Raises:
            ProcessingError: If refund fails
        """
        transaction = self._transactions.get(transaction_id)
        if not transaction:
            raise ProcessingError(f"Transaction {transaction_id} not found")

        if transaction["status"] != TransactionStatus.COMPLETED.value:
            raise ProcessingError(
                f"Cannot refund transaction with status {transaction['status']}"
            )

        refund_amount = amount or transaction["amount"]
        if refund_amount > transaction["amount"]:
            raise ProcessingError("Refund amount exceeds transaction amount")

        gateway = transaction.get("gateway")
        gateway_tx_id = transaction.get("gateway_transaction_id")

        try:
            refund_result = self._process_refund_with_gateway(
                gateway, gateway_tx_id, refund_amount
            )

            transaction["status"] = TransactionStatus.REFUNDED.value
            transaction["refund_amount"] = refund_amount
            transaction["refunded_at"] = datetime.utcnow().isoformat()
            transaction["refund_id"] = refund_result["refund_id"]

            return {
                "success": True,
                "transaction_id": transaction_id,
                "refund_amount": refund_amount,
                "refund_id": refund_result["refund_id"]
            }

        except Exception as e:
            raise ProcessingError(f"Refund failed: {str(e)}")

    def get_transaction_status(self, transaction_id: str) -> Dict[str, Any]:
        """Get current transaction status.

        Args:
            transaction_id: Transaction ID

        Returns:
            Dict with transaction status details

        Raises:
            ProcessingError: If transaction not found
        """
        transaction = self._transactions.get(transaction_id)
        if not transaction:
            raise ProcessingError(f"Transaction {transaction_id} not found")

        return {
            "transaction_id": transaction_id,
            "status": transaction["status"],
            "amount": transaction["amount"],
            "currency": transaction["currency"],
            "created_at": transaction["created_at"],
            "gateway": transaction.get("gateway")
        }

    def _select_gateway(self, payment_method: str) -> str:
        """Select appropriate payment gateway.

        Args:
            payment_method: Payment method type

        Returns:
            Gateway name
        """
        method_gateway_map = {
            "card": "stripe",
            "paypal": "paypal",
            "bank_transfer": "adyen"
        }

        preferred_gateway = method_gateway_map.get(payment_method, "stripe")

        if self._gateway_config[preferred_gateway]["enabled"]:
            return preferred_gateway

        available_gateways = sorted(
            [
                (name, config)
                for name, config in self._gateway_config.items()
                if config["enabled"]
            ],
            key=lambda x: x[1]["priority"]
        )

        if not available_gateways:
            raise ProcessingError("No payment gateways available")

        return available_gateways[0][0]

    def _process_with_gateway(
        self, gateway: str, request: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process payment with specific gateway.

        Args:
            gateway: Gateway name
            request: Payment request

        Returns:
            Gateway response with gateway_tx_id
        """
        if gateway == "stripe":
            return self._process_stripe(request)
        elif gateway == "paypal":
            return self._process_paypal(request)
        elif gateway == "adyen":
            return self._process_adyen(request)
        else:
            raise ProcessingError(f"Unknown gateway: {gateway}")

    def _process_stripe(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Process payment via Stripe."""
        from uuid import uuid4
        return {"gateway_tx_id": f"ch_{uuid4().hex[:24]}"}

    def _process_paypal(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Process payment via PayPal."""
        from uuid import uuid4
        return {"gateway_tx_id": f"PAYID-{uuid4().hex[:20].upper()}"}

    def _process_adyen(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Process payment via Adyen."""
        from uuid import uuid4
        return {"gateway_tx_id": f"853{uuid4().hex[:16]}"}

    def _process_refund_with_gateway(
        self, gateway: str, gateway_tx_id: str, amount: float
    ) -> Dict[str, Any]:
        """Process refund with specific gateway.

        Args:
            gateway: Gateway name
            gateway_tx_id: Original gateway transaction ID
            amount: Refund amount

        Returns:
            Gateway refund response
        """
        from uuid import uuid4
        return {"refund_id": f"re_{uuid4().hex[:24]}"}

    def _generate_transaction_id(self) -> str:
        """Generate unique transaction ID."""
        from uuid import uuid4
        return f"tx_{uuid4().hex[:16]}"
