#!/usr/bin/env python3
"""Render news-image-20261205 entry.png (1024x1024) from assets/.

One-page newspaper for Saturday 5 December 2026: 35 stories, 10 regions,
16 fields. Deterministic: no randomness, fixed asset order.
"""
import hashlib
import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
OUT = os.path.join(HERE, "entry.png")

W = H = 1024
MARGIN = 12
CW = W - 2 * MARGIN  # 1000 content width

PAPER = (247, 243, 234)
INK = (20, 20, 20)
MUTED = (84, 78, 70)
RULE = (60, 55, 48)
BOX_BG = (238, 231, 214)
WHY_BG = (240, 234, 220)
WHITE = (255, 255, 255)

REGION_COLORS = {
    "SOUTH ASIA": (179, 84, 30),
    "E. EUROPE": (32, 81, 143),
    "N. AMERICA": (122, 31, 43),
    "EAST ASIA": (20, 102, 90),
    "AFRICA": (138, 109, 26),
    "MIDDLE EAST": (91, 42, 134),
    "EUROPE": (42, 107, 42),
    "WORLD": (68, 68, 68),
    "LATIN AMERICA": (161, 44, 107),
    "SE ASIA & OCEANIA": (15, 111, 143),
}
REGION_COUNTS = [
    ("SOUTH ASIA", 3), ("E. EUROPE", 4), ("N. AMERICA", 7),
    ("EAST ASIA", 4), ("AFRICA", 3), ("MIDDLE EAST", 4),
    ("EUROPE", 5), ("WORLD", 2), ("LATIN AMERICA", 1),
    ("SE ASIA & OCEANIA", 2),
]

FDIR = "/usr/share/fonts/truetype"
SERIF_B = f"{FDIR}/liberation/LiberationSerif-Bold.ttf"
SERIF = f"{FDIR}/liberation/LiberationSerif-Regular.ttf"
SANS = f"{FDIR}/liberation/LiberationSans-Regular.ttf"
SANS_B = f"{FDIR}/liberation/LiberationSans-Bold.ttf"
SANS_I = f"{FDIR}/liberation/LiberationSans-Italic.ttf"
DV_SANS_B = f"{FDIR}/dejavu/DejaVuSans-Bold.ttf"


def F(path, size):
    return ImageFont.truetype(path, int(round(size)))


