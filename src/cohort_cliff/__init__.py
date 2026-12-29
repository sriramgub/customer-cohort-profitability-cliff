"""Customer cohort unit economics, LTV:CAC, payback cliff, and SQLite parity auditor."""

from cohort_cliff.config import CohortPolicy, load_policy
from cohort_cliff.engine import run_cohort_audit
from cohort_cliff.models import (
    CohortDiffReport,
    CohortFault,
    CohortMonth,
    CohortScorecard,
    PortfolioSummary,
)

__all__ = [
    "CohortDiffReport",
    "CohortFault",
    "CohortMonth",
    "CohortPolicy",
    "CohortScorecard",
    "PortfolioSummary",
    "load_policy",
    "run_cohort_audit",
]
__version__ = "1.0.0"
