"""Validate every skills/*.json against schema.json.

Run: `python scripts/validate.py`. Exits non-zero on the first violation
with a readable error pointing at the file + JSON path.

Used by .github/workflows/validate.yml on every PR.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import jsonschema

REPO = Path(__file__).resolve().parent.parent


def main() -> int:
    schema_path = REPO / "schema.json"
    with schema_path.open() as f:
        schema = json.load(f)

    validator = jsonschema.Draft202012Validator(schema)
    skills_dir = REPO / "skills"
    files = sorted(skills_dir.glob("*.json"))
    if not files:
        print("ERROR: no skills/*.json files found.", file=sys.stderr)
        return 1

    failures = 0
    for path in files:
        with path.open() as f:
            data = json.load(f)
        errors = sorted(validator.iter_errors(data), key=lambda e: e.path)
        if not errors:
            print(f"  OK   {path.relative_to(REPO)}")
            continue
        failures += 1
        print(f"  FAIL {path.relative_to(REPO)}")
        for err in errors:
            jp = "/".join(str(p) for p in err.absolute_path) or "<root>"
            print(f"       at {jp}: {err.message}")

    print()
    if failures:
        print(f"{failures} skill(s) failed validation.", file=sys.stderr)
        return 1
    print(f"All {len(files)} skills valid.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
