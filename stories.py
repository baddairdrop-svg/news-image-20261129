"""Editorial content for THE WORLD IN ONE DAY — Sunday 29 November 2026.

Exactly the 19 stories approved in Prompt 1 (Final News Research)
and structured in the Prompt 2 Editorial Blueprint REVISED
(2026-11-30). No story added, removed, or re-dated. Provisional
figures stay labelled provisional; the Kharkiv strike stays a
Russian CLAIM; Beijing's line stays an attributed OFFICIAL
statement. Numbering follows the Prompt 1 list (1-19) and the
world-map pins.

Each story: (n, tier, region, field, kicker, headline, summary,
source, status, scene, lon, lat)
"""

STORIES = [
    # ---- Tier 1: heroes -------------------------------------------
    (3, 1, "EUROPE", "Politics", "SPAIN · GENERAL ELECTION",
     "Spain Turns Right; Sanchez Concedes",
     "Provisional results put the PP first with 132 seats at 99.8% "
     "counted (134 at about 92% earlier in the night), Vox on 52. "
     "Sanchez conceded after eight years; turnout about 79%, the "
     "highest in four decades.",
     "Reuters · Interior Ministry count", "CONFIRMED", "spain",
     -3.7, 40.4),
    (16, 1, "EAST ASIA", "Politics", "CHINA · TAIWAN",
     "Beijing Says \"Reunification Cannot Be Stopped\"",
     "Beijing's Taiwan Affairs Office said in a statement that "
     "reunification \"cannot be stopped,\" answering Taiwan's "
     "Nov 28 local elections. Taipei urged Beijing to respect "
     "Taiwan's democratic choices.",
     "Reuters", "OFFICIAL", "taiwan",
     116.4, 39.9),
    (7, 1, "EUROPE", "Conflict", "UKRAINE · KHARKIV",
     "Russia Claims Kharkiv Factory Strike",
     "Russia's defence ministry claimed it struck the Philip "
     "Morris factory in Kharkiv, saying it made ammunition. "
     "Regional prosecutors reported 11 injured, including two "
     "children.",
     "Reuters", "CLAIM", "kharkiv",
     36.2, 50.0),

    # ---- Tier 2: main cards ---------------------------------------
    (8, 2, "MIDDLE EAST", "Politics", "ISRAEL · GOVERNMENT TALKS",
     "Eisenkot Plays Down Unity Government",
     "After two hours of talks with Netanyahu in Tel Aviv, "
     "Eisenkot played down a unity government; a rotation offer "
     "was reported. He has until Dec 6 to form a government.",
     "Reuters", "CONFIRMED", "israel",
     34.8, 32.1),
    (9, 2, "MIDDLE EAST", "Defence", "SAUDI ARABIA · DEFENCE PACT",
     "Pakistan Sends Troops to Saudi Arabia",
     "Pakistan announced a troop deployment to Saudi Arabia "
     "under the Mecca Joint Defence Agreement with Saudi Arabia "
     "and Turkiye. Numbers were not disclosed.",
     "Reuters · AP", "OFFICIAL", "saudi",
     46.7, 24.6),
    (6, 2, "EUROPE", "Migration", "GREECE · CRETE",
     "Crete Migrant Influx \"Most Difficult\" of Year",
     "About 1,700 people were rescued off Crete or arrived over "
     "the weekend; roughly 2,500 migrants are now on the island, "
     "straining reception facilities.",
     "Reuters", "CONFIRMED", "crete",
     24.9, 35.2),
    (2, 2, "S. AMERICA", "Politics", "ECUADOR · LOCAL ELECTIONS",
     "Ecuador Votes in Local Elections",
     "Over 13.8 million Ecuadorians voted for 5,749 local "
     "officials in President Noboa's first local test. No quick "
     "count; final results expected Feb 2027.",
     "AS/COA · EFE", "CONFIRMED", "ecuador",
     -78.5, -0.2),
    (1, 2, "N. AMERICA", "Politics/Tech", "USA · NVIDIA",
     "GOP Pushback Over Huang Reinstatement",
     "Thirteen congressional Republicans questioned Trump's "
     "move to reinstate Nvidia CEO Jensen Huang; Rep. McCaul "
     "called it \"unprecedented\" and a security risk.",
     "New York Post", "REPORTED", "trump",
     -77.0, 38.9),
    (17, 2, "OCEANIA", "Politics", "NEW ZEALAND · COALITION TALKS",
     "Luxon Holds Coalition Talks",
     "PM Luxon met Opportunity leader Qiulae Wong seeking "
     "support to keep his centre-right coalition in power, one "
     "seat short of a majority after the Nov 7 election.",
     "Reuters", "CONFIRMED", "luxon",
     174.8, -41.3),
    (11, 2, "AFRICA", "Politics", "SOUTH SUDAN · ELECTIONS",
     "South Sudan Opens Extended Voter Registration",
     "Extended registration opened Nov 29 to Dec 5 ahead of the "
     "Feb 11, 2027 vote — the country's first general election "
     "since independence in 2011.",
     "South Sudan NEC · QNC", "OFFICIAL", "southsudan",
     31.6, 4.9),
    (19, 2, "SPACE", "Space/Science", "SPACE · ISS RESUPPLY",
     "Cygnus XL Launches to Space Station",
     "Northrop Grumman's Cygnus XL (NG-25) launched on a Falcon "
     "9 at 15:47 UTC with about 11,000 lb of cargo for the ISS; "
     "arrival scheduled Dec 1.",
     "NASA · Space.com", "OFFICIAL", "cygnus",
     -80.6, 28.5),

    # ---- Tier 3: additional news ----------------------------------
    (10, 3, "MIDDLE EAST", "Sport", "QATAR · FORMULA 1",
     "Antonelli Takes 10th Win in Qatar",
     "Won in Lusail by 31 seconds over Russell; Piastri third; "
     "Verstappen confirmed championship runner-up.",
     "FIA", "CONFIRMED", None,
     51.5, 25.4),
    (4, 3, "EUROPE", "Sport", "ITALY · DAVIS CUP",
     "Italy Win Fourth Straight Davis Cup",
     "Beat Spain 2-1 in Bologna; Musetti/Vavassori won the "
     "deciding doubles 6-2 7-5.",
     "Reuters · ATP", "CONFIRMED", None,
     11.3, 44.5),
    (5, 3, "EUROPE", "Sport", "ENGLAND · PREMIER LEAGUE",
     "Timber Rescues Arsenal Against City",
     "2-2 at the Emirates (Haaland 34', Havertz 40', Fernandez "
     "48', Timber 83'); City denied a late VAR penalty.",
     "Reuters", "CONFIRMED", None,
     -0.1, 51.5),
    (18, 3, "OCEANIA", "Sport", "MALAYSIA · BASKETBALL",
     "Tall Blacks Qualify for World Cup 2027",
     "Beat Syria 116-83 in Seremban; Australia's win over "
     "Jordan sealed New Zealand's qualification.",
     "FIBA", "CONFIRMED", None,
     101.9, 2.7),
    (12, 3, "S. ASIA", "Sport", "INDIA · BADMINTON",
     "Syed Modi Finals Decided in Lucknow",
     "Merkle and Katethong took the singles titles; Indonesia's "
     "Meida/Nastine won women's doubles.",
     "Times of Bengal", "CONFIRMED", None,
     80.9, 26.8),
    (13, 3, "SE ASIA", "Weather", "INDONESIA · WEATHER ALERT",
     "15 Provinces on Heavy-Rain Alert",
     "BMKG put 15 provinces at \"Siaga\" alert for Nov 29-Dec 1, "
     "20 more at \"Waspada\", warning of floods and landslides.",
     "BMKG", "OFFICIAL", None,
     106.8, -6.2),
    (15, 3, "SE ASIA", "Disaster", "INDONESIA · LANDSLIDE RESCUE",
     "Banjarnegara Rescue: Five Dead, Two Missing",
     "SAR day two recovered four more victims; about 170 "
     "evacuated. The landslide struck Friday night Nov 27.",
     "BNPB", "OFFICIAL", None,
     109.7, -7.4),
    (14, 3, "SE ASIA", "Politics", "INDONESIA · GOLKAR ANNIVERSARY",
     "Prabowo at Golkar's 62nd Anniversary",
     "President Prabowo addressed about 15,000 cadres at SICC "
     "Bogor on Sunday night.",
     "ANTARA", "CONFIRMED", None,
     106.8, -6.6),
]

# (number, label, context) — provisional vs final kept distinct
STATS = [
    ("132", "PP SEATS OF 350 IN SPAIN",
     "provisional · 99.8% counted"),
    ("~79%", "SPANISH TURNOUT",
     "provisional · highest in 4 decades"),
    ("11", "INJURED IN KHARKIV",
     "prosecutors · strike is a Russian claim"),
    ("~1,700", "RESCUED OFF CRETE",
     "Greek authorities · weekend total"),
    ("15", "PROVINCES ON RAIN ALERT",
     "BMKG · Nov 29 - Dec 1"),
    ("15:47", "UTC · CYGNUS XL LIFTOFF",
     "final · NASA, 29 Nov"),
]

REGION_ORDER = ["N. AMERICA", "S. AMERICA", "EUROPE", "MIDDLE EAST",
                "AFRICA", "S. ASIA", "SE ASIA", "EAST ASIA",
                "OCEANIA", "SPACE"]
