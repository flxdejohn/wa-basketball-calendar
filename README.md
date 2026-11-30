# WA Varsity Boys Basketball calendar

iCal feed of the Worcester Academy Varsity Boys Basketball schedule, checked weekly against
https://www.worcesteracademy.org/basketball-varsity-boys

Feed file: `wa-varsity-boys-basketball.ics`

## How it updates

`build_ics.py` holds the game list (`G`) and writes the feed:
`python3 build_ics.py wa-varsity-boys-basketball.ics`

The weekly check re-reads the school page, edits `G` for any change in date, time, opponent,
location, or final score, regenerates the feed, and pushes only when something changed.
