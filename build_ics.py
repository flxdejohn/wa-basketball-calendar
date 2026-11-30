#!/usr/bin/env python3
"""Build the Worcester Academy Varsity Boys Basketball iCal feed from games.json-style data below."""
import sys, re, datetime as dt

HOME_LOC = "Capozzoli Athletic Center (Blackburn Court), Worcester Academy, 81 Providence St, Worcester, MA 01604"

# date, time (24h or None for TBD), opponent, home?, location, event/notes, result
G = [
 ("2026-11-21","11:00","Albany Academy",False,"Albany Academy, 135 Academy Rd, Albany, NY 12208","League game","L 56-88"),
 ("2026-12-02","17:30","Brimmer & May",False,"Brimmer & May School, 69 Middlesex Road, Chestnut Hill, MA 02467","League game",None),
 ("2026-12-05","15:00","South Kent School",False,"South Kent School, 40 Bull's Bridge Road, South Kent, CT 06785","",None),
 ("2026-12-06","10:30","Albany Academy",False,"Dana Barros Basketball Club, Stoughton, MA 02072","Zero Gravity Prep Classic. League game. Venue per school page; confirm before going.",None),
 ("2026-12-09","16:00","New Hampton School",True,HOME_LOC,"",None),
 ("2026-12-12","14:30","Winchendon School",True,HOME_LOC,"Thomas Blackburn Holiday Tournament. League game.",None),
 ("2026-12-13","13:00","Kimball Union / Tilton School",True,HOME_LOC,"Thomas Blackburn Holiday Tournament. School page lists a 1pm/4pm doubleheader with Kimball Union and Tilton School; Worcester Academy's exact slot is not specified.",None),
 ("2026-12-16","16:30","Lawrence Academy",False,"Lawrence Academy, 26 Powderhouse Road, Groton, MA 01450","League game",None),
 ("2026-12-18","13:00","St. Thomas More School",True,HOME_LOC,"",None),
 ("2026-12-19","11:15","Lake Forest Academy",False,"University of St. Joseph, 1678 Asylum Ave, West Hartford, CT 06117","Basketbull HoopsFest",None),
 ("2027-01-08","16:30","Dexter Southfield School",True,HOME_LOC,"",None),
 ("2027-01-13","15:00","Phillips Academy Andover",False,"Phillips Academy, 180 Main St, Andover, MA 01810","",None),
 ("2027-01-15","17:30","Kimball Union",False,"Kimball Union Academy, 64 Main St, Meriden, NH 03770","League game",None),
 ("2027-01-17","14:00","Blair Academy (Blairstown, NJ)",False,"MassMutual Center, 1277 Main St, Springfield, MA 01103","HoopHall Prep Classic. School page lists the venue as 'AIC' with the note 'Mass Mutual Center, 1277 Main St., Springfield, MA'; confirm the venue before going.",None),
 ("2027-01-20","14:45","Wilbraham & Monson Academy",True,HOME_LOC,"League game",None),
 ("2027-01-22","18:00","MacDuffie School",False,"MacDuffie School, 66 School Street, Granby, MA 01033","League game",None),
 ("2027-01-23","14:00","Cheshire Academy",True,HOME_LOC,"League game",None),
 ("2027-01-27","16:00","Northfield Mount Hermon",True,HOME_LOC,"League game",None),
 ("2027-01-30","16:00","Bridgton Academy",False,"Bridgton Academy, North Bridgton, ME 04057","Whit Lesure Winter Classic",None),
 ("2027-01-31","12:00","Lee Academy / St Andrew's School",False,"Bridgton Academy, North Bridgton, ME 04057","Whit Lesure Winter Classic. School page lists a 12pm/2pm doubleheader and no venue; location assumed to match the Jan 30 game. Confirm before going.",None),
 ("2027-02-03","17:30","Newman School",True,HOME_LOC,"",None),
 ("2027-02-05","18:00","Winchendon School",False,"The Winchendon School, 172 Ash St, Winchendon, MA 01475","League game",None),
 ("2027-02-10","17:00","Phillips Exeter Academy",True,HOME_LOC,"",None),
 ("2027-02-12","18:00","MacDuffie School",True,HOME_LOC,"League game",None),
 ("2027-02-13","16:00","Wilbraham & Monson Academy",False,"Wilbraham & Monson Academy, 419 Main Street, Wilbraham, MA 01095","League game",None),
 ("2027-02-17","17:30","St Andrew's School",False,"St. Andrew's School, 63 Federal Road, Barrington, RI 02806","League game",None),
 ("2027-02-19","18:00","St. George's School",False,"St. George's School, Purgatory Road, Middletown, RI 02842","League game",None),
 ("2027-02-24","17:00","Cushing Academy",False,"Cushing Academy, 39 School Street, Ashburnham, MA 01430","Senior Night. League game.",None),
 ("2027-02-26","18:00","Tilton School",True,HOME_LOC,"League game",None),
 ("2027-02-27","16:00","Tabor Academy",True,HOME_LOC,"Senior Day",None),
 ("2027-03-03",None,"NEPSAC Class AA Quarterfinals",None,"","Time and location TBD (if qualified)",None),
 ("2027-03-06",None,"NEPSAC Class AA Semi-Finals",None,"","Time and location TBD (if qualified)",None),
 ("2027-03-07",None,"NEPSAC Class AA Championship",None,"","Time and location TBD (if qualified)",None),
]

