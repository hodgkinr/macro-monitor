import unittest
from datetime import date

from macromonitor.calendar import parse_bea_schedule, parse_fed_meetings, parse_fed_target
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

    def test_fed_parser_uses_second_meeting_day(self):
        html = '''<a id="1">2027 FOMC Meetings</a><div class="row fomc-meeting">
        <div class="fomc-meeting__month"><strong>January</strong></div>
        <div class="fomc-meeting__date">26-27</div></div><h4><a>2028 FOMC Meetings</a></h4>'''
        events = parse_fed_meetings(html, date(2027, 1, 1))
        self.assertEqual(events[0]["date"], "2027-01-27")
        self.assertEqual(events[0]["time"], "2:00 PM")

    def test_fed_target_parser_accepts_fractional_ranges(self):
        html = "<p>The Committee decided to maintain the target range for the federal funds rate at 3-1/2 to 3-3/4 percent.</p>"
        self.assertEqual(parse_fed_target(html), {"lower": 3.5, "upper": 3.75})

    def test_fed_target_parser_rejects_missing_ranges(self):
        with self.assertRaisesRegex(ValueError, "Could not parse"):
            parse_fed_target("<p>The target range for the federal funds rate remains in place.</p>")


if __name__ == "__main__":
    unittest.main()
