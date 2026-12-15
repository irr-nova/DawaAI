"""Synthetic unit tests for the independent reminder engine."""

import json
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import unittest

from reminder_engine import (
    OccurrenceNotFoundError,
    ReminderValidationError,
    generate_occurrences,
    load_reminder_data,
    prevent_duplicate_occurrences,
    update_occurrence_status,
    validate_schedule,
)


def make_input() -> dict:
    return {
        "prescription_id": "rx_test_001",
        "medicine_id": "med_test_001",
        "verification_status": "approved",
        "schedule": {
            "type": "daily_slots",
            "confirmed_slots": ["morning", "night"],
            "start_date": "2026-12-15",
            "end_date": "2026-12-16",
        },
        "reminders": [
            {"reminder_id": "rem_morning", "slot": "morning", "notification_time": "08:00",
             "timezone": "Asia/Kolkata", "enabled": True},
            {"reminder_id": "rem_night", "slot": "night", "notification_time": "20:00",
             "timezone": "Asia/Kolkata", "enabled": True},
        ],
    }


class ValidationTests(unittest.TestCase):
    def test_approved_is_accepted(self):
        self.assertIsNone(validate_schedule(make_input()))

    def assert_invalid(self, data):
        with self.assertRaises(ReminderValidationError):
            validate_schedule(data)

    def test_unapproved_is_rejected(self):
        data = make_input(); data["verification_status"] = "pending"
        self.assert_invalid(data)

    def test_invalid_schedule_type_is_rejected(self):
        data = make_input(); data["schedule"]["type"] = "as_needed"
        self.assert_invalid(data)

    def test_missing_prescription_id_is_rejected(self):
        data = make_input(); del data["prescription_id"]
        self.assert_invalid(data)

    def test_missing_medicine_id_is_rejected(self):
        data = make_input(); del data["medicine_id"]
        self.assert_invalid(data)

    def test_invalid_date_format_is_rejected(self):
        data = make_input(); data["schedule"]["start_date"] = "15-12-2026"
        self.assert_invalid(data)

    def test_end_before_start_is_rejected(self):
        data = make_input(); data["schedule"]["end_date"] = "2026-12-14"
        self.assert_invalid(data)

    def test_invalid_notification_time_is_rejected(self):
        data = make_input(); data["reminders"][0]["notification_time"] = "8am"
        self.assert_invalid(data)

    def test_invalid_timezone_is_rejected(self):
        data = make_input(); data["reminders"][0]["timezone"] = "Mars/Olympus"
        self.assert_invalid(data)

    def test_unconfirmed_slot_is_rejected(self):
        data = make_input(); data["reminders"][0]["slot"] = "afternoon"
        self.assert_invalid(data)

    def test_duplicate_reminder_ids_are_rejected(self):
        data = make_input(); data["reminders"][1]["reminder_id"] = "rem_morning"
        self.assert_invalid(data)

    def test_identifiers_with_surrounding_whitespace_are_rejected(self):
        for field in ("prescription_id", "medicine_id"):
            data = make_input(); data[field] = f" {data[field]} "
            self.assert_invalid(data)
        data = make_input(); data["reminders"][0]["reminder_id"] = " rem_morning "
        self.assert_invalid(data)

    def test_invalid_slot_is_rejected(self):
        data = make_input(); data["reminders"][0]["slot"] = "as_needed"
        self.assert_invalid(data)