def wrap(draw, text, font, max_w):
    """Greedy word wrap; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = f"{cur} {wd}".strip()
        if draw.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def wrap_mixed(draw, segments, max_w):
    """Wrap [(text, font, color), ...] into lines of (text, font, color) runs."""
    tokens = []
    for text, font, color in segments:
        for i, wd in enumerate(text.split(" ")):
            if wd == "":
                continue
            tokens.append((wd, font, color, i > 0))
    lines, cur, cur_w = [], [], 0.0
    space_w = draw.textlength(" ", font=segments[0][1])
    for wd, font, color, _ in tokens:
        w = draw.textlength(wd, font=font)
        add = w if not cur else w + space_w
        if cur and cur_w + add > max_w:
            lines.append(cur)
            cur, cur_w = [(wd, font, color)], w
        else:
            cur.append((wd, font, color))
            cur_w += add
    if cur:
        lines.append(cur)
    return lines


def draw_mixed(draw, x, y, lines, lh):
    for line in lines:
        cx = x
        for wd, font, color in line:
            draw.text((cx, y), wd, font=font, fill=color)
            cx += draw.textlength(wd + " ", font=font)
        y += lh
    return y


def draw_wrap(draw, x, y, text, font, max_w, lh, fill=INK, max_lines=None):
    lines = wrap(draw, text, font, max_w)
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += lh
    return y, len(lines)


def crop_fill(path, w, h):
    im = Image.open(path).convert("RGB")
    scale = max(w / im.width, h / im.height)
    nw, nh = int(im.width * scale + 0.5), int(im.height * scale + 0.5)
    im = im.resize((nw, nh), Image.LANCZOS)
    x = (nw - w) // 2
    y = (nh - h) // 2
    return im.crop((x, y, x + w, y + h))


def tag_chip(draw, x, y, text, color):
    font = F(DV_SANS_B, 8.5)
    tw = draw.textlength(text, font=font)
    draw.rectangle([x, y, x + tw + 10, y + 14], fill=color)
    draw.text((x + 5, y + 2), text, font=font, fill=WHITE)


# ---------------- data ----------------

NUMBERS = [
    ("30", "hostages at Reko Diq; 8 killed"),
    ("26", "dead in Fujian tunnel fire"),
    ("62", "Plateau toll (BYM count)"),
    ("23", "dead off Tunisia; 4 children"),
    ("13:17", "Fort Hood execution (local)"),
    ("-2.37%", "Nasdaq, Friday close"),
]

LEADS = [
    {
        "region": "SOUTH ASIA", "img": "img01-rekodiq.webp",
        "tag": "30 HOSTAGES · 8 KILLED",
        "h": "Separatists storm Reko Diq mine; eight hostages executed",
        "d": ("Balochistan Liberation Front fighters raided the Barrick "
              "copper-gold camp on Friday night and seized about 30 hostages. "
              "On Saturday, commandos cleared the site: 950 people were "
              "evacuated, Balochistan's chief minister said — the SSG put the "
              "figure at 1,251. Eight hostages (five Pakistanis, two South "
              "Africans, one Australian) were executed; seven militants and "
              "one soldier were killed and 14 wounded. Barrick suspended all "
              "operations at the site."),
        "why": ("Reko Diq is Pakistan's biggest Western mining bet. A "
                "separatist massacre inside its camp makes every foreign "
                "dollar in Balochistan harder to insure — and harder to raise."),
    },
    {
        "region": "E. EUROPE", "img": "img02-zaporizhzhia.webp",
        "tag": "DRONE AT THE TREE · 5 WOUNDED",
        "h": "Drone strike at Zaporizhzhia's Christmas tree wounds five, including a baby",
        "d": ("Two Molniya drones hit Artists' Square around noon on Saturday, "
              "two days after the city raised its first public Christmas tree "
              "since the 2022 invasion. Five people were wounded, among them "
              "a two-year-old girl and her baby brother. A separate strike in "
              "the Shevchenkivskyi district killed four, regional officials "
              "said (the oblast administration said at least three). Overnight, "
              "Russia fired 25 cruise missiles — all intercepted, President "
              "Zelensky said — and 123 drones."),
        "why": ("The tree was a deliberate act of normality in a frontline "
                "city. Hitting the square at midday tells residents there is "
                "no safe hour — and no safe ritual."),
    },
    {
        "region": "N. AMERICA", "img": "img03-forthood.webp",
        "tag": "13:17 · FIRST SINCE WWII",
        "h": "First US firing squad since WWII executes Fort Hood shooter",
        "d": ("Nidal Hasan, who killed 13 soldiers in 2009, was executed at "
              "Fort Hood on Saturday: shots at 13:14 local time, pronounced "
              "dead at 13:17 (19:17 UTC). Fourteen volunteer soldiers formed "
              "the squad — four with live rounds, nine with blanks, one "
              "officer in charge — before 55 victims and family members. The "
              "Supreme Court rejected a last stay less than an hour earlier. "
              "It was the first US military execution since 1961."),
        "why": ("The Army revived a method unused since 1945 for its worst "
                "mass shooting — and filmed it. The precedent now hangs over "
                "every military death sentence."),
    },
]

CARDS = [
    {
        "region": "EAST ASIA", "img": "img04-fujian.webp",
        "tag": "26 DEAD · DRIVER DETAINED",
        "h": "Tunnel fire kills 26 in Fujian; truck driver detained",
        "d": ("A semi-trailer's tyres caught fire at 23:50 on Friday in the "
              "2.4 km Jikeng Tunnel, about 600 m from the exit; the driver "
              "uncoupled his cab and drove out, leaving the burning load to "
              "trap a bus behind it. Twenty-six people died — 22 at the "
              "scene, four in hospital — and 10 were injured. On Saturday the "
              "State Council took over the probe and the driver was detained."),
    },
    {
        "region": "AFRICA", "img": "img05-plateau.webp",
        "tag": "62 DEAD (BYM) · POLITICS SUSPENDED",
        "h": "Plateau toll revised to 62; governor suspends politics",
        "d": ("The Berom Youth Moulders Association on Saturday raised the "
              "toll from Thursday–Friday attacks in Barkin Ladi and Bokkos to "
              "62 — 58 residents and four security personnel — up from 30. No "
              "official government toll has been issued; a Red Cross worker "
              "told AFP more than 50 bodies were evacuated, a local rescuer "
              "counted 54. Governor Mutfwang suspended political activities "
              "indefinitely. Thousands are displaced."),
    },
    {
        "region": "MIDDLE EAST", "img": "img06-hormuz.webp",
        "tag": "CAUSE DISPUTED",
        "h": "F-16 lost over Hormuz; friendly fire now a leading theory",
        "d": ("A US F-16 crashed near the Strait of Hormuz on Friday; the "
              "pilot ejected near Oman and was rescued by a Saronic Corsair "
              "drone boat, in good condition. On Saturday US officials were "
              "investigating friendly fire as a leading theory (WSJ/NYT); "
              "Iran's military blamed US friendly fire the same day. CENTCOM "
              "says the cause is under investigation. The IRGC's claim to "
              "have captured the drone boat is unverified — CLAIM."),
    },
    {
        "region": "MIDDLE EAST", "img": "img07-fujairah.webp",
        "tag": "33 CREW SAFE",
        "h": "Tanker targeted off Fujairah; 33 Indian crew safe",
        "d": ("The MT Desh Viraat was targeted by an unknown projectile at "
              "Fujairah Anchorage on Saturday; all 33 Indian crew are safe, "
              "India's shipping minister said. The UKMTO reported a tanker "
              "projectile strike and engine-room fire extinguished near "
              "Fujairah the same day; whether it was the same vessel is "
              "unconfirmed."),
    },
    {
        "region": "AFRICA", "img": "img08-tunisia.webp",
        "tag": "23 DEAD · 4 CHILDREN",
        "h": "23 dead off Tunisia as search continues into Saturday",
        "d": ("A migrant boat that left Maloulch sank off Chebba on Friday; "
              "23 people died, including four children. Rescuers pulled 14 "
              "people out, the Mahdia court said — a local official put the "
              "number at 15 — and the search for the missing continued on "
              "Saturday."),
    },
    {
        "region": "N. AMERICA", "img": "img09-bolton.webp",
        "tag": "6 MONTHS · $2.25M",
        "h": "Bolton sentenced to six months over classified diaries",
        "d": ("A Maryland judge on Friday sentenced former national security "
              "adviser John Bolton to six months in prison and a $2.25 "
              "million fine, with his pension forfeited. Bolton, who pleaded "
              "guilty in June, sent more than 1,000 pages of diary entries on "
              "high-level meetings to his wife and daughter. He must surrender "
              "on 8 February 2027."),
    },
    {
        "region": "EUROPE", "img": "img10-lagarde.webp",
        "tag": "ECB → DAVOS",
        "h": "Lagarde picked to chair Davos forum; ECB succession set",
        "d": ("The World Economic Forum's board voted unanimously on Friday "
              "to offer Christine Lagarde its chair; in a Friday memo she "
              "said she intends to accept, subject to ECB ethics review. She "
              "leaves the ECB on 7 February, to be succeeded by Spain's Pablo "
              "Hernández de Cos, chosen on 26 November. Saturday's question "
              "is no longer who — it is how Frankfurt hands over."),
    },
    {
        "region": "WORLD", "img": "img11-markets.webp",
        "tag": "NASDAQ -2.37% · FRIDAY CLOSE",
        "h": "AI sell-off deepens: Nasdaq -2.37% at Friday's close",
        "d": ("No Saturday session — Friday's close is the last word: Nasdaq "
              "24,186.78 (-2.37%), S&P 500 7,297.07 (-1.47%), Dow -0.77%, "
              "Nikkei -2.70%, Kospi -5.01%. November payrolls fell 6,000 "
              "against +90,000 expected; Nvidia slid 7.81% on filing-delay "
              "reports. Brent settled at $91.63 (-1.41%); gold $3,783.30 "
              "(+0.33%)."),
    },
    {
        "region": "LATIN AMERICA", "img": "img12-halima.webp",
        "tag": "208 CONTAINERS · SANK NOV 26",
        "h": "Cuba beach rush: sunken ship's cargo washes ashore",
        "d": ("The Halima sank on 26 November about 5.5 km north of Cabañas "
              "Bay with 208 containers. All week, crowds at Playa Herradura "
              "hauled away chocolate, beer, cigarettes, fans and fridges; "
              "authorities seized appliances and clothing but let food go, "
              "local reports say. Crew tolls conflict: Reuters reports two "
              "dead and one missing; Panama's maritime authority counts 12 "
              "rescued, one dead, three missing."),
    },
    {
        "region": "EAST ASIA", "img": "img13-senkaku.webp",
        "tag": "FIRST IN 10+ YEARS",
        "h": "Japan scrambles jets as Russian helicopter flies by Senkakus",
        "d": ("A Russian frigate sailed the contiguous zone between Kuba and "
              "Taisho islands on Friday morning and launched a helicopter; "
              "Japan scrambled Southwestern Air Defense Force fighters. The "
              "frigate did not enter territorial waters. The Japan Times "
              "called it the first such Russian military helicopter flight "
              "near the Senkakus in more than a decade."),
    },
]


# List items: (bold lead-in, text). Facts + attributions preserved from spec,
# tightened to fit two lines in a 3-column list.
LIST_GROUPS = [
    ("E. EUROPE", [
        ("Kaniv dam", "overnight barrage: 25 cruise missiles downed; "
         "ballistic hits on Kyiv + Kaniv Dnipro dam (road closed); 12+ "
         "killed Sat eve (officials)."),
        ("Balabyne", "3-tonne Russian glide bomb killed two in the frontline "
         "village Sat (governor)."),
        ("Sverdlov plant", "Ukraine confirmed Sat: explosives plant + 53rd "
         "Arsenal damaged (4 Dec night strike); Kyiv: sole HMX/RDX source "
         "for Iskander/Kinzhal/Zircon — CLAIM."),
    ]),
    ("EUROPE", [
        ("Fake call", "Paris + London Fri called Moscow's amplified "
         "Burnham–Macron “transcript” a Kremlin “new low”; ambassadors "
         "summoned; text surfaced 1 Dec."),
        ("Smuggling network", "12 arrested in Europol sweep on Iraqi-Kurdish "
         "Channel network (raids 1 Dec, announced Fri); 25 suspects "
         "identified."),
        ("France budget", "PM Lecornu Fri: 2027 growth will undershoot the 1% "
         "forecast; Article 49.3 + ordinances readied as budget stalls."),
        ("France industry", "INSEE Fri: Oct industrial output +1.7%, "
         "manufacturing +2.2%, transport equipment +12.7% (aerospace "
         "rebound)."),
    ]),
    ("MIDDLE EAST", [
        ("Houthi–Saudi", "Houthi missile hit Farasan pier Sat (limited "
         "damage, no casualties); coalition ordered Sanaa fuel-depot "
         "evacuation; evening strikes per Houthi media, unconfirmed — "
         "CLAIM; Riyadh threats also CLAIM."),
        ("Hezbollah", "chief Naim Qassem Sat vowed political campaign + more "
         "protests after 4 days of Beirut unrest over 1 Dec explosives-case "
         "referral."),
    ]),
    ("SOUTH ASIA", [
        ("Pakistan", "PM Sharif at Fri ECO summit in Tehran renewed offer to "
         "host US–Iran talks in Islamabad; no public reply yet."),
        ("Delhi", "air “very poor” 3rd straight day Sat: AQI 314 (CPCB); DTU "
         "station hit “severe” 407."),
    ]),
    ("EAST ASIA", [
        ("China inspections", "Beijing Sat ordered nationwide safety "
         "inspections of long-distance buses, heavy freight, tunnel "
         "ventilation after Fujian fire."),
        ("Shiyan-33", "Adm. Paparo Sat: China's reported Oct orbital "
         "intercept try was “first time ever” a weapon was employed "
         "from space; outcome unknown (Reuters) — CLAIM."),
    ]),
    ("AFRICA", [
        ("Somalia", "WHO Fri: suspected cholera/AWD 2,514 cases last week, "
         "year's highest weekly tally, amid El Niño flooding; 9 died in "
         "Baidoa in a week."),
    ]),
    ("N. AMERICA", [
        ("Waltz", "named White House press secretary late Fri; Mike Waltz "
         "spoke Sat at Reagan Defense Forum; starts 1 Jan."),
        ("Billie Holiday", "Trump's posthumous pardon for her 1947 drug "
         "conviction, signed Wed, made public Fri; Joe Louis pardoned same "
         "week."),
        ("Huang transcript", "released Fri: Nvidia's Jensen Huang said “I "
         "don't recall/know” 260 times in 1 Dec closed session; next "
         "hearing 10 Dec."),
        ("Execution filming", "Army filmed Hasan execution “for archival "
         "purposes” after Trump cancelled Hegseth livestream plan; Hegseth "
         "hailed it Sat at Reagan forum."),
        ("ICE San Antonio", "Honduran painter shot by ICE officer Fri "
         "critical but stable Sat; governor-elect demanded oversight; "
         "accounts conflict."),
    ]),
    ("WORLD", [
        ("Quantum scare", "Bitcoin slid to ~$42,000 on 3–4 Dec after US "
         "agencies urged post-quantum migration; no break of Bitcoin "
         "cryptography shown."),
    ]),
    ("SE ASIA & OCEANIA", [
        ("Papua [FOLLOW-UP]", "police toll: 62 dead, 69 injured, 11,111 "
         "displaced (announced Fri); rights groups press for independent "
         "investigations."),
        ("Nauru", "HIV tests required for arrivals from Fiji (in force since "
         "1 Dec); WHO Sat: mandatory travel testing not effective."),
    ]),
]

TIMELINE = [
    ("03:30", "Delhi AQI 315 at 09:00 local"),
    ("09:59", "Reuters: 12+ killed; Kaniv dam targeted"),
    ("~10:00", "Drones hit Zaporizhzhia's Artists' Square"),
    ("10:43", "Balochistan CM posts 950 evacuated at Reko Diq"),
    ("17:43", "BYM publishes revised Plateau toll: 62"),
    ("19:17", "Hasan pronounced dead at Fort Hood"),
]

PINS = [  # (label, lon, lat)
    ("Reko Diq", 66.9, 29.1),
    ("Zaporizhzhia", 35.2, 47.8),
    ("Fort Hood", -97.8, 31.1),
    ("Fuding (Fujian)", 120.2, 27.3),
    ("Barkin Ladi (Plateau)", 8.9, 9.5),
    ("Strait of Hormuz", 56.5, 26.5),
    ("Fujairah", 56.3, 25.1),
    ("Chebba (Tunisia)", 11.1, 35.2),
    ("Greenbelt, Md.", -76.9, 39.0),
    ("Davos", 9.8, 46.8),
    ("New York (markets)", -74.0, 40.7),
    ("Cabañas, Cuba", -83.0, 22.9),
    ("Senkaku Islands", 123.5, 25.7),
]

DATE_A = ("Fujian ignition Fri 23:50 local · Reko Diq raid Fri night · F-16 "
          "crash Fri · Tunisia sinking Fri · Plateau attacks Thu–Fri · "
          "Halima sank 26 Nov · Bolton sentenced Fri · Lagarde offer Fri "
          "(successor 26 Nov) · Senkaku scramble Fri · Markets Fri close · "
          "Fake-call text 1 Dec, ambassadors Fri · Smuggling raids 1 Dec · "
          "Sharif offer Fri · WHO Somalia Fri · Shiyan-33 test late Oct, "
          "out 1/4 Dec · Holiday pardon Wed · Huang session 1 Dec, text Fri "
          "· ICE shooting Fri · France budget/INSEE Fri · Sverdlov struck "
          "4 Dec night · Sarov blast Thu, disclosed Fri · Kyiv Fri strike, "
          "2 dead · UN 3-day toll 33/217 stated 3 Dec · Papua unrest 1–2 "
          "Dec, toll Fri · Nauru order 1 Dec · Hezbollah referral 1 Dec · "
          "Malang death late Nov · Havana leaflets Fri")

DATE_B = ("Fed decision 9 Dec · Nvidia 10-Q due 9 Dec · Huang hearing 10 "
          "Dec · Waltz starts 1 Jan · Bolton surrenders 8 Feb 2027 · "
          "Lagarde leaves ECB 7 Feb · Davos 18–22 Jan · Ethereum pq-devnet-2 "
          "8 Dec · APEC Shenzhen summit next week · Delhi relief forecast "
          "from Monday")

HOW_SURE = [
    ("OFFICIAL", "an authority states it"),
    ("REPORTED", "multiple outlets agree"),
    ("ON RECORD", "named source, on the record"),
    ("CLAIM", "one side asserts it, unverified"),
]

FOOTER = ("Sources: Reuters, AP, AFP, BBC, Guardian, ISW, UN, WHO, CPCB, "
          "INSEE, UKMTO, CENTCOM, Japan Times, Horizon. Compiled 6 Dec 2026 "
          "for make.fun news-image-20261205. Illustrations are clay "
          "dioramas, not photographs.")

# Simplified continent outlines in (lon, lat), equirectangular.
CONTINENTS = [
    # North America
    [(-168, 66), (-161, 70), (-152, 71), (-141, 70), (-132, 69), (-124, 70),
     (-115, 68), (-106, 68), (-97, 69), (-90, 69), (-85, 66), (-82, 63),
     (-79, 60), (-77, 57), (-70, 55), (-65, 50), (-60, 47), (-64, 44),
     (-69, 44), (-71, 41), (-74, 39), (-75, 37), (-76, 34), (-79, 33),
     (-81, 31), (-80, 27), (-81, 25), (-82, 28), (-84, 30), (-87, 30),
     (-89, 29), (-93, 30), (-97, 28), (-97, 25), (-96, 20), (-94, 18),
     (-91, 14), (-87, 13), (-84, 12), (-83, 9), (-79, 9), (-80, 12),
     (-84, 15), (-87, 16), (-88, 18), (-88, 21), (-90, 22), (-94, 19),
     (-97, 22), (-100, 20), (-103, 20), (-105, 22), (-108, 24), (-110, 24),
     (-113, 29), (-115, 31), (-117, 33), (-120, 35), (-122, 37), (-124, 41),
     (-124, 46), (-127, 50), (-131, 54), (-136, 57), (-143, 60), (-150, 60),
     (-156, 58), (-160, 59), (-164, 60), (-167, 63), (-168, 66)],
    # South America
    [(-79, 9), (-75, 11), (-70, 12), (-64, 10), (-59, 8), (-54, 6),
     (-50, 1), (-46, -2), (-41, -3), (-35, -7), (-36, -10), (-39, -14),
     (-39, -18), (-41, -23), (-46, -24), (-49, -28), (-52, -33), (-55, -35),
     (-58, -39), (-62, -39), (-65, -41), (-65, -45), (-66, -48), (-68, -50),
     (-69, -53), (-70, -54), (-72, -53), (-73, -49), (-74, -45), (-73, -40),
     (-72, -35), (-71, -30), (-70, -24), (-70, -19), (-71, -18), (-74, -16),
     (-76, -14), (-78, -9), (-80, -5), (-81, -2), (-79, 2), (-77, 5),
     (-79, 9)],
    # Africa
    [(-6, 35), (0, 36), (6, 37), (10, 37), (11, 34), (15, 32), (20, 32),
     (25, 32), (30, 31), (32, 31), (34, 28), (35, 24), (37, 21), (39, 19),
     (41, 15), (43, 12), (46, 11), (50, 12), (51, 11), (49, 8), (46, 4),
     (42, -1), (41, -5), (40, -10), (39, -15), (37, -19), (35, -23),
     (33, -27), (30, -30), (27, -34), (22, -35), (19, -34), (17, -31),
     (16, -28), (15, -25), (14, -21), (13, -17), (12, -13), (12, -8),
     (10, -3), (9, 1), (9, 4), (6, 4), (3, 6), (0, 5), (-3, 5), (-7, 5),
     (-11, 7), (-14, 9), (-17, 12), (-17, 15), (-16, 18), (-16, 22),
     (-15, 25), (-13, 28), (-10, 30), (-7, 33), (-6, 35)],
    # Madagascar
    [(44, -13), (47, -14), (49, -16), (49, -19), (47, -23), (45, -25),
     (44, -21), (43, -17), (44, -13)],
    # Europe
    [(-9, 37), (-9, 40), (-9, 43), (-6, 44), (-2, 44), (-1, 46), (-2, 48),
     (-5, 48), (-2, 50), (1, 51), (4, 52), (7, 54), (8, 55), (8, 57),
     (6, 58), (5, 59), (5, 61), (7, 63), (11, 65), (14, 67), (18, 69),
     (24, 71), (29, 70), (33, 69), (39, 67), (44, 67), (47, 66), (45, 62),
     (42, 56), (40, 52), (39, 49), (37, 46), (32, 46), (29, 41), (26, 40),
     (23, 37), (22, 37), (20, 40), (18, 40), (16, 38), (17, 40), (15, 42),
     (13, 45), (10, 44), (7, 44), (4, 43), (3, 42), (1, 40), (-1, 38),
     (-4, 36), (-6, 36), (-9, 37)],
    # Asia (incl. Middle East, India, SE Asia mainland)
    [(47, 66), (53, 68), (60, 69), (67, 71), (72, 72), (78, 72), (85, 74),
     (92, 75), (100, 77), (107, 74), (113, 73), (120, 73), (127, 72),
     (134, 72), (141, 72), (148, 71), (155, 70), (162, 69), (169, 67),
     (176, 65), (178, 64), (172, 61), (164, 60), (159, 55), (157, 51),
     (153, 47), (147, 44), (142, 43), (141, 40), (139, 38), (136, 35),
     (131, 33), (127, 34), (122, 32), (121, 28), (119, 26), (116, 23),
     (112, 22), (109, 19), (109, 15), (108, 12), (106, 9), (104, 8),
     (102, 6), (100, 6), (99, 8), (98, 11), (97, 15), (95, 17), (93, 20),
     (91, 22), (88, 22), (86, 20), (83, 17), (80, 13), (78, 9), (76, 10),
     (74, 14), (72, 19), (70, 21), (67, 23), (64, 25), (61, 25), (58, 25),
     (56, 27), (53, 26), (50, 28), (49, 30), (47, 29), (43, 26), (42, 21),
     (40, 16), (43, 12), (45, 12), (48, 14), (52, 16), (55, 17), (58, 20),
     (59, 22), (57, 24), (54, 24), (51, 24), (48, 28), (45, 28), (41, 31),
     (36, 36), (33, 36), (30, 36), (27, 37), (26, 39), (28, 41), (31, 42),
     (36, 44), (38, 47), (40, 52), (42, 56), (45, 62), (47, 66)],
    # Australia
    [(113, -22), (113, -26), (115, -32), (115, -34), (118, -35), (122, -34),
     (126, -32), (130, -32), (133, -32), (135, -35), (137, -35), (138, -36),
     (140, -38), (144, -38), (147, -38), (150, -37), (152, -33), (153, -29),
     (153, -25), (151, -22), (149, -20), (147, -19), (145, -17), (143, -13),
     (142, -11), (142, -14), (142, -17), (139, -17), (136, -15), (135, -12),
     (133, -11), (130, -12), (127, -13), (124, -15), (121, -18), (118, -20),
     (115, -21), (113, -22)],
    # Indonesia / PNG
    [(95, 5), (98, 3), (101, 1), (104, -2), (106, -6), (109, -7), (112, -7),
     (115, -8), (119, -9), (123, -10), (127, -9), (131, -6), (132, -3),
     (135, -3), (139, -3), (143, -4), (147, -6), (150, -9), (148, -9),
     (144, -8), (140, -7), (136, -6), (132, -4), (128, -2), (124, 0),
     (120, 1), (116, 1), (112, 1), (108, 1), (104, 1), (100, 3), (97, 4),
     (95, 5)],
    # Borneo
    [(109, 1), (112, 3), (115, 4), (118, 2), (119, -1), (117, -3),
     (113, -3), (110, -1), (109, 1)],
    # UK
    [(-5, 50), (-3, 51), (-2, 53), (-3, 55), (-5, 56), (-4, 58), (-2, 58),
     (0, 56), (0, 53), (1, 51), (-2, 50), (-5, 50)],
    # Japan
    [(130, 31), (132, 33), (135, 34), (137, 35), (139, 36), (140, 37),
     (141, 40), (142, 43), (141, 45), (140, 42), (140, 39), (138, 37),
     (136, 35), (133, 34), (131, 32), (130, 31)],
]


# ---------------- drawing ----------------

def draw_masthead(draw, y):
    date_font = F(SERIF_B, 35)
    draw.text((MARGIN, y), "Saturday 5 December 2026", font=date_font, fill=INK)
    kick_font = F(SANS_B, 10.5)
    draw.text((MARGIN, y + 41),
              "THE WORLD IN ONE PAGE  ·  35 STORIES  ·  10 REGIONS  ·  16 FIELDS",
              font=kick_font, fill=MUTED)
    # Numbers box, top-right
    nb_w = 312
    nb_x = W - MARGIN - nb_w
    draw.rectangle([nb_x, y, W - MARGIN, y + 62], fill=BOX_BG,
                   outline=RULE, width=1)
    draw.text((nb_x + 6, y + 3), "THE DAY IN NUMBERS",
              font=F(SANS_B, 8), fill=INK)
    col_w = nb_w // 3
    for i, (num, label) in enumerate(NUMBERS):
        cx = nb_x + 6 + (i % 3) * col_w
        cy = y + 15 + (i // 3) * 24
        draw.text((cx, cy), num, font=F(SERIF_B, 13.5), fill=INK)
        draw_wrap(draw, cx, cy + 13, label, F(SANS, 6.5), col_w - 6, 7.4,
                  fill=MUTED, max_lines=2)
    # Region pills, full width
    py = y + 61
    px = MARGIN
    pill_font = F(SANS_B, 8)
    for name, count in REGION_COUNTS:
        label = f"{name} {count}"
        tw = draw.textlength(label, font=pill_font)
        color = REGION_COLORS[name]
        draw.rectangle([px, py, px + tw + 12, py + 13], fill=color)
        draw.text((px + 6, py + 2), label, font=pill_font, fill=WHITE)
        px += tw + 16
    y = py + 17
    draw.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)
    return y + 3


def draw_leads(draw, img, y):
    col_w = (CW - 2 * 10) // 3
    img_h = 88
    head_font = F(SERIF_B, 14)
    deck_font = F(SANS, 8.5)
    why_font = F(SANS_I, 8.5)
    why_label = F(SANS_B, 8.5)
    bottom = y
    for i, lead in enumerate(LEADS):
        x = MARGIN + i * (col_w + 10)
        color = REGION_COLORS[lead["region"]]
        draw.rectangle([x, y, x + col_w, y + 4], fill=color)
        pic = crop_fill(os.path.join(ASSETS, lead["img"]), col_w, img_h)
        img.paste(pic, (int(x), int(y + 6)))
        tag_chip(draw, x + 4, y + 6 + img_h - 18, lead["tag"], color)
        cy = y + 6 + img_h + 4
        draw.text((x, cy), lead["region"], font=F(SANS_B, 8), fill=color)
        cy += 11
        cy, _ = draw_wrap(draw, x, cy, lead["h"], head_font, col_w, 15.5,
                          max_lines=3)
        cy += 2
        cy, _ = draw_wrap(draw, x, cy, lead["d"], deck_font, col_w, 9.8)
        cy += 4
        why_lines = wrap_mixed(
            draw,
            [("WHY IT MATTERS  ", why_label, color),
             (lead["why"], why_font, INK)],
            col_w - 8)
        box_h = len(why_lines) * 9.8 + 7
        draw.rectangle([x, cy, x + col_w, cy + box_h], fill=WHY_BG)
        draw_mixed(draw, x + 4, cy + 3, why_lines, 9.8)
        bottom = max(bottom, cy + box_h)
        if i < 2:
            draw.line([x + col_w + 5, y, x + col_w + 5, bottom],
                      fill=(190, 182, 165), width=1)
    return bottom + 4


def draw_cards(draw, img, y):
    cols, gap = 5, 8
    col_w = (CW - (cols - 1) * gap) // cols
    img_h = 44
    head_font = F(SERIF_B, 10.5)
    deck_font = F(SANS, 7.9)
    row_bottom = y
    for r in range(2):
        ry = row_bottom
        for c in range(cols):
            card = CARDS[r * cols + c]
            x = MARGIN + c * (col_w + gap)
            color = REGION_COLORS[card["region"]]
            draw.rectangle([x, ry, x + col_w, ry + 3], fill=color)
            pic = crop_fill(os.path.join(ASSETS, card["img"]), col_w, img_h)
            img.paste(pic, (int(x), int(ry + 5)))
            tag_chip(draw, x + 3, ry + 5 + img_h - 16, card["tag"], color)
            cy = ry + 5 + img_h + 3
            cy, _ = draw_wrap(draw, x, cy, card["h"], head_font, col_w, 11.2,
                              max_lines=2)
            cy += 1
            cy, _ = draw_wrap(draw, x, cy, card["d"], deck_font, col_w, 8.7)
            row_bottom = max(row_bottom, cy)
        row_bottom += 4
    return row_bottom


def draw_map_strip(draw, y, height):
    draw.text((MARGIN, y), "WHERE IT HAPPENED", font=F(SANS_B, 8.5), fill=INK)
    map_x, map_y = MARGIN, y + 12
    map_w, map_h = 392, height - 14
    draw.rectangle([map_x, map_y, map_x + map_w, map_y + map_h],
                   fill=(226, 233, 238), outline=RULE, width=1)

    def proj(lon, lat):
        px = map_x + (lon + 180) / 360 * map_w
        py = map_y + (82 - lat) / 142 * map_h
        return px, py

    land = (196, 205, 180)
    for poly in CONTINENTS:
        pts = [proj(lon, lat) for lon, lat in poly]
        draw.polygon(pts, fill=land, outline=(140, 148, 128))
    # pins: numbered dots; nudge close pairs apart
    nudges = {6: (0, 0), 7: (5, 4), 9: (-5, 3), 11: (5, -3)}
    pin_font = F(DV_SANS_B, 6.5)
    for i, (label, lon, lat) in enumerate(PINS, start=1):
        px, py = proj(lon, lat)
        dx, dy = nudges.get(i, (0, 0))
        px, py = px + dx, py + dy
        r = 5.2
        draw.ellipse([px - r, py - r, px + r, py + r], fill=(178, 34, 34),
                     outline=WHITE, width=1)
        t = str(i)
        tw = draw.textlength(t, font=pin_font)
        draw.text((px - tw / 2, py - 4), t, font=pin_font, fill=WHITE)
    # legend: two columns
    leg_x = map_x + map_w + 10
    leg_font = F(SANS, 7.6)
    leg_b = F(SANS_B, 7.6)
    per_col = 7
    for i, (label, lon, lat) in enumerate(PINS, start=1):
        cx = leg_x + (i - 1) // per_col * 118
        cy = map_y + 2 + (i - 1) % per_col * 11.5
        draw.text((cx, cy), f"{i}", font=leg_b, fill=(178, 34, 34))
        draw.text((cx + 12, cy), label, font=leg_font, fill=INK)
    # timeline, right side
    tl_x = leg_x + 2 * 118 + 8
    draw.text((tl_x, y), "SATURDAY, HOUR BY HOUR (UTC)",
              font=F(SANS_B, 8.5), fill=INK)
    ty = map_y + 1
    for time_s, event in TIMELINE:
        draw.text((tl_x, ty), time_s, font=F(DV_SANS_B, 8), fill=INK)
        ty, _ = draw_wrap(draw, tl_x + 36, ty, event, F(SANS, 8.2),
                          W - MARGIN - tl_x - 36, 9.8, max_lines=2)
        ty += 1.5
    return y + height + 5


def draw_list(draw, y):
    draw.text((MARGIN, y), "ALSO ON SATURDAY — 22 MORE STORIES",
              font=F(SANS_B, 8.5), fill=INK)
    y += 12
    cols, gap = 3, 12
    col_w = (CW - (cols - 1) * gap) // cols
    item_font = F(SANS, 7.9)
    lead_font = F(SANS_B, 7.9)
    head_font = F(SANS_B, 8.6)
    lh = 9.2
    head_h = 10.5
    # Pre-measure every item, then flow items into columns. Binary-search
    # the smallest column-height cap that fits everything in `cols` columns
    # (contiguous flow, region header repeated when a region continues).
    entries = []  # (region, lines)
    for region, items in LIST_GROUPS:
        for lead, text in items:
            lines = wrap_mixed(
                draw,
                [(lead + " — ", lead_font, INK), (text, item_font, INK)],
                col_w)
            entries.append((region, lines))

    def flow(cap):
        cols_used = 1
        col_h = 0.0
        prev_region = None
        placements = []
        for region, lines in entries:
            ih = len(lines) * lh + 1.5
            need_h = head_h if region != prev_region else 0
            if col_h > 0 and col_h + need_h + ih > cap:
                cols_used += 1
                col_h = 0.0
                need_h = head_h
            placements.append((cols_used - 1, need_h > 0))
            col_h += need_h + ih
            prev_region = region
        return cols_used, placements

    total = sum(len(l) * lh + 1.5 for _, l in entries) + \
        len(LIST_GROUPS) * head_h + 4 * head_h
    lo, hi = total / cols, total
    for _ in range(24):
        mid = (lo + hi) / 2
        used, _ = flow(mid)
        if used <= cols:
            hi = mid
        else:
            lo = mid
    _, placements = flow(hi)
    col_ys = [y] * cols
    for (region, lines), (col, need_header) in zip(entries, placements):
        x = MARGIN + col * (col_w + gap)
        cy = col_ys[col]
        if need_header:
            color = REGION_COLORS[region]
            draw.rectangle([x, cy + 1, x + 7, cy + 8], fill=color)
            draw.text((x + 11, cy), region, font=head_font, fill=color)
            cy += head_h
        cy = draw_mixed(draw, x, cy, lines, lh)
        col_ys[col] = cy + 1.5
    return max(col_ys) + 3


def draw_bottom(draw, y):
    draw.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=2)
    y += 5
    col_a_w = 552
    col_b_w = 236
    col_c_x = MARGIN + col_a_w + 12 + col_b_w + 12
    head_font = F(SANS_B, 8.5)
    body = F(SANS, 7.7)
    draw.text((MARGIN, y), "DATE CHECK (a) — NOT 5 DECEMBER (EARLIER, DATED "
              "WHERE SHOWN)", font=head_font, fill=INK)
    draw.text((MARGIN + col_a_w + 12, y), "DATE CHECK (b) — NOT YET",
              font=head_font, fill=INK)
    draw.text((col_c_x, y), "HOW SURE", font=head_font, fill=INK)
    y += 11
    ya, _ = draw_wrap(draw, MARGIN, y, DATE_A, body, col_a_w, 9.2)
    yb, _ = draw_wrap(draw, MARGIN + col_a_w + 12, y, DATE_B, body, col_b_w,
                      9.2)
    yc = y
    for tag, desc in HOW_SURE:
        draw.text((col_c_x, yc), tag, font=F(SANS_B, 7.7), fill=INK)
        yc, _ = draw_wrap(draw, col_c_x + 52, yc, desc, body,
                          W - MARGIN - col_c_x - 52, 9.2)
    y = max(ya, yb, yc) + 4
    draw.line([MARGIN, y, W - MARGIN, y], fill=RULE, width=1)
    y += 4
    y, _ = draw_wrap(draw, MARGIN, y, FOOTER, F(SANS_I, 7.7), CW, 9.2,
                     fill=MUTED)
    return y


def main():
    img = Image.new("RGB", (W, H), PAPER)
    draw = ImageDraw.Draw(img)
    y = MARGIN - 2
    y = draw_masthead(draw, y)
    print(f"after masthead: y={y:.0f}")
    y = draw_leads(draw, img, y)
    print(f"after leads: y={y:.0f}")
    y = draw_cards(draw, img, y)
    print(f"after cards: y={y:.0f}")
    y = draw_map_strip(draw, y, 78)
    print(f"after map: y={y:.0f}")
    y = draw_list(draw, y)
    print(f"after list: y={y:.0f}")
    y = draw_bottom(draw, y)
    print(f"final y={y:.0f} (canvas {H})")
    if y > H - 4:
        print("WARNING: content overflows canvas")
    img.save(OUT, optimize=True)
    size = os.path.getsize(OUT)
    if size > 1024 * 1024:
        q = img.quantize(colors=256, method=Image.MEDIANCUT)
        q.save(OUT, optimize=True)
        size = os.path.getsize(OUT)
        print("quantized to fit")
    md5 = hashlib.md5(open(OUT, "rb").read()).hexdigest()
    print(f"entry.png: {W}x{H}, {size} bytes, md5 {md5}")


if __name__ == "__main__":
    main()
