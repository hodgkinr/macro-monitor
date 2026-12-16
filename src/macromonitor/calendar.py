"""Small parsers for the official BEA release and Federal Reserve meeting pages."""

from __future__ import annotations

import re
import urllib.request
import json
import tempfile
from datetime import date, datetime
from html import unescape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin

BEA_URL = "https://www.bea.gov/news/schedule"
FED_URL = "https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"
MONTHS = {name: i for i, name in enumerate(("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"), 1)}


def _get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "MacroMonitor/1.0 (personal dashboard)"})
    with urllib.request.urlopen(req, timeout=30) as response:
        if response.status != 200:
            raise RuntimeError(f"Official calendar returned HTTP {response.status}")
        return response.read().decode("utf-8", "replace")


class _Rows(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows: list[list[str]] = []
        self.row: list[str] | None = None
        self.cell: list[str] | None = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag in ("td", "th") and self.row is not None:
            self.cell = []
        elif tag == "br" and self.cell is not None:
            self.cell.append(" ")

    def handle_data(self, data):
        if self.cell is not None:
            self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.row is not None and self.cell is not None:
            self.row.append(" ".join(" ".join(self.cell).split()))
            self.cell = None
        elif tag == "tr" and self.row is not None:
            self.rows.append(self.row)
            self.row = None


def parse_bea_schedule(html: str, today: date | None = None) -> list[dict]:
    """Extract scheduled GDP and personal-income/PCE releases from BEA rows."""
    today = today or date.today()
    parser = _Rows()
    parser.feed(html)
    events = []
    for row in parser.rows:
        text = " ".join(row)
        if not re.search(r"\bGDP\b|Gross Domestic Product|Personal Income and Outlays", text, re.I):
            continue
        date_cell = next((cell for cell in row if re.search(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2}\b", cell)), "")
        match = re.search(r"\b(January|February|March|April|May|June|July|August|September|October|November|December)\s+(\d{1,2})\b", date_cell)
        if not match:
            continue
        month, day = MONTHS[match.group(1)], int(match.group(2))
        year_match = re.search(r"\b20\d{2}\b", text)
        year = int(year_match.group()) if year_match else today.year
        try:
            event_date = date(year, month, day)
        except ValueError:
            continue
        if event_date < today:
            continue
        title = next((cell for cell in row if re.search(r"\bGDP\b|Gross Domestic Product|Personal Income and Outlays", cell, re.I)), "")
        if not title:
            continue
        name = "PCE: Personal Income and Outlays" if re.search(r"Personal Income and Outlays", title, re.I) else title
        time = re.search(r"\b\d{1,2}:\d{2}\s*(?:AM|PM)\b", text, re.I)
        events.append({"date": event_date.isoformat(), "name": name, "category": "PCE" if name.startswith("PCE:") else "GDP", "time": time.group().upper() if time else None, "timezone": "America/New_York", "source": "Bureau of Economic Analysis", "url": BEA_URL})
    return events


def parse_fed_meetings(html: str, today: date | None = None) -> list[dict]:
    """Extract the second day of each scheduled FOMC meeting (decision day)."""
    today = today or date.today()
    events = []
    for year_match in re.finditer(r'<a[^>]*>\s*(20\d{2}) FOMC Meetings\s*</a>', html):
        year = int(year_match.group(1))
        next_heading = re.search(r'<h4><a[^>]*>\s*20\d{2} FOMC Meetings', html[year_match.end():])
        end = year_match.end() + next_heading.start() if next_heading else min(len(html), year_match.end() + 12000)
        section = html[year_match.end():end]
        for month, days in re.findall(r'fomc-meeting__month[^>]*>\s*<strong>([^<]+)</strong>.*?fomc-meeting__date[^>]*>\s*([\d-]+)', section, re.S):
            pieces = [int(x) for x in days.split("-")]
            month_num = MONTHS.get(unescape(month.strip()))
            if not month_num:
                continue
            try:
                meeting_date = date(year, month_num, pieces[-1])
            except ValueError:
                continue
            if meeting_date < today:
                continue
            events.append({"date": meeting_date.isoformat(), "name": "FOMC policy decision", "category": "FOMC", "time": "2:00 PM", "timezone": "America/New_York", "source": "Federal Reserve", "url": FED_URL})
    return events


def _rate(token: str) -> float:
    if "-" not in token:
        return float(token)
    whole, fraction = token.split("-", 1)
    numerator, denominator = fraction.split("/", 1)
    return float(whole) + float(numerator) / float(denominator)


def parse_fed_target(statement_html: str) -> dict:
    """Read the latest target range in a Fed decision statement."""
    text = unescape(re.sub(r"<[^>]+>", " ", statement_html))
    marker = re.search(r"target range for the federal funds rate", text, re.I)
    if not marker:
        raise ValueError("Fed statement does not describe the target range")
    range_match = re.search(r"(\d+(?:-\d+/\d+)?(?:\.\d+)?)\s+to\s+(\d+(?:-\d+/\d+)?(?:\.\d+)?)\s+percent", text[marker.end():marker.end()+500], re.I)
    if not range_match:
        raise ValueError("Could not parse the target range from the Fed statement")
    lower, upper = _rate(range_match.group(1)), _rate(range_match.group(2))
    if lower < 0 or upper <= lower or upper - lower > 1:
        raise ValueError("Invalid federal funds target range")
    return {"lower": lower, "upper": upper}


def fetch_fed_target(today: date | None = None) -> dict:
    today = today or datetime.now().date()
    calendar = _get(FED_URL)
    releases = []
    for href, raw_date in re.findall(r'href=["\']([^"\']*monetary(20\d{6})a\.htm)["\']', calendar, re.I):
        try:
            stamp = date(int(raw_date[:4]), int(raw_date[4:6]), int(raw_date[6:8]))
        except ValueError:
            continue
        if stamp <= today:
            releases.append((stamp, urljoin(FED_URL, href)))
    if not releases:
        raise ValueError("No published FOMC statements were found")
    stamp, statement_url = max(releases)
    statement = _get(statement_url)
    return {"date": stamp.isoformat(), "target": parse_fed_target(statement), "source": statement_url}


def update_policy(path: Path) -> dict:
    latest = fetch_fed_target()
    observations = {}
    previous = {}
    if path.exists():
        previous = json.loads(path.read_text())
        observations.update({row["date"]: row for row in previous.get("observations", [])})
    observations[latest["date"]] = latest
    history = [observations[k] for k in sorted(observations)]
    unchanged = previous.get("date") == latest["date"] and previous.get("target") == latest["target"] and previous.get("observations") == history
    document = {"updatedAt": previous.get("updatedAt") if unchanged else datetime.now().astimezone().isoformat(timespec="seconds"), "date": latest["date"], "target": latest["target"], "source": latest["source"], "observations": history}
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as stream:
        json.dump(document, stream, separators=(",", ":"))
        stream.write("\n")
        temp = Path(stream.name)
    temp.replace(path)
    return document


def fetch_events(today: date | None = None) -> dict:
    today = today or datetime.now().date()
    events = parse_fed_meetings(_get(FED_URL), today)
    try:
        events.extend(parse_bea_schedule(_get(BEA_URL), today))
    except Exception:
        # Continue with the independent Fed schedule when BEA is temporarily unavailable.
        pass
    events.sort(key=lambda item: (item["date"], item["name"]))
    return {"updatedAt": datetime.now().astimezone().isoformat(timespec="seconds"), "events": events}
