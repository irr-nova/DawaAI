"""Accessibility presentation recommendations for the visual interface.

The current implementation is a deterministic prototype baseline, not a trained
AI model and not a clinically validated recommendation. Its output changes only
the visual presentation mode; it never changes medication content or dosage.
Keep inference behind ``_infer_presentation_mode`` so a future Adaption model
can replace the baseline without changing the public function API.
"""

from __future__ import annotations


ICON_VISIBILITIES = {"clear", "too_small", "unclear"}
LAYOUT_DIFFICULTIES = {"comfortable", "too_crowded", "difficult_to_follow"}
PRESENTATION_MODES = {"standard", "large-icons", "simplified"}


class ModelUnavailableError(RuntimeError):
    """Raised when a configured inference model cannot complete a prediction."""


def _infer_presentation_mode(icon_visibility: str, layout_difficulty: str) -> str:
    """Run the deterministic prototype baseline; no trained model is used."""
    if layout_difficulty in {"too_crowded", "difficult_to_follow"}:
        return "simplified"
    if icon_visibility == "too_small":
        return "large-icons"
    if icon_visibility == "clear" and layout_difficulty == "comfortable":
        return "standard"
    # Unclear icons without a specific corrective signal: simplify the layout.
    return "simplified"


def recommend_presentation_mode(
    icon_visibility: str,
    layout_difficulty: str,
) -> str:
    """Select a visual mode from validated accessibility feedback.

    This deterministic prototype preference is not clinically validated. A
    future model may raise ``ModelUnavailableError`` when genuine inference
    cannot complete; callers can handle that condition explicitly.
    """
    if not isinstance(icon_visibility, str) or icon_visibility not in ICON_VISIBILITIES:
        raise ValueError(
            "icon_visibility must be one of: clear, too_small, unclear"
        )
    if not isinstance(layout_difficulty, str) or layout_difficulty not in LAYOUT_DIFFICULTIES:
        raise ValueError(
            "layout_difficulty must be one of: comfortable, too_crowded, difficult_to_follow"
        )

    mode = _infer_presentation_mode(icon_visibility, layout_difficulty)
    if not isinstance(mode, str) or mode not in PRESENTATION_MODES:
        raise ModelUnavailableError("presentation inference returned an invalid mode")
    return mode