class OccurrenceGenerationTests(unittest.TestCase):
    def test_morning_generates_one_per_inclusive_date(self):
        data = make_input()
        data["schedule"]["confirmed_slots"] = ["morning"]
        data["reminders"] = [data["reminders"][0]]
        occurrences = generate_occurrences(data)
        self.assertEqual(len(occurrences), 2)
        self.assertTrue(all(item["slot"] == "morning" for item in occurrences))
        self.assertEqual(occurrences[0]["scheduled_at"], "2026-12-15T08:00:00+05:30")

    def test_morning_and_night_generate_separate_occurrences(self):
        occurrences = generate_occurrences(make_input())
        self.assertEqual(len(occurrences), 4)
        self.assertEqual({item["slot"] for item in occurrences}, {"morning", "night"})

    def test_start_and_end_dates_are_inclusive_and_no_later_date(self):
        occurrences = generate_occurrences(make_input())
        timestamps = [item["scheduled_at"] for item in occurrences]
        self.assertTrue(any(value.startswith("2026-12-15") for value in timestamps))
        self.assertTrue(any(value.startswith("2026-12-16") for value in timestamps))
        self.assertFalse(any(value.startswith("2026-12-17") for value in timestamps))

    def test_disabled_reminders_are_not_generated(self):
        data = make_input()
        data["reminders"].append({"reminder_id": "rem_off", "slot": "night",
                                  "notification_time": "21:00", "timezone": "Asia/Kolkata",
                                  "enabled": False})
        occurrences = generate_occurrences(data)
        self.assertNotIn("rem_off", {item["reminder_id"] for item in occurrences})

    def test_timezone_is_preserved_and_timestamps_are_aware(self):
        occurrence = generate_occurrences(make_input())[0]
        parsed = datetime.fromisoformat(occurrence["scheduled_at"])
        self.assertIsNotNone(parsed.tzinfo)
        self.assertEqual(parsed.utcoffset().total_seconds(), 19800)

    def test_every_occurrence_has_unique_id(self):
        occurrences = generate_occurrences(make_input())
        ids = [item["occurrence_id"] for item in occurrences]
        self.assertEqual(len(ids), len(set(ids)))

    def test_expired_course_stays_bounded_by_approved_dates(self):
        data = make_input()
        data["schedule"]["start_date"] = "2020-01-01"
        data["schedule"]["end_date"] = "2020-01-01"
        occurrences = generate_occurrences(data)
        self.assertEqual(len(occurrences), 2)
        self.assertTrue(all(item["scheduled_at"].startswith("2020-01-01") for item in occurrences))


class CompletionTrackingTests(unittest.TestCase):
    def setUp(self):
        self.occurrences = generate_occurrences(make_input())

    def test_initial_status_is_pending(self):
        self.assertTrue(all(item["status"] == "pending" for item in self.occurrences))

    def test_status_can_be_changed_and_reset(self):
        occurrence_id = self.occurrences[0]["occurrence_id"]
        completed = update_occurrence_status(self.occurrences, occurrence_id, "completed")
        self.assertEqual(completed[0]["status"], "completed")
        skipped = update_occurrence_status(completed, occurrence_id, "skipped")
        self.assertEqual(skipped[0]["status"], "skipped")
        pending = update_occurrence_status(skipped, occurrence_id, "pending")
        self.assertEqual(pending[0]["status"], "pending")

    def test_invalid_status_is_rejected(self):
        with self.assertRaises(ReminderValidationError):
            update_occurrence_status(self.occurrences, self.occurrences[0]["occurrence_id"], "missed")

    def test_non_string_status_is_rejected(self):
        for invalid_status in (None, 1, [], {}):
            with self.subTest(status=invalid_status):
                with self.assertRaises(ReminderValidationError):
                    update_occurrence_status(self.occurrences, self.occurrences[0]["occurrence_id"], invalid_status)

    def test_malformed_occurrence_collection_entries_are_rejected(self):
        for malformed in ([None], ["not-an-object"], [{"status": "pending"}], [{"occurrence_id": "  "}]):
            with self.subTest(malformed=malformed):
                with self.assertRaises(ReminderValidationError):
                    update_occurrence_status(malformed, "anything", "completed")

    def test_occurrence_record_ids_with_leading_or_trailing_whitespace_are_rejected(self):
        valid_id = self.occurrences[0]["occurrence_id"]
        for padded_id in (f" {valid_id}", f"{valid_id} "):
            with self.subTest(occurrence_id=padded_id):
                records = [dict(self.occurrences[0], occurrence_id=padded_id)]
                with self.assertRaises(ReminderValidationError):
                    update_occurrence_status(records, valid_id, "completed")

    def test_duplicate_occurrence_ids_are_rejected_before_update(self):
        duplicate_records = [deepcopy(self.occurrences[0]), deepcopy(self.occurrences[0])]
        with self.assertRaises(ReminderValidationError):
            update_occurrence_status(duplicate_records, self.occurrences[0]["occurrence_id"], "completed")

    def test_unknown_occurrence_is_rejected(self):
        with self.assertRaises(OccurrenceNotFoundError):
            update_occurrence_status(self.occurrences, "unknown", "completed")

    def test_updating_one_occurrence_does_not_modify_another(self):
        first_id, second_id = [item["occurrence_id"] for item in self.occurrences[:2]]
        changed = update_occurrence_status(self.occurrences, first_id, "completed")
        second = next(item for item in changed if item["occurrence_id"] == second_id)
        self.assertEqual(second["status"], "pending")
        self.assertEqual(self.occurrences[0]["status"], "pending")  # input was not mutated

    def test_update_metadata_requires_aware_timestamp(self):
        with self.assertRaises(ReminderValidationError):
            update_occurrence_status(self.occurrences, self.occurrences[0]["occurrence_id"],
                                     "completed", updated_at=datetime(2026, 12, 15))

    def test_occurrence_id_with_surrounding_whitespace_is_rejected(self):
        with self.assertRaises(ReminderValidationError):
            update_occurrence_status(self.occurrences, f" {self.occurrences[0]['occurrence_id']} ", "completed")

    def test_invalid_updated_by_is_rejected_before_copying_records(self):
        with self.assertRaises(ReminderValidationError):
            update_occurrence_status(self.occurrences, self.occurrences[0]["occurrence_id"],
                                     "completed", updated_by="  ")
        self.assertEqual(self.occurrences[0]["status"], "pending")

    def test_invalid_updated_at_is_rejected_before_copying_records(self):
        with self.assertRaises(ReminderValidationError):
            update_occurrence_status(self.occurrences, self.occurrences[0]["occurrence_id"],
                                     "completed", updated_at="not a datetime")
        self.assertEqual(self.occurrences[0]["status"], "pending")

    def test_update_metadata_requires_datetime(self):
        for invalid_timestamp in ("2026-12-15T08:00:00Z", 123, object()):
            with self.subTest(updated_at=type(invalid_timestamp).__name__):
                with self.assertRaises(ReminderValidationError):
                    update_occurrence_status(self.occurrences, self.occurrences[0]["occurrence_id"],
                                             "completed", updated_at=invalid_timestamp)


