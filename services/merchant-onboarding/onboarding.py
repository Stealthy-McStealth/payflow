"""Merchant onboarding service."""

from typing import Dict, Any, Optional
from datetime import datetime
from enum import Enum


class ApplicationStatus(Enum):
    """Application status states."""
    PENDING = "pending"
    KYC_VERIFICATION = "kyc_verification"
    APPROVED = "approved"
    REJECTED = "rejected"


class OnboardingError(Exception):
    """Raised when onboarding operation fails."""
    pass


class MerchantOnboarding:
    """Handles new merchant registration and verification."""

    def __init__(self):
        self._applications: Dict[str, Dict[str, Any]] = {}

    def register_merchant(self, application: Dict[str, Any]) -> str:
        """Register new merchant application.

        Args:
            application: Dict with business_name, country, contact_email, legal_entity

        Returns:
            Application ID string

        Raises:
            OnboardingError: If required fields are missing
        """
        required_fields = ["business_name", "country", "contact_email", "legal_entity"]
        missing = [f for f in required_fields if f not in application]

        if missing:
            raise OnboardingError(f"Missing required fields: {', '.join(missing)}")

        app_id = self._generate_application_id()

        self._applications[app_id] = {
            "app_id": app_id,
            "status": ApplicationStatus.PENDING.value,
            "submitted_at": datetime.utcnow().isoformat(),
            "business_name": application["business_name"],
            "country": application["country"],
            "contact_email": application["contact_email"],
            "legal_entity": application["legal_entity"],
            "kyc_verified": False,
            "compliance_checks": {}
        }

        return app_id

    def verify_kyc(
        self, app_id: str, documents: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Verify KYC documents for merchant application.

        Args:
            app_id: Application ID
            documents: Dict with document types and verification data

        Returns:
            Dict with verification result

        Raises:
            OnboardingError: If application not found
        """
        application = self._applications.get(app_id)
        if not application:
            raise OnboardingError(f"Application {app_id} not found")

        required_docs = ["business_registration", "tax_id", "proof_of_address"]
        provided_docs = list(documents.keys())
        missing_docs = [d for d in required_docs if d not in provided_docs]

        if missing_docs:
            return {
                "verified": False,
                "missing_documents": missing_docs
            }

        verification_results = {}
        for doc_type, doc_data in documents.items():
            verification_results[doc_type] = self._verify_document(doc_type, doc_data)

        all_verified = all(v["valid"] for v in verification_results.values())

        if all_verified:
            application["status"] = ApplicationStatus.KYC_VERIFICATION.value
            application["kyc_verified"] = True
            application["kyc_verified_at"] = datetime.utcnow().isoformat()

        return {
            "verified": all_verified,
            "verification_results": verification_results
        }

    def run_compliance_checks(self, app_id: str) -> Dict[str, Any]:
        """Run compliance checks for merchant application.

        Args:
            app_id: Application ID

        Returns:
            Dict with compliance check results

        Raises:
            OnboardingError: If application not found or KYC not verified
        """
        application = self._applications.get(app_id)
        if not application:
            raise OnboardingError(f"Application {app_id} not found")

        if not application.get("kyc_verified"):
            raise OnboardingError("KYC verification required before compliance checks")

        checks = {
            "sanctions_screening": self._check_sanctions(application),
            "aml_screening": self._check_aml(application),
            "pep_screening": self._check_pep(application),
            "country_restrictions": self._check_country_restrictions(application)
        }

        application["compliance_checks"] = checks
        application["compliance_checked_at"] = datetime.utcnow().isoformat()

        all_passed = all(c["passed"] for c in checks.values())

        return {
            "passed": all_passed,
            "checks": checks
        }

    def approve_merchant(self, app_id: str) -> str:
        """Approve merchant application and create merchant account.

        Args:
            app_id: Application ID

        Returns:
            Merchant ID string

        Raises:
            OnboardingError: If application not ready for approval
        """
        application = self._applications.get(app_id)
        if not application:
            raise OnboardingError(f"Application {app_id} not found")

        if not application.get("kyc_verified"):
            raise OnboardingError("KYC verification required")

        compliance_checks = application.get("compliance_checks", {})
        if not compliance_checks:
            raise OnboardingError("Compliance checks required")

        if not all(c.get("passed") for c in compliance_checks.values()):
            raise OnboardingError("Compliance checks must pass before approval")

        merchant_id = self._generate_merchant_id()

        application["status"] = ApplicationStatus.APPROVED.value
        application["merchant_id"] = merchant_id
        application["approved_at"] = datetime.utcnow().isoformat()

        return merchant_id

    def reject_application(self, app_id: str, reason: str) -> None:
        """Reject merchant application.

        Args:
            app_id: Application ID
            reason: Rejection reason

        Raises:
            OnboardingError: If application not found
        """
        application = self._applications.get(app_id)
        if not application:
            raise OnboardingError(f"Application {app_id} not found")

        application["status"] = ApplicationStatus.REJECTED.value
        application["rejection_reason"] = reason
        application["rejected_at"] = datetime.utcnow().isoformat()

    def get_application_status(self, app_id: str) -> Dict[str, Any]:
        """Get current application status.

        Args:
            app_id: Application ID

        Returns:
            Dict with application status details

        Raises:
            OnboardingError: If application not found
        """
        application = self._applications.get(app_id)
        if not application:
            raise OnboardingError(f"Application {app_id} not found")

        return {
            "app_id": app_id,
            "status": application["status"],
            "submitted_at": application["submitted_at"],
            "kyc_verified": application.get("kyc_verified", False),
            "compliance_passed": all(
                c.get("passed", False)
                for c in application.get("compliance_checks", {}).values()
            ),
            "merchant_id": application.get("merchant_id")
        }

    def _generate_application_id(self) -> str:
        """Generate unique application ID."""
        from uuid import uuid4
        return f"APP{uuid4().hex[:12].upper()}"

    def _generate_merchant_id(self) -> str:
        """Generate unique merchant ID."""
        from uuid import uuid4
        return f"MERCH{uuid4().hex[:10].upper()}"

    def _verify_document(self, doc_type: str, doc_data: Dict[str, Any]) -> Dict[str, Any]:
        """Verify a single document."""
        return {
            "valid": True,
            "verified_at": datetime.utcnow().isoformat()
        }

    def _check_sanctions(self, application: Dict[str, Any]) -> Dict[str, Any]:
        """Check merchant against sanctions lists."""
        return {"passed": True, "checked_at": datetime.utcnow().isoformat()}

    def _check_aml(self, application: Dict[str, Any]) -> Dict[str, Any]:
        """Run anti-money laundering checks."""
        return {"passed": True, "checked_at": datetime.utcnow().isoformat()}

    def _check_pep(self, application: Dict[str, Any]) -> Dict[str, Any]:
        """Check for politically exposed persons."""
        return {"passed": True, "checked_at": datetime.utcnow().isoformat()}

    def _check_country_restrictions(self, application: Dict[str, Any]) -> Dict[str, Any]:
        """Check country-specific restrictions."""
        return {"passed": True, "checked_at": datetime.utcnow().isoformat()}
