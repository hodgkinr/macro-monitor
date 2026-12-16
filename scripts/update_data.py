#!/usr/bin/env python3
"""Refresh public Treasury curves and official release dates."""

from __future__ import annotations

import json
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from macromonitor.calendar import fetch_events, update_policy
from macromonitor.treasury import update_dataset


def atomic_json(path: Path, value: dict) -> None:
    if path.exists():
        prior = json.loads(path.read_text())
        if prior.get("events") == value.get("events"):
            return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as stream:
        json.dump(value, stream, separators=(",", ":"))
        stream.write("\n")
        temp = Path(stream.name)
    temp.replace(path)


def main() -> int:
    try:
        update_dataset(ROOT / "data" / "treasury.json")
        print("Treasury data refreshed.")
    except Exception as exc:
        print(f"Treasury refresh failed; the last valid file was retained: {type(exc).__name__}: {exc}", file=sys.stderr)
        if not (ROOT / "data" / "treasury.json").exists():
            return 1
    try:
        atomic_json(ROOT / "data" / "events.json", fetch_events())
        print("Official calendar refreshed.")
    except Exception as exc:
        print(f"Calendar refresh failed; the last valid file was retained: {type(exc).__name__}: {exc}", file=sys.stderr)
        if not (ROOT / "data" / "events.json").exists():
            atomic_json(ROOT / "data" / "events.json", {"updatedAt": datetime.now(timezone.utc).isoformat(), "events": []})
    try:
        update_policy(ROOT / "data" / "policy.json")
        print("Federal Reserve policy rate refreshed.")
    except Exception as exc:
        print(f"Policy refresh failed; the last valid file was retained: {type(exc).__name__}: {exc}", file=sys.stderr)
        if not (ROOT / "data" / "policy.json").exists():
            atomic_json(ROOT / "data" / "policy.json", {"updatedAt": datetime.now(timezone.utc).isoformat(), "observations": []})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
