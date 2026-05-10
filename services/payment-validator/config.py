"""Payment validator configuration."""

ALLOWED_COUNTRY_CODES = [
    "US", "CA", "MX",
    "GB", "FR", "DE", "IT", "ES", "NL", "BE", "SE", "NO", "DK",
    "FI", "IE", "PT", "GR", "PL", "CZ", "EE",
    "CH", "AT", "LU", "IS",
]

MAX_TRANSACTION_AMOUNT = 50000.00
MIN_TRANSACTION_AMOUNT = 0.01

MAX_REQUESTS_PER_MINUTE = 1000

VALIDATOR_VERSION = "2.4.1"
ENABLE_STRICT_VALIDATION = True
