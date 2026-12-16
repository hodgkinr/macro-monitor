import unittest
from datetime import date

from macromonitor.calendar import parse_bea_schedule, parse_bls_ical, parse_fed_meetings, parse_fed_policy_history, parse_fed_target
from macromonitor.treasury import parse_treasury_xml


TREASURY = b'''<?xml version="1.0"?><feed xmlns="http://www.w3.org/2005/Atom"
 xmlns:m="http://schemas.microsoft.com/ado/2007/08/dataservices/metadata"
 xmlns:d="http://schemas.microsoft.com/ado/2007/08/dataservices"><entry><content>
 <m:properties><d:NEW_DATE>2026-12-15T00:00:00</d:NEW_DATE>
 <d:BC_3MONTH>4.25</d:BC_3MONTH><d:BC_2YEAR>4.10</d:BC_2YEAR>
 <d:BC_10YEAR>4.30</d:BC_10YEAR><d:BC_30YEAR />
 </m:properties></content></entry></feed>'''


class SourceParserTests(unittest.TestCase):
    def test_treasury_parser_keeps_missing_maturities_missing(self):
        rows = parse_treasury_xml(TREASURY)
        self.assertEqual(rows, [{"date": "2026-12-15", "yields": {"3M": 4.25, "2Y": 4.1, "10Y": 4.3}}])

    def test_treasury_parser_rejects_duplicate_dates(self):
        duplicated = TREASURY.replace(b"</feed>", TREASURY[TREASURY.find(b"<entry>"):TREASURY.find(b"</feed>")] + b"</feed>")
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            parse_treasury_xml(duplicated)

    def test_bea_schedule_selects_only_permitted_events(self):
        html = '''<table><tr><td class="scheduled-date"><div>December 23</div><small>8:30 AM</small></td>
          <td>GDP (Third Estimate), 3rd Quarter 2026</td></tr>
          <tr><td>December 23</td><td>Personal Income and Outlays, November 2026</td></tr>
          <tr><td>December 23</td><td>Corporate Profits</td></tr></table>'''
        events = parse_bea_schedule(html, date(2026, 12, 16))
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0]["date"], "2026-12-23")
        self.assertEqual(events[0]["timezone"], "America/New_York")
        self.assertEqual(events[1]["category"], "PCE")
        self.assertEqual(events[0]["name"], "GDP")
        self.assertIn("Third Estimate", events[0]["details"])

    def test_bls_ical_extracts_only_requested_releases(self):
        feed = """BEGIN:VCALENDAR
BEGIN:VEVENT
DTSTART;VALUE=DATE:20270113
SUMMARY:Consumer Price Index - December 2026
URL:https://www.bls.gov/news.release/cpi.htm
END:VEVENT
BEGIN:VEVENT
DTSTART;VALUE=DATE:20270114
SUMMARY:Other BLS release
END:VEVENT
BEGIN:VEVENT
DTSTART;TZID=America/New_York:20270115T083000
SUMMARY:Employment Situation for December 2026
END:VEVENT
END:VCALENDAR"""
        events = parse_bls_ical(feed, date(2027, 1, 1))
        self.assertEqual([e["name"] for e in events], ["CPI", "Employment Situation"])
        self.assertEqual(events[1]["time"], "8:30 AM")
        self.assertEqual(events[0]["url"], "https://www.bls.gov/news.release/cpi.htm")

    def test_bls_ical_skips_invalid_calendar_dates(self):
        feed = """BEGIN:VCALENDAR
BEGIN:VEVENT
DTSTART;VALUE=DATE:20270230
SUMMARY:Producer Price Index
END:VEVENT
END:VCALENDAR"""
        self.assertEqual(parse_bls_ical(feed, date(2027, 1, 1)), [])

    def test_fed_policy_history_parses_effective_ranges(self):
        html = '''<a id="2025" name="2025">&nbsp;</a><h4>2025</h4>
        <table><tr><th>Date</th><th>Increase</th><th>Decrease</th><th>Level (%)</th></tr>
        <tr><td>December 11</td><td>0</td><td>25</td><td>3.50-3.75</td></tr>
        <tr><td>January 1</td><td>0</td><td>0</td><td>4.25</td></tr></table>
        <a id="2024" name="2024">&nbsp;</a><h4>2024</h4>
        <table><tr><td>December 18</td><td>0</td><td>25</td><td>4.25-4.50</td></tr></table>'''
        rows = parse_fed_policy_history(html)
        self.assertEqual(rows[0]["date"], "2024-12-18")
        self.assertEqual(rows[0]["target"], {"lower": 4.25, "upper": 4.5})
        self.assertEqual(rows[-1]["target"], {"lower": 3.5, "upper": 3.75})

    def test_fed_parser_uses_second_meeting_day(self):
        html = '''<a id="1">2027 FOMC Meetings</a><div class="row fomc-meeting">
        <div class="fomc-meeting__month"><strong>January</strong></div>
        <div class="fomc-meeting__date">26-27</div></div><h4><a>2028 FOMC Meetings</a></h4>'''
        events = parse_fed_meetings(html, date(2027, 1, 1))
        self.assertEqual(events[0]["date"], "2027-01-27")
        self.assertEqual(events[0]["time"], "2:00 PM")
        self.assertEqual(events[1]["category"], "Minutes")
        self.assertEqual(events[1]["date"], "2027-02-17")

    def test_fed_target_parser_accepts_fractional_ranges(self):
        html = "<p>The Committee decided to maintain the target range for the federal funds rate at 3-1/2 to 3-3/4 percent.</p>"
        self.assertEqual(parse_fed_target(html), {"lower": 3.5, "upper": 3.75})

    def test_fed_target_parser_rejects_missing_ranges(self):
        with self.assertRaisesRegex(ValueError, "Could not parse"):
            parse_fed_target("<p>The target range for the federal funds rate remains in place.</p>")


if __name__ == "__main__":
    unittest.main()
