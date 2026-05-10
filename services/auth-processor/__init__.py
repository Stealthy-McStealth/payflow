"""Auth processor service."""

from .auth import MerchantAuthProcessor, AuthorizationError

__all__ = ["MerchantAuthProcessor", "AuthorizationError"]
