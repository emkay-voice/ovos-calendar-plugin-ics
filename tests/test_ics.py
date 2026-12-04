from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from ovos_calendar_plugin_ics import IcsSource, calendar_id, normal_url
from ovos_phal_plugin_calendar import times
from ovos_phal_plugin_calendar.manager import Manager
from ovos_phal_plugin_calendar.source import SourceError

CPH = ZoneInfo("Europe/Copenhagen")
times.set_zone(CPH)

SCHOOL = b"""BEGIN:VCALENDAR
VERSION:2.0
PRODID:-//test//EN
BEGIN:VEVENT
UID:swim@school
SUMMARY:Sv\xc3\xb8mning
DTSTART;TZID=Europe/Copenhagen:20270301T100000
DTEND;TZID=Europe/Copenhagen:20270301T110000
RRULE:FREQ=WEEKLY;UNTIL=20270331T000000Z
EXDATE;TZID=Europe/Copenhagen:20270315T100000
LOCATION:Hallen
END:VEVENT
BEGIN:VEVENT
UID:xmas@school
SUMMARY:Juleferie
DTSTART;VALUE=DATE:20261221
DTEND;VALUE=DATE:20270104
END:VEVENT
END:VCALENDAR
"""

URL = "webcal://example.org/school.ics"


def source(tmp_path, data=SCHOOL, fail=False):
    src = IcsSource({"calendars": [{"title": "Skolen", "url": URL, "person": "Emil"}]}, {}, tmp_path)
    calls = []

    def fetch(url):
        calls.append(url)
        if fail:
            raise OSError("offline")
        return data
    src._fetch = fetch
    src.calls = calls
    return src


def at(*a):
    return datetime(*a, tzinfo=CPH)


def test_webcal_is_https():
    assert normal_url(URL) == "https://example.org/school.ics"
    assert calendar_id(URL) == calendar_id("https://example.org/school.ics")


def test_an_address_is_one_read_only_calendar(tmp_path):
    src = source(tmp_path)
    assert src.calendars() == [{"id": calendar_id(URL), "title": "Skolen", "kind": "subscription",
                                "writable": False, "person": "Emil"}]
    with pytest.raises(SourceError):
        src.add_event(calendar_id(URL), {"title": "x"})


def test_repeats_with_their_exceptions(tmp_path):
    src = source(tmp_path)
    got = src.events(calendar_id(URL), at(2027, 3, 1), at(2027, 4, 1))
    swims = sorted(e["start"][:10] for e in got if e["title"] == "Svømning")
    assert swims == ["2027-03-01", "2027-03-08", "2027-03-22", "2027-03-29"]       # not the 15th
    late = [e for e in got if e["start"].startswith("2027-03-29")][0]
    assert datetime.fromisoformat(late["start"]).astimezone(CPH).hour == 10        # summer time
    assert late["where"] == "Hallen" and late["recurring"]


def test_whole_days(tmp_path):
    src = source(tmp_path)
    got = src.events(calendar_id(URL), at(2026, 12, 24), at(2026, 12, 25))
    assert [(e["title"], e["start"], e["end"], e["all_day"]) for e in got] == \
        [("Juleferie", "2026-12-21", "2027-01-04", True)]


def test_through_the_manager_with_the_person(tmp_path):
    m = Manager({"ics": source(tmp_path)})
    got = m.events("2027-03-01", "2027-03-09", person="emil")
    assert [e["title"] for e in got] == ["Svømning", "Svømning"]
    assert got[0]["calendar_title"] == "Skolen" and got[0]["kind"] == "subscription"


def test_kept_for_when_the_network_is_away(tmp_path):
    source(tmp_path).events(calendar_id(URL), at(2027, 3, 1), at(2027, 3, 2))
    offline = source(tmp_path, fail=True)
    assert len(offline.events(calendar_id(URL), at(2027, 3, 1), at(2027, 3, 2))) == 1
    with pytest.raises(SourceError) as e:
        source(tmp_path / "empty", fail=True).events(calendar_id(URL), at(2027, 3, 1), at(2027, 3, 2))
    assert e.value.code == "source_unavailable"


def test_fetched_once_an_hour_and_poll_tells_what_changed(tmp_path):
    src = source(tmp_path)
    src.events(calendar_id(URL), at(2027, 3, 1), at(2027, 3, 2))
    src.events(calendar_id(URL), at(2027, 3, 1), at(2027, 3, 2))
    assert len(src.calls) == 1
    assert src.poll() == []
    src._fetch = lambda url: SCHOOL.replace(b"Hallen", b"Idr\xc3\xa6tshallen")
    assert src.poll() == [calendar_id(URL)]
