"""Compatibility import for tests and experiments.

The backend service is the single source of recommendation logic.
"""

from backend.services.recommendation_service import (
    ModelUnavailableError,
    recommend_presentation_mode,
)

__all__ = ["ModelUnavailableError", "recommend_presentation_mode"]
