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

Add the addresses on the control panel, or in a file, below. `person` makes it that person's calendar
("what does Emil have tomorrow?").

Made for [Emkay](https://github.com/emkay-voice/emkay), meant for any
OpenVoiceOS.

## Without the control panel

The settings are in `~/.config/mycroft/mycroft.conf`, under `PHAL` → `ovos-PHAL-plugin-calendar` → `sources` → `ics`:

| Setting | Default | What it does |
|---|---|---|
| `calendars` | `[]` | The addresses: each with its `url` and `title`, and a `person` if it is somebody's |
| `refresh` | `60` | Minutes between fetches |
| `enabled` | `true` | The source itself. `false` turns it off |

For example, the school's calendar and the holidays:

```json
{
  "PHAL": {
    "ovos-PHAL-plugin-calendar": {
      "sources": {
        "ics": {
          "calendars": [
            {
              "title": "Skolen",
              "url": "webcal://example.org/school.ics",
              "person": "Emil"
            },
            {
              "title": "Helligdage",
              "url": "https://example.org/holidays.ics"
            }
          ]
        }
      }
    }
  }
}
```

If `mycroft.conf` already has a `PHAL` part, put this inside it. Restart OpenVoiceOS afterwards.

What the control panel sets goes over what is in the file.

## Questions and ideas

Ask, share an idea or show what you made in [Smart home](https://github.com/orgs/emkay-voice/discussions/categories/smart-home) in Emkay's discussions – reading needs no account. Something that doesn't work goes in this repo's [issues](https://github.com/emkay-voice/ovos-calendar-plugin-ics/issues).

## License

Apache-2.0. Made by [emkay-voice](https://github.com/emkay-voice), maintained
by Andreas Lorensen.
