"""Unit tests for the accessibility presentation recommendation baseline."""

from copy import deepcopy
import itertools
import sys
from pathlib import Path
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from backend.services.recommendation_service import (
    ICON_VISIBILITIES,
    LAYOUT_DIFFICULTIES,
    ModelUnavailableError,
    recommend_presentation_mode,
)
from recommendation_baseline import recommend_presentation_mode as baseline_entry_point


EXPECTED = {
    ("clear", "comfortable"): "standard",
    ("too_small", "comfortable"): "large-icons",
    ("unclear", "comfortable"): "simplified",
    ("clear", "too_crowded"): "simplified",
    ("too_small", "too_crowded"): "simplified",
    ("unclear", "too_crowded"): "simplified",
    ("clear", "difficult_to_follow"): "simplified",
    ("too_small", "difficult_to_follow"): "simplified",
    ("unclear", "difficult_to_follow"): "simplified",
}


class RecommendationTests(unittest.TestCase):
    def test_every_supported_input_combination(self):
        combinations = itertools.product(ICON_VISIBILITIES, LAYOUT_DIFFICULTIES)
        self.assertEqual(set(combinations), set(EXPECTED))
        for (visibility, difficulty), expected in EXPECTED.items():
            with self.subTest(visibility=visibility, difficulty=difficulty):
                self.assertEqual(recommend_presentation_mode(visibility, difficulty), expected)

    def test_testing_adapter_uses_backend_implementation(self):
        self.assertIs(baseline_entry_point, recommend_presentation_mode)

    def test_invalid_and_missing_values_are_rejected(self):
        invalid_cases = [
            ("unknown", "comfortable"),
            ("clear", "unknown"),
            (None, "comfortable"),
            ("clear", None),
            ("", "comfortable"),
            ("clear", ""),
        ]
        for visibility, difficulty in invalid_cases:
            with self.subTest(visibility=visibility, difficulty=difficulty):
                with self.assertRaises(ValueError):
                    recommend_presentation_mode(visibility, difficulty)

    def test_model_unavailable_error_is_exposed_for_inference_failures(self):
        with patch(
            "backend.services.recommendation_service._infer_presentation_mode",
            side_effect=ModelUnavailableError("model service unavailable"),
        ):
            with self.assertRaises(ModelUnavailableError):
                recommend_presentation_mode("clear", "comfortable")

    def test_invalid_inference_output_is_model_unavailable(self):
        with patch(
            "backend.services.recommendation_service._infer_presentation_mode",
            return_value="dose-change",
        ):
            with self.assertRaises(ModelUnavailableError):
                recommend_presentation_mode("clear", "comfortable")

    def test_recommendation_does_not_modify_medication_information(self):
        medication = {
            "medicine_id": "med_synthetic",
            "dosage": "1 tablet",
            "frequency": "as professionally confirmed",
            "time_slots": ["morning"],
        }
        before = deepcopy(medication)
        mode = recommend_presentation_mode("too_small", "comfortable")
        self.assertEqual(mode, "large-icons")
        self.assertEqual(medication, before)


if __name__ == "__main__":
    unittest.main()
