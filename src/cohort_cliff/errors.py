"""Custom exception hierarchy for customer-cohort-profitability-cliff."""


class CohortCliffError(Exception):
    """Base exception for cohort unit-economics audit errors."""


class ConfigError(CohortCliffError):
    """Raised when policy configuration is missing or invalid."""


class CohortValidationError(CohortCliffError):
    """Raised when a cohort fixture fails schema validation."""
