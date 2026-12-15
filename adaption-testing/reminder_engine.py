"""Standalone business logic for approved medication reminders.

The backend remains responsible for establishing professional approval. This
module only accepts an explicit ``verification_status == "approved"`` input;
it does not verify prescriptions, infer schedules, or make medical decisions.
Notification times are patient-selected local clock times, independent of the
professionally confirmed medication slots.

Generated timestamps are timezone-aware. Nonexistent or repeated local times
during unusual daylight-saving transitions are not specially resolved in this
initial implementation. Historical occurrences may be generated for past dates;
they must not automatically trigger notifications. The backend determines
notification delivery eligibility.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import date, datetime, time, timedelta
import hashlib
import json
import re
from typing import Any, Iterable, Mapping, Sequence
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


ALLOWED_SLOTS = {"morning", "afternoon", "evening", "night", "other"}
ALLOWED_STATUSES = {"pending", "completed", "skipped"}


class ReminderValidationError(ValueError):
    """Raised when reminder input is malformed or fails a business rule."""


class OccurrenceNotFoundError(KeyError):
    """Raised when an update refers to an occurrence that does not exist."""


def _required_text(value: Any, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ReminderValidationError(f"{field_name} must be a non-empty string")
    return value.strip()


def _parse_iso_date(value: Any, field_name: str) -> date:
    if not isinstance(value, str):
        raise ReminderValidationError(f"{field_name} must be an ISO date (YYYY-MM-DD)")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise ReminderValidationError(
            f"{field_name} must be a valid ISO date (YYYY-MM-DD)"
        ) from exc
    if parsed.isoformat() != value:
        raise ReminderValidationError(f"{field_name} must use YYYY-MM-DD format")
    return parsed


def _parse_notification_time(value: Any, field_name: str) -> time:
    if not isinstance(value, str) or not re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", value):
        raise ReminderValidationError(f"{field_name} must use 24-hour HH:MM format")
    hour, minute = (int(part) for part in value.split(":"))
    return time(hour, minute)


def validate_schedule(reminder_input: Mapping[str, Any]) -> None:
    """Validate a complete prescription and its patient reminder settings.

    Raises :class:`ReminderValidationError` with a useful message on any
    missing, malformed, unapproved, or inconsistent input. Returns ``None``
    when valid.
    """
    if not isinstance(reminder_input, Mapping):
        raise ReminderValidationError("reminder input must be a JSON object")
    prescription_id = _required_text(reminder_input.get("prescription_id"), "prescription_id")
    medicine_id = _required_text(reminder_input.get("medicine_id"), "medicine_id")
    if reminder_input.get("prescription_id") != prescription_id or reminder_input.get("medicine_id") != medicine_id:
        raise ReminderValidationError("prescription_id and medicine_id must not have surrounding whitespace")
    if reminder_input.get("verification_status") != "approved":
        raise ReminderValidationError("prescription must be professionally approved")

    schedule = reminder_input.get("schedule")
    if not isinstance(schedule, Mapping):
        raise ReminderValidationError("schedule must be an object")
    if schedule.get("type") != "daily_slots":
        raise ReminderValidationError("schedule.type must be 'daily_slots'")
    slots = schedule.get("confirmed_slots")
    if not isinstance(slots, list) or not slots:
        raise ReminderValidationError("schedule.confirmed_slots must be a non-empty list")
    if any(not isinstance(slot, str) or slot not in ALLOWED_SLOTS for slot in slots):
        raise ReminderValidationError("schedule.confirmed_slots contains an invalid medication slot")
    if len(set(slots)) != len(slots):
        raise ReminderValidationError("schedule.confirmed_slots must not contain duplicates")
    start_date = _parse_iso_date(schedule.get("start_date"), "schedule.start_date")
    end_date = _parse_iso_date(schedule.get("end_date"), "schedule.end_date")
    if end_date < start_date:
        raise ReminderValidationError("schedule.end_date must not precede schedule.start_date")

    reminders = reminder_input.get("reminders")
    if not isinstance(reminders, list) or not reminders:
        raise ReminderValidationError("reminders must be a non-empty list")
    reminder_ids: set[str] = set()
    confirmed = set(slots)
    for index, reminder in enumerate(reminders):
        prefix = f"reminders[{index}]"
        if not isinstance(reminder, Mapping):
            raise ReminderValidationError(f"{prefix} must be an object")
        reminder_id = _required_text(reminder.get("reminder_id"), f"{prefix}.reminder_id")
        if reminder_id in reminder_ids:
            raise ReminderValidationError("reminder_id values must be unique")
        if reminder.get("reminder_id") != reminder_id:
            raise ReminderValidationError(f"{prefix}.reminder_id must not have surrounding whitespace")
        reminder_ids.add(reminder_id)
        slot = reminder.get("slot")
        if not isinstance(slot, str) or slot not in ALLOWED_SLOTS:
            raise ReminderValidationError(f"{prefix}.slot is invalid")
        if slot not in confirmed:
            raise ReminderValidationError(f"{prefix}.slot is not in schedule.confirmed_slots")
        _parse_notification_time(reminder.get("notification_time"), f"{prefix}.notification_time")
        timezone_name = _required_text(reminder.get("timezone"), f"{prefix}.timezone")
        try:
            ZoneInfo(timezone_name)
        except (ZoneInfoNotFoundError, ValueError) as exc:
            raise ReminderValidationError(f"{prefix}.timezone must be a valid IANA timezone") from exc
        if not isinstance(reminder.get("enabled"), bool):
            raise ReminderValidationError(f"{prefix}.enabled must be a boolean")


def _occurrence_id(prescription_id: str, medicine_id: str, reminder_id: str,
                   occurrence_date: date, slot: str) -> str:
    """Return a stable ID scoped to the prescription, reminder, date, and slot."""
    identity = "|".join((prescription_id, medicine_id, reminder_id,
                         occurrence_date.isoformat(), slot))
    digest = hashlib.sha256(identity.encode("utf-8")).hexdigest()[:24]
    return f"occ_{digest}"


def prevent_duplicate_occurrences(
    occurrences: Iterable[Mapping[str, Any]],
    existing_occurrences: Iterable[Mapping[str, Any]] = (),
) -> list[dict[str, Any]]:
    """Merge occurrences by stable ID, preserving existing state on repeats.

    New IDs retain input order. If an ID already exists, its original record
    wins, so a completed/skipped status cannot be reset by regeneration.
    """
    merged: dict[str, dict[str, Any]] = {}
    for occurrence in existing_occurrences:
        if not isinstance(occurrence, Mapping) or not isinstance(occurrence.get("occurrence_id"), str) or not occurrence["occurrence_id"].strip():
            raise ReminderValidationError("existing occurrences must have non-empty occurrence_id values")
        occurrence_id = occurrence["occurrence_id"]
        if occurrence_id != occurrence_id.strip():
            raise ReminderValidationError("existing occurrence_id must not have surrounding whitespace")
        if occurrence_id in merged:
            raise ReminderValidationError(f"duplicate existing occurrence_id: {occurrence_id}")
        merged[occurrence_id] = deepcopy(dict(occurrence))
    new_ids: set[str] = set()
    for occurrence in occurrences:
        if not isinstance(occurrence, Mapping) or not isinstance(occurrence.get("occurrence_id"), str) or not occurrence["occurrence_id"].strip():
            raise ReminderValidationError("occurrences must have non-empty occurrence_id values")
        occurrence_id = occurrence["occurrence_id"]
        if occurrence_id != occurrence_id.strip():
            raise ReminderValidationError("occurrence_id must not have surrounding whitespace")
        if occurrence_id in new_ids:
            raise ReminderValidationError(f"duplicate occurrence_id in generated occurrences: {occurrence_id}")
        new_ids.add(occurrence_id)
        # Existing records, especially their completion status, take precedence.
        merged.setdefault(occurrence_id, deepcopy(dict(occurrence)))
    return list(merged.values())


def generate_occurrences(
    reminder_input: Mapping[str, Any],
    existing_occurrences: Iterable[Mapping[str, Any]] = (),
) -> list[dict[str, Any]]:
    """Generate one timezone-aware pending occurrence per enabled slot/date.

    The confirmed treatment dates are inclusive and bound generation, including
    expired courses: dates outside that approved range are never added. Pass
    previously stored occurrences to deduplicate regeneration while preserving
    their statuses.
    """
    validate_schedule(reminder_input)
    schedule = reminder_input["schedule"]
    first_day = _parse_iso_date(schedule["start_date"], "schedule.start_date")
    last_day = _parse_iso_date(schedule["end_date"], "schedule.end_date")
    prescription_id = reminder_input["prescription_id"].strip()
    medicine_id = reminder_input["medicine_id"].strip()
    generated: list[dict[str, Any]] = []
    for reminder in reminder_input["reminders"]:
        if not reminder["enabled"]:
            continue
        notification_time = _parse_notification_time(reminder["notification_time"], "notification_time")
        timezone = ZoneInfo(reminder["timezone"])
        day = first_day
        while day <= last_day:
            scheduled_at = datetime.combine(day, notification_time, tzinfo=timezone)
            generated.append({
                "occurrence_id": _occurrence_id(
                    prescription_id, medicine_id, reminder["reminder_id"], day, reminder["slot"]
                ),
                "reminder_id": reminder["reminder_id"],
                "prescription_id": prescription_id,
                "medicine_id": medicine_id,
                "slot": reminder["slot"],
                "scheduled_at": scheduled_at.isoformat(),
                "status": "pending",
            })
            day += timedelta(days=1)
    return prevent_duplicate_occurrences(generated, existing_occurrences)


def update_occurrence_status(
    occurrences: Sequence[Mapping[str, Any]],
    occurrence_id: str,
    status: str,
    *,
    updated_at: datetime | None = None,
    updated_by: str | None = None,
) -> list[dict[str, Any]]:
    """Return a copy with just the requested occurrence status updated.

    Statuses are ``pending``, ``completed``, and ``skipped``. Skipped records
    are tracking state only and do not imply any medical instruction.
    """
    if not isinstance(status, str) or status not in ALLOWED_STATUSES:
        raise ReminderValidationError(f"status must be one of: {', '.join(sorted(ALLOWED_STATUSES))}")
    if not isinstance(occurrence_id, str) or not occurrence_id.strip():
        raise ReminderValidationError("occurrence_id must be a non-empty string")
    if occurrence_id != occurrence_id.strip():
        raise ReminderValidationError("occurrence_id must not have surrounding whitespace")
    if updated_at is not None:
        if not isinstance(updated_at, datetime):
            raise ReminderValidationError("updated_at must be a datetime")
        if updated_at.tzinfo is None or updated_at.utcoffset() is None:
            raise ReminderValidationError("updated_at must be timezone-aware")
    if updated_by is not None:
        updated_by = _required_text(updated_by, "updated_by")
    if not isinstance(occurrences, Sequence) or isinstance(occurrences, (str, bytes)):
        raise ReminderValidationError("occurrences must be a sequence of occurrence objects")
    result: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    for index, item in enumerate(occurrences):
        if not isinstance(item, Mapping):
            raise ReminderValidationError(f"occurrences[{index}] must be an object")
        item_id = item.get("occurrence_id")
        if not isinstance(item_id, str) or not item_id.strip():
            raise ReminderValidationError(f"occurrences[{index}].occurrence_id must be non-empty")
        if item_id != item_id.strip():
            raise ReminderValidationError(
                f"occurrences[{index}].occurrence_id must not have surrounding whitespace"
            )
        if item_id in seen_ids:
            raise ReminderValidationError(f"duplicate occurrence_id: {item_id}")
        seen_ids.add(item_id)
        result.append(deepcopy(dict(item)))
    for occurrence in result:
        if occurrence.get("occurrence_id") == occurrence_id:
            occurrence["status"] = status
            if updated_at is not None:
                occurrence["updated_at"] = updated_at.isoformat()
            else:
                occurrence.pop("updated_at", None)
            if updated_by is not None:
                occurrence["updated_by"] = updated_by
            else:
                occurrence.pop("updated_by", None)
            return result
    raise OccurrenceNotFoundError(f"unknown occurrence_id: {occurrence_id}")


def load_reminder_data(json_text: str) -> dict[str, Any]:
    """Parse JSON input and validate its top-level object shape."""
    try:
        data = json.loads(json_text)
    except json.JSONDecodeError as exc:
        raise ReminderValidationError(f"invalid JSON: {exc.msg}") from exc
    if not isinstance(data, dict):
        raise ReminderValidationError("reminder JSON must contain an object")
    return data
