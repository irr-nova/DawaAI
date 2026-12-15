
import json
from pathlib import Path
from jsonschema import validate, ValidationError


# Locate the shared prescription schema
SCHEMA_PATH = (
    Path(__file__).resolve().parent.parent
    / "shared"
    / "prescription_schema.json"
)


def load_prescription_schema():
    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        return json.load(file)


def validate_prescription(data):
    schema = load_prescription_schema()

    try:
        validate(instance=data, schema=schema)
        return True, "Prescription data is valid."

    except ValidationError as error:
        return False, error.message
