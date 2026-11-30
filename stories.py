"""Story data for THE WORLD IN ONE DAY — Sunday 29 November 2026.

Every story happened, or was first reported, on Sunday 29 November
2026 in some time zone, as the named outlet reported it that day.
Items that only look like Sunday news are kept out of the count and
listed in DATE_CHECK with their real dates. All times are UTC.

37 dated stories · 10 regions · 15 fields.
Regions: Europe 10 · Middle East 7 · Oceania 4 · North America 3 ·
South Asia 3 · Southeast Asia 3 · Latin America 2 · East Asia 2 ·
Africa 1 · Global / Space 2.
Fields: Politics 9 · Sport 8 · War 4 · Election 3 · Disaster 2 ·
Earthquake 2 · Weather 2 · Defence 1 · Migration 1 · Unrest 1 ·
Conflict 1 · Referendum 1 · Climate 1 · Space 1 · Tech 1.
"""

# (kicker, headline, body, why, source, tag, scene, region, field)
HEROES = [
    ("MADRID · ELECTION RESULT",
     "Spain's conservatives win; Sánchez concedes after eight years",
     "The People's Party takes 134 of 350 seats, Vox about 52 — together "
     "above the 176 majority. Sánchez concedes defeat; Feijóo is set to "
     "become prime minister. Turnout about 79%, the highest in 40 years.",
     "WHY IT MATTERS A PP–Vox majority puts the far right in national "
     "government for the first time since Franco.",
     "REUTERS · EL PAÍS", "CONFIRMED", "spain", "EUROPE", "ELECTION"),
    ("STRAIT OF HORMUZ · WAR",
     "Iran claims two tankers mined; Washington calls it fabrication",
     "The Revolutionary Guard says two tankers hit mines off Khasab on "
     "Sunday, one a supertanker with over 2 million barrels. No vessel is "
     "named and no agency confirms it; CENTCOM calls mine claims false. "
     "UKMTO logged projectile hits on two tankers on Saturday.",
     "WHY IT MATTERS The Gulf's oil route is shut by war; every hull is "
     "a rumour until it is named.",
     "IRGC · TASnim · CENTCOM", "CLAIM", "hormuz", "MIDDLE EAST", "WAR"),
    ("BEIJING · TAIWAN",
     "Beijing: “reunification cannot be stopped” after Taiwan vote",
     "China's Taiwan Affairs Office answers Saturday's local elections on "
     "Sunday: the ruling DPP doubled the cities and counties it holds to "
     "10 of 22, though the KMT kept Taipei. Taipei urges Beijing to "
     "respect its people's choices.",
     "WHY IT MATTERS The DPP's best local night in a decade hardens "
     "Beijing's line, not its timetable.",
     "REUTERS · TAIWAN AFFAIRS OFFICE", "OFFICIAL", "taiwan",
     "EAST ASIA", "POLITICS"),
]

