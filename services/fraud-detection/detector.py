"""Fraud detection service."""

from typing import Dict, Any, List
from datetime import datetime, timedelta
from collections import defaultdict


class FraudDetector:
    """Real-time fraud analysis for transactions."""

    def __init__(self):
        self._transaction_history: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        self._velocity_window = timedelta(minutes=15)
        self._velocity_threshold = 5

    def analyze_transaction(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze transaction for fraud indicators.

        Args:
            transaction: Dict with merchant_id, amount, currency, ip_address, etc.

        Returns:
            Dict with risk_score, risk_level, and flagged indicators
        """
        merchant_id = transaction.get("merchant_id")
        if not merchant_id:
            return {
                "risk_score": 100,
                "risk_level": "high",
                "indicators": ["missing_merchant_id"]
            }

        indicators = []
        risk_score = 0

        velocity_check = self._check_velocity(merchant_id, transaction)
        if velocity_check["flagged"]:
            indicators.append(velocity_check["indicator"])
            risk_score += velocity_check["risk_points"]

        amount_check = self._check_amount_pattern(merchant_id, transaction)
        if amount_check["flagged"]:
            indicators.append(amount_check["indicator"])
            risk_score += amount_check["risk_points"]

        geo_check = self._check_geographic_anomaly(merchant_id, transaction)
        if geo_check["flagged"]:
            indicators.append(geo_check["indicator"])
            risk_score += geo_check["risk_points"]

        device_check = self._check_device_fingerprint(transaction)
        if device_check["flagged"]:
            indicators.append(device_check["indicator"])
            risk_score += device_check["risk_points"]

        self._record_transaction(merchant_id, transaction)

        risk_level = self._calculate_risk_level(risk_score)

        return {
            "risk_score": risk_score,
            "risk_level": risk_level,
            "indicators": indicators,
            "recommendation": self._get_recommendation(risk_level)
        }

    def _check_velocity(
        self, merchant_id: str, transaction: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Check for velocity abuse (too many transactions in short time).

        Args:
            merchant_id: Merchant identifier
            transaction: Current transaction

        Returns:
            Dict with flagged status and risk points
        """
        recent_transactions = self._get_recent_transactions(
            merchant_id, self._velocity_window
        )

        if len(recent_transactions) >= self._velocity_threshold:
            return {
                "flagged": True,
                "indicator": "velocity_exceeded",
                "risk_points": 30,
                "details": f"{len(recent_transactions)} transactions in {self._velocity_window.seconds}s"
            }

        return {"flagged": False, "risk_points": 0}

    def _check_amount_pattern(
        self, merchant_id: str, transaction: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Check for unusual amount patterns.

        Args:
            merchant_id: Merchant identifier
            transaction: Current transaction

        Returns:
            Dict with flagged status and risk points
        """
        amount = transaction.get("amount", 0)
        recent_transactions = self._get_recent_transactions(
            merchant_id, timedelta(days=7)
        )

        if not recent_transactions:
            return {"flagged": False, "risk_points": 0}

        avg_amount = sum(t["amount"] for t in recent_transactions) / len(recent_transactions)

        if amount > avg_amount * 5:
            return {
                "flagged": True,
                "indicator": "amount_spike",
                "risk_points": 25,
                "details": f"Amount {amount} is 5x average {avg_amount}"
            }

        round_amount = amount == int(amount) and amount >= 1000
        if round_amount:
            return {
                "flagged": True,
                "indicator": "round_amount",
                "risk_points": 10,
                "details": f"Suspiciously round amount: {amount}"
            }

        return {"flagged": False, "risk_points": 0}

    def _check_geographic_anomaly(
        self, merchant_id: str, transaction: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Check for geographic anomalies.

        Args:
            merchant_id: Merchant identifier
            transaction: Current transaction

        Returns:
            Dict with flagged status and risk points
        """
        current_country = transaction.get("country_code")
        if not current_country:
            return {"flagged": False, "risk_points": 0}

        recent_transactions = self._get_recent_transactions(
            merchant_id, timedelta(hours=1)
        )

        if not recent_transactions:
            return {"flagged": False, "risk_points": 0}

        recent_countries = {t.get("country_code") for t in recent_transactions}
        recent_countries.discard(None)

        if current_country not in recent_countries and len(recent_countries) > 0:
            return {
                "flagged": True,
                "indicator": "geographic_anomaly",
                "risk_points": 20,
                "details": f"New country {current_country} within 1 hour"
            }

        return {"flagged": False, "risk_points": 0}

    def _check_device_fingerprint(self, transaction: Dict[str, Any]) -> Dict[str, Any]:
        """Check device fingerprint for anomalies.

        Args:
            transaction: Current transaction

        Returns:
            Dict with flagged status and risk points
        """
        ip_address = transaction.get("ip_address")
        user_agent = transaction.get("user_agent")

        if not ip_address:
            return {
                "flagged": True,
                "indicator": "missing_ip",
                "risk_points": 15,
                "details": "No IP address provided"
            }

        if not user_agent:
            return {
                "flagged": True,
                "indicator": "missing_user_agent",
                "risk_points": 10,
                "details": "No user agent provided"
            }

        return {"flagged": False, "risk_points": 0}

    def _get_recent_transactions(
        self, merchant_id: str, time_window: timedelta
    ) -> List[Dict[str, Any]]:
        """Get recent transactions for merchant within time window.

        Args:
            merchant_id: Merchant identifier
            time_window: Time window to look back

        Returns:
            List of recent transactions
        """
        now = datetime.utcnow()
        cutoff = now - time_window

        all_transactions = self._transaction_history.get(merchant_id, [])

        recent = [
            t for t in all_transactions
            if datetime.fromisoformat(t["timestamp"]) > cutoff
        ]

        return recent

    def _record_transaction(self, merchant_id: str, transaction: Dict[str, Any]) -> None:
        """Record transaction in history.

        Args:
            merchant_id: Merchant identifier
            transaction: Transaction data
        """
        transaction_record = {
            **transaction,
            "timestamp": datetime.utcnow().isoformat()
        }

        self._transaction_history[merchant_id].append(transaction_record)

        max_history = 1000
        if len(self._transaction_history[merchant_id]) > max_history:
            self._transaction_history[merchant_id] = (
                self._transaction_history[merchant_id][-max_history:]
            )

    def _calculate_risk_level(self, risk_score: int) -> str:
        """Calculate risk level from risk score.

        Args:
            risk_score: Numerical risk score

        Returns:
            Risk level string
        """
        if risk_score >= 50:
            return "high"
        elif risk_score >= 25:
            return "medium"
        else:
            return "low"

    def _get_recommendation(self, risk_level: str) -> str:
        """Get recommendation based on risk level.

        Args:
            risk_level: Risk level string

        Returns:
            Recommendation string
        """
        recommendations = {
            "high": "block",
            "medium": "review",
            "low": "approve"
        }
        return recommendations.get(risk_level, "review")
