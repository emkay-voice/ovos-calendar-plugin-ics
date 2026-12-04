"""ovos-calendar-plugin-ics: calendar addresses for ovos-PHAL-plugin-calendar.

A calendar address (ICS, iCalendar - "webcal://", "https://…/calendar.ics")
is read only: the school's, the sports club's, the bin collection, the
holidays. Each address is one calendar. Fetched again every ``refresh``
minutes, kept in the source's folder so it answers while the network is away;
repeats, exceptions and moved occurrences are the address's own and answered
as they are.

Configuration (the manager's ``sources.ics``):

    {"calendars": [{"title": "Skolen", "url": "webcal://…", "person": "Emil"}],
     "refresh": 60}
"""
from __future__ import annotations

import hashlib
import time
import urllib.request
from datetime import date, datetime
from pathlib import Path

import icalendar
import recurring_ical_events
from ovos_phal_plugin_calendar.source import CalendarSource, SourceError

TIMEOUT = 15
MAX_BYTES = 10 * 1024 * 1024


def calendar_id(url: str) -> str:
    return hashlib.sha1(normal_url(url).encode()).hexdigest()[:10]


def normal_url(url: str) -> str:
    url = (url or "").strip()
    if url.lower().startswith("webcal://"):
        url = "https://" + url[len("webcal://"):]
    return url


def _iso(value) -> str:
    if isinstance(value, datetime):
        if value.tzinfo is None:
            from ovos_phal_plugin_calendar.times import local_tz
            value = value.replace(tzinfo=local_tz())
        return value.isoformat()
    return value.isoformat()


class IcsSource(CalendarSource):
    name = "ics"
    display_name = "Calendar addresses"

    def __init__(self, config=None, secrets=None, state_dir=None, bus=None):
        super().__init__(config, secrets, state_dir, bus)
        self.refresh = float(self.config.get("refresh", 60)) * 60
        self.entries = {}
        for entry in self.config.get("calendars") or []:
            if isinstance(entry, dict) and entry.get("url"):
                self.entries[calendar_id(entry["url"])] = entry
        self._parsed: dict[str, tuple[float, str, icalendar.Calendar]] = {}

    # ---- fetching --------------------------------------------------------------------
    def _cache_file(self, cid: str) -> Path | None:
        return self.state_dir / f"{cid}.ics" if self.state_dir else None

    def _fetch(self, url: str) -> bytes:
        req = urllib.request.Request(normal_url(url), headers={"User-Agent": "OpenVoiceOS calendar"})
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            data = r.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise SourceError("invalid", "the calendar is too large")
        return data

    def _calendar(self, cid: str, force: bool = False) -> icalendar.Calendar:
        if cid not in self.entries:
            raise SourceError("not_found", cid)
        at, digest, cal = self._parsed.get(cid, (0.0, "", None))
        if cal is not None and not force and time.time() - at < self.refresh:
            return cal
        cache = self._cache_file(cid)
        try:
            raw = self._fetch(self.entries[cid]["url"])
            if cache:
                cache.parent.mkdir(parents=True, exist_ok=True)
                cache.write_bytes(raw)
        except SourceError:
            raise
        except Exception:
            if cal is not None:
                return cal
            if cache and cache.exists():
                raw = cache.read_bytes()
            else:
                raise SourceError("source_unavailable", self.entries[cid].get("title") or cid)
        try:
            cal = icalendar.Calendar.from_ical(raw)
        except ValueError:
            raise SourceError("invalid", "not an iCalendar")
        self._parsed[cid] = (time.time(), hashlib.sha1(raw).hexdigest(), cal)
        return cal

    # ---- the source -------------------------------------------------------------------
    def calendars(self) -> list:
        return [{"id": cid, "title": e.get("title") or e["url"], "kind": "subscription",
                 "writable": False, "person": e.get("person")}
                for cid, e in self.entries.items()]

    def events(self, calendar_id, start, end) -> list:
        cal = self._calendar(calendar_id)
        out = []
        for comp in recurring_ical_events.of(cal).between(start, end):
            s = comp.get("DTSTART")
            if s is None:
                continue
            s = s.dt
            e = comp.get("DTEND")
            e = e.dt if e is not None else None
            uid = str(comp.get("UID") or "")
            ev = {"id": f"{uid}@{_iso(s)}" if uid else _iso(s),
                  "title": str(comp.get("SUMMARY") or ""),
                  "start": _iso(s), "all_day": isinstance(s, date) and not isinstance(s, datetime)}
            if e is not None:
                ev["end"] = _iso(e)
            if comp.get("LOCATION"):
                ev["where"] = str(comp["LOCATION"])
            if comp.get("RRULE") or comp.get("RECURRENCE-ID"):
                ev["recurring"] = True
            out.append(ev)
        return out

    def poll(self) -> list:
        changed = []
        for cid in self.entries:
            before = self._parsed.get(cid, (0, "", None))[1]
            try:
                self._calendar(cid, force=True)
            except SourceError:
                continue
            if self._parsed[cid][1] != before:
                changed.append(cid)
        return changed