# (kicker, headline, body, source, tag, scene, region, field)
GRID = [
    ("MELBOURNE · COUNT",
     "Coalition wins Victoria; Wilson, 36, to be premier",
     "Sunday's count puts the Coalition past 51 of 88 seats, ending 12 "
     "years of Labor rule. Premier Carroll lost his own seat.",
     "ABC · AAP", "CONFIRMED", "victoria", "OCEANIA", "ELECTION"),
    ("JERUSALEM · POLITICS",
     "Netanyahu offers Eisenkot the first turn as PM",
     "Two hours of Sunday talks end without a unity deal. The caretaker "
     "PM proposes a rotation, himself second; Eisenkot has until Dec 6.",
     "REUTERS · NYT", "REPORTED", "israel", "MIDDLE EAST", "POLITICS"),
    ("BERN · REFERENDUMS",
     "Swiss ease arms exports, ban loud fireworks",
     "Four votes Sunday: arms exports to 36 partners pass 54.3%, "
     "fireworks ban 59.8%; VAT rise for pensions and marriage-tax "
     "reform are rejected.",
     "SWI · FEDERAL STATISTICAL OFFICE", "CONFIRMED", "swiss",
     "EUROPE", "REFERENDUM"),
    ("RIYADH · WAR",
     "Saudi defences stop three Houthi missiles",
     "Early Sunday, coalition air defences destroy three ballistic "
     "missiles aimed at Riyadh and the Eastern Province; a launcher in "
     "Saada is hit. No injuries reported.",
     "SPA · COALITION", "OFFICIAL", "saudi", "MIDDLE EAST", "WAR"),
    ("MOSCOW · WAR",
     "Russia claims 1,017 drones downed overnight",
     "Moscow says its defences destroyed 1,017 Ukrainian drones "
     "overnight into Sunday, a second night above 1,000. Kyiv does not "
     "confirm the tally.",
     "RUSSIAN DEFENCE MINISTRY", "CLAIM", "drones", "EUROPE", "WAR"),
    ("KHARKIV · CONFLICT",
     "Russia says it struck a tobacco factory; 11 hurt",
     "Moscow claims the Philip Morris plant made ammunition for "
     "Ukraine. Prosecutors say a missile attack injured 11 people, "
     "including two children.",
     "REUTERS", "REPORTED", "kharkiv", "EUROPE", "CONFLICT"),
    ("CRETE · MIGRATION",
     "Greece faces “most difficult” migrant influx of the year",
     "About 1,700 people rescued from boats or arriving near Crete in "
     "48 hours; two bodies found off Gavdos. Some 2,500 now wait on "
     "the island.",
     "REUTERS", "REPORTED", "crete", "EUROPE", "MIGRATION"),
    ("TIRANA · UNREST",
     "Second day of clashes as crowds demand Rama quit",
     "Thousands hurl stones and firecrackers on Sunday; police answer "
     "with tear gas, water cannon and rubber bullets. Twelve more "
     "injured after 60-plus on Saturday.",
     "REUTERS · AFP", "REPORTED", "tirana", "EUROPE", "UNREST"),
    ("RAMGARH · DISASTER",
     "13 pilgrims killed in highway crash",
     "An SUV carrying 14 devotees to Rajrappa temple crashes on "
     "NH-33 about 02:00 Sunday. Thirteen die, including four "
     "children; one survives.",
     "PTI · ANI", "OFFICIAL", "jharkhand", "SOUTH ASIA", "DISASTER"),
    ("OKINAWA · EARTHQUAKE",
     "M5.0 quake strikes off Okinawa",
     "A magnitude 5.0 quake hits 36 km west-northwest of Naha at "
     "04:17 UTC, 38 km deep. No casualties or major damage reported.",
     "USGS", "CONFIRMED", "okinawa", "EAST ASIA", "EARTHQUAKE"),
    ("BOLOGNA · TENNIS",
     "Italy beat Spain 2–1 for fourth straight Davis Cup",
     "Musetti beats Jódar, Alcaraz levels against Cobolli, and "
     "Musetti–Vavassori win the deciding doubles 6–2 7–5 in Bologna.",
     "REUTERS · ATP", "CONFIRMED", "tennis", "EUROPE", "SPORT"),
    ("LUSAIL · MOTOR RACING",
     "Antonelli wins Qatar Grand Prix, his 10th of 2026",
     "Kimi Antonelli finishes 31 seconds clear of Russell, whose car "
     "was damaged by debris; Piastri third. Verstappen's fourth "
     "seals second in the championship.",
     "FIA · AUTOSPORT", "CONFIRMED", "f1", "MIDDLE EAST", "SPORT"),
]