class DuplicatePreventionTests(unittest.TestCase):
    def test_regeneration_returns_no_duplicate_ids(self):
        data = make_input()
        first = generate_occurrences(data)
        repeated = generate_occurrences(data, existing_occurrences=first)
        self.assertEqual(len(repeated), len(first))
        self.assertEqual(len({item["occurrence_id"] for item in repeated}), len(repeated))

    def test_regeneration_preserves_existing_completed_status(self):
        data = make_input()
        first = generate_occurrences(data)
        completed = update_occurrence_status(first, first[0]["occurrence_id"], "completed")
        regenerated = generate_occurrences(data, existing_occurrences=completed)
        by_id = {item["occurrence_id"]: item for item in regenerated}
        self.assertEqual(by_id[first[0]["occurrence_id"]]["status"], "completed")
        self.assertEqual(by_id[first[1]["occurrence_id"]]["status"], "pending")

    def test_deduplication_preserves_existing_record(self):
        original = {"occurrence_id": "same", "status": "completed"}
        fresh = {"occurrence_id": "same", "status": "pending"}
        self.assertEqual(prevent_duplicate_occurrences([fresh], [original]), [original])

    def test_whitespace_occurrence_ids_are_rejected(self):
        padded = {"occurrence_id": " same ", "status": "pending"}
        with self.assertRaises(ReminderValidationError):
            prevent_duplicate_occurrences([], [padded])
        with self.assertRaises(ReminderValidationError):
            prevent_duplicate_occurrences([padded])

    def test_duplicate_existing_records_are_rejected(self):
        records = [{"occurrence_id": "same", "status": "completed"},
                   {"occurrence_id": "same", "status": "pending"}]
        with self.assertRaises(ReminderValidationError):
            prevent_duplicate_occurrences([], records)

    def test_duplicate_generated_records_are_rejected(self):
        records = [{"occurrence_id": "same", "status": "pending"},
                   {"occurrence_id": "same", "status": "pending"}]
        with self.assertRaises(ReminderValidationError):
            prevent_duplicate_occurrences(records)



class SampleDataTests(unittest.TestCase):
    def test_sample_json_parses_and_valid_cases_validate(self):
        path = Path(__file__).with_name("sample_reminder_data.json")
        data = load_reminder_data(path.read_text(encoding="utf-8"))
        self.assertEqual(len(data["valid_cases"]), 2)
        for case in data["valid_cases"]:
            validate_schedule(case)
        for case in data["invalid_cases"].values():
            with self.assertRaises(ReminderValidationError):
                validate_schedule(case)
        json.dumps(data)  # ensure all values remain JSON-serializable


if __name__ == "__main__":
    unittest.main()
