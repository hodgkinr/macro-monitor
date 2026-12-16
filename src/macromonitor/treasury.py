"""Fetch and validate the Treasury's official daily par yield curve feed."""

from __future__ import annotations

import json
import os
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date, datetime, timezone
from pathlib import Path

ATOM = "http://www.w3.org/2005/Atom"
META = "http://schemas.microsoft.com/ado/2007/08/dataservices/metadata"
DATA = "http://schemas.microsoft.com/ado/2007/08/dataservices"
MATURITIES = {
    "BC_1MONTH": "1M", "BC_1_5MONTH": "1.5M", "BC_2MONTH": "2M",
    "BC_3MONTH": "3M", "BC_4MONTH": "4M", "BC_6MONTH": "6M",
    "BC_1YEAR": "1Y", "BC_2YEAR": "2Y", "BC_3YEAR": "3Y",
    "BC_5YEAR": "5Y", "BC_7YEAR": "7Y", "BC_10YEAR": "10Y",
    "BC_20YEAR": "20Y", "BC_30YEAR": "30Y",
}
SOURCE = "https://home.treasury.gov/resource-center/data-chart-center/interest-rates"


def parse_treasury_xml(payload: bytes) -> list[dict]:
    """Parse a Treasury annual XML feed; nulls and absent tenors stay absent."""
    root = ET.fromstring(payload)
    rows: dict[str, dict] = {}
    for entry in root.findall(f"{{{ATOM}}}entry"):
        props = entry.find(f"{{{ATOM}}}content/{{{META}}}properties")
        if props is None:
            raise ValueError("Treasury entry is missing its properties")
        raw_date = props.findtext(f"{{{DATA}}}NEW_DATE")
        if not raw_date:
            raise ValueError("Treasury entry is missing NEW_DATE")
        day = date.fromisoformat(raw_date[:10]).isoformat()
        values = {}
        for key, label in MATURITIES.items():
            node = props.find(f"{{{DATA}}}{key}")
            raw = node.text.strip() if node is not None and node.text else ""
            if raw:
                value = float(raw)
                if not (-5 <= value <= 30):
                    raise ValueError(f"Unexpected Treasury yield for {label}: {value}")
                values[label] = value
        if values:
            if day in rows:
                raise ValueError(f"Duplicate Treasury observation date: {day}")
            rows[day] = {"date": day, "yields": values}
    if not rows:
        raise ValueError("Treasury feed contained no yield observations")
    return [rows[day] for day in sorted(rows)]


def fetch_year(year: int) -> list[dict]:
    url = ("https://home.treasury.gov/resource-center/data-chart-center/interest-rates/"
           f"pages/xml?data=daily_treasury_yield_curve&field_tdr_date_value={year}")
    request = urllib.request.Request(url, headers={"User-Agent": "MacroMonitor/1.0 (personal dashboard)"})
    with urllib.request.urlopen(request, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f"Treasury returned HTTP {response.status} for {year}")
        return parse_treasury_xml(response.read())


def update_dataset(path: Path, years: int = 3) -> bool:
    """Merge recent years with the last good file and atomically replace it."""
    today = datetime.now(timezone.utc).date()
    incoming = []
    for year in range(today.year - years + 1, today.year + 1):
        incoming.extend(fetch_year(year))
    previous = {}
    previous_document = None
    if path.exists():
        previous_document = json.loads(path.read_text())
        for row in previous_document.get("observations", []):
            previous[row["date"]] = row
    before = [previous[k] for k in sorted(previous)]
    for row in incoming:
        previous[row["date"]] = row
    observations = [previous[k] for k in sorted(previous)]
    if not observations:
        raise ValueError("No valid Treasury observations are available")
    if previous_document and observations == before:
        return False
    dataset = {
        "source": SOURCE,
        "unit": "percent per annum, Treasury par yields",
        "updatedAt": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "latestObservation": observations[-1]["date"],
        "observations": observations,
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temp_name = tempfile.mkstemp(dir=path.parent, prefix=f".{path.name}.")
    try:
        with os.fdopen(fd, "w") as handle:
            json.dump(dataset, handle, separators=(",", ":"))
            handle.write("\n")
        os.replace(temp_name, path)
    except Exception:
        if os.path.exists(temp_name):
            os.unlink(temp_name)
        raise
    return True
