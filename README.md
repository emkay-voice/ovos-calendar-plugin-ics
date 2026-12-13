# <img src='https://raw.githubusercontent.com/emkay-voice/ovos-calendar-plugin-ics/main/icon.png' card_color='#5C6BC0' width='50' height='50' style='vertical-align:bottom'/> ovos-calendar-plugin-ics

Calendar addresses for [ovos-PHAL-plugin-calendar](https://github.com/emkay-voice/ovos-PHAL-plugin-calendar):
the school's calendar, the sports club's, the bin collection, the holidays –
any address that gives an iCalendar (`webcal://…`, `https://…/calendar.ics`).
Read only. Each address is one calendar; it is fetched again every hour and
kept, so it still answers when the network is away. Repeats, exceptions and
moved occurrences are the address's own.

```
pip install ovos-calendar-plugin-ics
```

In the manager's settings (or on the control panel):

```json
"sources": {
  "ics": {
    "calendars": [
      {"title": "Skolen", "url": "webcal://example.org/school.ics", "person": "Emil"},
      {"title": "Helligdage", "url": "https://example.org/holidays.ics"}
    ],
    "refresh": 60
  }
}
```

`refresh` is minutes between fetches. `person` makes it that person's calendar
("what does Emil have tomorrow?").

Made for [Emkay](https://github.com/emkay-voice/emkay), meant for any
OpenVoiceOS.

## Questions and ideas

Ask, share an idea or show what you made in [Smart home](https://github.com/orgs/emkay-voice/discussions/categories/smart-home) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-calendar-plugin-ics/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained
by Andreas Lorensen.