def esc(s):
    return s.replace("\\","\\\\").replace(";","\\;").replace(",","\\,").replace("\n","\\n")

def fold(line):
    b = line.encode("utf-8")
    out, first = [], True
    while len(b) > 75:
        cut = 75 if first else 74
        while (b[cut] & 0xC0) == 0x80:  # don't split a UTF-8 character
            cut -= 1
        out.append((b"" if first else b" ") + b[:cut])
        b = b[cut:]
        first = False
    out.append((b"" if first else b" ") + b)
    return [x.decode("utf-8") for x in out]

def slug(s):
    return re.sub(r"[^a-z0-9]+","-",s.lower()).strip("-")

def build(stamp):
    L = ["BEGIN:VCALENDAR","VERSION:2.0","PRODID:-//wa-basketball-calendar//EN","CALSCALE:GREGORIAN","METHOD:PUBLISH",
         "X-WR-CALNAME:WA Varsity Boys Basketball","X-WR-TIMEZONE:America/New_York",
         "REFRESH-INTERVAL;VALUE=DURATION:PT12H","X-PUBLISHED-TTL:PT12H"]
    for date, time, opp, home, loc, note, res in G:
        d = dt.date.fromisoformat(date)
        ev = ["BEGIN:VEVENT", f"UID:wa-bbv-{date.replace('-','')}-{slug(opp)}@wa-basketball-calendar", f"DTSTAMP:{stamp}"]
        if time:
            h, m = map(int, time.split(":"))
            # Nov-Mar before Mar 14 2027 is Eastern Standard Time (UTC-5)
            start = dt.datetime(d.year, d.month, d.day, h, m) + dt.timedelta(hours=5)
            end = start + dt.timedelta(hours=2)
            ev += [f"DTSTART:{start:%Y%m%dT%H%M%SZ}", f"DTEND:{end:%Y%m%dT%H%M%SZ}"]
        else:
            ev += [f"DTSTART;VALUE=DATE:{d:%Y%m%d}", f"DTEND;VALUE=DATE:{d + dt.timedelta(days=1):%Y%m%d}"]
        if home is None:
            title = opp
        elif home:
            title = f"\U0001F3E0 HOME vs. {opp}"
        else:
            title = f"at {opp}"
        if res:
            title = f"{res} | {title}"
        ev.append(f"SUMMARY:{esc(title)}")
        if loc:
            ev.append(f"LOCATION:{esc(loc)}")
        desc = []
        if home is True: desc.append("HOME GAME")
        if res: desc.append(f"Final: {res}")
        if note: desc.append(note)
        desc.append("Source: worcesteracademy.org/basketball-varsity-boys")
        ev.append(f"DESCRIPTION:{esc(chr(10).join(desc))}")
        ev += ["STATUS:CONFIRMED","TRANSP:TRANSPARENT"]
        if time:
            ev += ["BEGIN:VALARM","ACTION:DISPLAY","DESCRIPTION:Game starts in 10 minutes","TRIGGER:-PT10M","END:VALARM"]
        ev.append("END:VEVENT")
        L += ev
    L.append("END:VCALENDAR")
    return "\r\n".join(x for line in L for x in fold(line)) + "\r\n"

if __name__ == "__main__":
    out = sys.argv[1]
    stamp = sys.argv[2] if len(sys.argv) > 2 else dt.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
    open(out, "w", encoding="utf-8", newline="").write(build(stamp))
    print(f"wrote {out} with {len(G)} events")
