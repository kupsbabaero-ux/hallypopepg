import datetime
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Manila")
CHANNEL_ID = "jungo.pinoy.epg"
CHANNEL_NAME = "Jungo Pinoy"

WEEKEND_SLOTS = [
    ("06:00", "StarGazeMuzik"),
    ("07:00", "Fanpick"),
    ("08:00", "HallyStage"),
    ("10:00", "StarGazeMuzik"),
    ("12:00", "Scream Flix"),
    ("14:00", "Jungo Pinoy Presents"),
    ("16:00", "StarGazeMuzik"),
    ("18:00", "Scream Flix"),
    ("20:00", "Jungo Pinoy Presents"),
    ("22:00", "HallyStage"),
]

WEEKDAY_SLOTS = [
    ("06:00", "StarGazeMuzik"),
    ("07:00", "Mr. Hashtag"),
    ("07:30", "Innerview"),
    ("08:00", "HallyStage"),
    ("10:00", "StarGazeMuzik"),
    ("11:00", "Hallypop Hits"),
    ("11:30", "Hallypop Lokal"),
    ("12:00", "Scream Flix"),
    ("14:00", "StarGazeMuzik"),
    ("15:00", "__SLOT_3PM__"),
    ("16:00", "HallyStage"),
    ("18:00", "Fanpick"),
    ("19:00", "Hallypop Hits"),
    ("19:30", "Hallypop Lokal"),
    ("20:00", "Scream Flix"),
    ("22:00", "StarGazeMuzik"),
    ("23:00", "Hallypop Fresh"),
    ("23:30", "TBA"),
]

def fmt_xmltv(dt: datetime.datetime) -> str:
    return dt.strftime("%Y%m%d%H%M%S %z")

def build_epg(days: int = 7) -> ET.ElementTree:
    tv = ET.Element("tv", attrib={"generator-info-name": "github-epg-generator"})
    ch = ET.SubElement(tv, "channel", attrib={"id": CHANNEL_ID})
    display = ET.SubElement(ch, "display-name")
    display.text = CHANNEL_NAME

    today = datetime.datetime.now(TZ).date()

    for d in range(days):
        day = today + datetime.timedelta(days=d)
        weekday = day.weekday()  # 0=Mon .. 4=Fri, 5=Sat, 6=Sun

        if weekday >= 5:
            slots = WEEKEND_SLOTS
        else:
            show_3pm = "Mr. Hashtag" if weekday <= 2 else "Innerview"
            slots = [
                (t, show_3pm if title == "__SLOT_3PM__" else title)
                for t, title in WEEKDAY_SLOTS
            ]

        for i, (hhmm, title) in enumerate(slots):
            hour, minute = map(int, hhmm.split(":"))
            start_dt = datetime.datetime(day.year, day.month, day.day, hour, minute, tzinfo=TZ)

            if i + 1 < len(slots):
                n_hour, n_min = map(int, slots[i + 1][0].split(":"))
                stop_dt = datetime.datetime(day.year, day.month, day.day, n_hour, n_min, tzinfo=TZ)
            else:
                stop_dt = datetime.datetime(day.year, day.month, day.day, 0, 0, tzinfo=TZ) + datetime.timedelta(days=1)

            prog = ET.SubElement(
                tv,
                "programme",
                attrib={
                    "start": fmt_xmltv(start_dt),
                    "stop": fmt_xmltv(stop_dt),
                    "channel": CHANNEL_ID,
                },
            )
            t_el = ET.SubElement(prog, "title")
            t_el.text = title

    ET.indent(tv, space="  ")
    return ET.ElementTree(tv)

if __name__ == "__main__":
    tree = build_epg(days=7)
    tree.write("epg.xml", encoding="utf-8", xml_declaration=True)
