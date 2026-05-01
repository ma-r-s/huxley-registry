"""Verify index.json is in sync with skills/*.json.

Every skills/<name>.json must have a corresponding entry in
index.json's `skills` array, and vice versa. The `name`, `version`,
`tier`, `tagline`, `categories`, `config_schema_present`, and
`platforms` fields must match between the index entry and the detail
file (the index is a summary view of the same data).

Run: `python scripts/check_index_sync.py`. Exits non-zero on
inconsistency.

Used by .github/workflows/validate.yml on every PR. Authors editing a
skill's detail JSON must also update its index entry; this script
catches the omission.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# Fields the index summary view must mirror exactly from the detail.
MIRRORED_FIELDS = (
    "namespace",
    "name",
    "display_name",
    "tagline",
    "version",
    "tier",
    "categories",
    "config_schema_present",
    "platforms",
)


def main() -> int:
    with (REPO / "index.json").open() as f:
        index = json.load(f)
    index_entries = {entry["name"]: entry for entry in index.get("skills", [])}

    skills_dir = REPO / "skills"
    detail_files = {p.stem: p for p in skills_dir.glob("*.json")}

    failures: list[str] = []

    # Every detail file appears in the index.
    for stem, path in sorted(detail_files.items()):
        with path.open() as f:
            detail = json.load(f)
        name = detail["name"]
        if name not in index_entries:
            failures.append(f"{path.name}: not listed in index.json")
            continue
        entry = index_entries[name]
        # Detail-pointer field on the index entry must point at this
        # file specifically (skills/<stem>.json).
        expected_detail = f"skills/{path.name}"
        if entry.get("detail") != expected_detail:
            failures.append(
                f"index.json[{name}]: detail={entry.get('detail')!r}, "
                f"expected {expected_detail!r}"
            )
        for field in MIRRORED_FIELDS:
            if entry.get(field) != detail.get(field):
                failures.append(
                    f"index.json[{name}]: {field} disagrees with skills/{path.name} "
                    f"({entry.get(field)!r} != {detail.get(field)!r})"
                )

    # Every index entry has a matching detail file.
    for name, entry in sorted(index_entries.items()):
        detail_path = entry.get("detail", "")
        if not detail_path.startswith("skills/"):
            failures.append(f"index.json[{name}]: detail field missing or malformed")
            continue
        stem = Path(detail_path).stem
        if stem not in detail_files:
            failures.append(
                f"index.json[{name}]: references {detail_path} which doesn't exist"
            )

    if failures:
        print("Index / detail disagreements:", file=sys.stderr)
        for f in failures:
            print(f"  - {f}", file=sys.stderr)
        return 1

    print(f"index.json in sync with {len(detail_files)} skill detail file(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