# (place, text, source, region, field) — numbered 16–37 on the page
ALSO = [
    ("Quito", "Ecuador votes in local elections: 13.8M voters choose "
     "5,749 officials; no quick count", "EFE", "LATIN AMERICA", "POLITICS"),
    ("Washington", "13 Republicans push back on Trump over Nvidia's "
     "Huang; McCaul: “unprecedented”", "NY POST", "NORTH AMERICA", "TECH"),
    ("United States", "Weather alerts cover 63M people as winds snarl "
     "Thanksgiving travel", "CBS NEWS", "NORTH AMERICA", "WEATHER"),
    ("Los Angeles", "100+ aftershocks rattle LA on Sunday after "
     "Saturday's M5.0 main shock", "CNN · SCSN", "NORTH AMERICA",
     "EARTHQUAKE"),
    ("Islamabad", "Pakistan sends troops to Saudi Arabia under Mecca "
     "defence pact", "REUTERS · AP", "MIDDLE EAST", "DEFENCE"),
    ("Ramallah", "Eight European states urge Palestinian Authority "
     "to hold elections", "WIRE REPORTS", "MIDDLE EAST", "POLITICS"),
    ("West Bank", "Settlers attack Spanish journalist filming "
     "Palestinian villages", "WIRE REPORTS", "MIDDLE EAST", "POLITICS"),
    ("Juba", "South Sudan's extended voter registration opens ahead "
     "of first-ever elections", "NEC · QNC", "AFRICA", "POLITICS"),
    ("Lucknow", "Syed Modi finals: Indonesia take women's doubles "
     "title; Merkle, Katethong win singles", "WIRE REPORTS",
     "SOUTH ASIA", "SPORT"),
    ("Shariatpur", "Two killed as BNP and banned Awami League clash "
     "near Padma Bridge", "TBS NEWS", "SOUTH ASIA", "POLITICS"),
    ("Jakarta", "BMKG puts 15 provinces on heavy-rain alert for "
     "Nov 29–Dec 1", "BMKG", "SOUTHEAST ASIA", "WEATHER"),
    ("Bogor", "Prabowo attends Golkar Party's 62nd anniversary "
     "before 15,000 cadres", "ANTARA", "SOUTHEAST ASIA", "POLITICS"),
    ("Banjarnegara", "Landslide rescue day two: five dead found, "
     "two still missing", "BNPB", "SOUTHEAST ASIA", "DISASTER"),
    ("Wellington", "Luxon holds “constructive” coalition talks with "
     "Opportunity Party", "REUTERS", "OCEANIA", "POLITICS"),
    ("Seremban", "Tall Blacks beat Syria 116–83 to reach FIBA World "
     "Cup 2027", "FIBA", "OCEANIA", "SPORT"),
    ("Christchurch", "New Zealand lead India by 243 on day three; "
     "Jurel's 88 holds India up", "ICC", "OCEANIA", "SPORT"),
    ("Cape Canaveral", "Cygnus XL cargo ship lifts off for the "
     "space station at 15:47 UTC", "NASA", "GLOBAL / SPACE", "SPACE"),
    ("London", "Late Timber goal rescues Arsenal in 2–2 draw with "
     "Manchester City", "REUTERS", "EUROPE", "SPORT"),
    ("Geneva", "Chess: Sindarov beats Gukesh in Game 5 to lead "
     "world title match 3–2", "FIDE", "EUROPE", "SPORT"),
    ("Piura", "El Niño red alert extended to Monday; Ecuador toll "
     "34 since August", "AP · AFP", "LATIN AMERICA", "CLIMATE"),
    ("London", "US forces repel drones over UK airbase; Iran link "
     "considered", "FINANCIAL TIMES", "EUROPE", "DEFENCE"),
    ("The Hague", "ICC falls short in assessing judicial "
     "candidates, AP finds", "AP", "GLOBAL / SPACE", "POLITICS"),
]

DATE_CHECK = (
    "CONFIRMED: official count or several outlets · OFFICIAL: an "
    "authority's own word · REPORTED: one outlet or witnesses · CLAIM: "
    "one side's word, unverified. Every story happened or was first "
    "reported on Sunday 29 November 2026 (UTC or local date). Left out "
    "as other days' news: Kunar school blast (Sat 28) · Kamchatka M6.7 "
    "(28 Nov 13:15 UTC) · Los Angeles main M5.0 (Sat 28) · Mike Love "
    "dies (Sat 28) · Honduras bus crash (Sat 28) · Myanmar wedding "
    "strikes (26+28) · Taiwan & Victoria polling days (Sat 28) · "
    "Tbilisi rally (Sat 28) · Falklands ruling (Sat 28) · Uganda Ebola "
    "trial launch (Fri 27) · Brentford 4–0 at Old Trafford (Sat 28) · "
    "India women's hockey final (Sat 28). Scenes are drawings, not "
    "photographs."
)

KPIS = [
    ("134", "seats for Spain's PP; 176 make a majority"),
    ("1,017", "drones Russia claims downed overnight"),
    ("54.3%", "Swiss yes to easing arms exports"),
    ("13", "pilgrims killed on NH-33, Jharkhand"),
    ("15:47", "UTC: Cygnus XL lifts off for the ISS"),
    ("243", "New Zealand's lead over India, day three"),
]

TIMELINE = [
    ("04:17", "Japan M5.0 quake"),
    ("08:00", "Spain's polls open"),
    ("~14:00", "Davis Cup final"),
    ("15:47", "Cygnus launch"),
    ("16:00", "Qatar Grand Prix"),
    ("19:00", "Spain's polls close"),
]

REGION_CHIPS = [
    ("EUROPE", 10), ("MIDDLE EAST", 7), ("OCEANIA", 4),
    ("N. AMERICA", 3), ("S. ASIA", 3), ("SE ASIA", 3),
    ("LATIN AM.", 2), ("EAST ASIA", 2), ("AFRICA", 1),
    ("SPACE", 2),
]
