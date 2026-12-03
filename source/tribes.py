"""The land promised in Numbers 34 and the tribal shares of Joshua 13 to 19.

Every border here is approximate. The lists in Numbers and Joshua name towns, springs, brooks and
ridges, and many of those can be placed only roughly. The lines follow the reconstructions of
Aharoni and of Rainey and Notley. Shared borders use the same corner points, so neighbors meet
without gaps. A corner out at sea is clipped to the coast on the map.

Each corner is (latitude, longitude). `rings` are the outlines of a territory, `holes` cut out a
territory that lies inside another (Simeon inside Judah), and `labels` are where its name sits.
Border points carry the certainty grade used for every site in the dataset.
"""

V = {
    # The Jordan, the lakes and the Dead Sea, north to south. Shares meet at the middle of the water.
    "n_ne": (33.32, 35.72),
    "dan_e": (33.24, 35.665),
    "u1": (33.10, 35.61),
    "u2": (33.035, 35.615),
    "l_n": (32.888, 35.617),
    "l_mid": (32.78, 35.59),
    "j_lake_s": (32.711, 35.571),
    "j57": (32.57, 35.565),
    "i_se": (32.45, 35.565),
    "j30": (32.30, 35.555),
    "j20": (32.20, 35.55),
    "jm": (32.05, 35.535),
    "j95": (31.95, 35.54),
    "jb": (31.90, 35.54),
    "j86": (31.86, 35.545),
    "rg_j": (31.8375, 35.5455),
    "j_mouth": (31.765, 35.55),
    "ds_mid": (31.46, 35.48),
    "ds_s": (31.10, 35.43),
    # The south border of the land and of Judah (Numbers 34:3-5, Joshua 15:1-4).
    "scorpion": (30.97, 35.12),
    "zin": (30.82, 34.85),
    "kadesh_s": (30.58, 34.42),
    "hazar_addar": (30.60, 34.37),
    "azmon": (30.66, 34.28),
    "brook_mid": (30.90, 34.05),
    "arish_sea": (31.15, 33.70),
    # Corners out at sea, clipped to the coast.
    "sea_gaza": (31.40, 34.20),
    "sea_ashdod": (31.70, 34.48),
    "jabneel_sea": (31.87, 34.62),
    "sea_yarkon": (32.10, 34.66),
    "sea_sharon": (32.45, 34.80),
    "carmel_sea": (32.80, 34.88),
    "sea_achzib": (33.00, 34.98),
    "sea_sidon": (33.60, 35.28),
    # Galilee.
    "a_sidon_e": (33.58, 35.47),
    "an2": (33.25, 35.40),
    "an1": (32.86, 35.33),
    "az": (32.80, 35.20),
    "tabor": (32.687, 35.39),
    "jok": (32.665, 35.11),
    "i_s": (32.45, 35.30),
    # The hill country.
    "janoah": (32.13, 35.40),
    "taanath": (32.16, 35.33),
    "michmethath": (32.20, 35.25),
    "tappuah": (32.12, 35.18),
    "kanah": (32.13, 35.00),
    "e_d": (32.06, 34.86),
    "gezer": (31.86, 34.92),
    "beth_horon": (31.885, 35.12),
    "bethel": (31.93, 35.22),
    "b_wild": (31.90, 35.40),
    # Judah's north border (Joshua 15:5-11).
    "beth_hoglah": (31.80, 35.50),
    "en_shemesh": (31.77, 35.27),
    "en_rogel": (31.768, 35.235),
    "nephtoah": (31.795, 35.18),
    "kiriath_jearim": (31.805, 35.10),
    "beth_shemesh": (31.75, 34.99),
    "timnah": (31.785, 34.91),
    "ekron": (31.78, 34.85),
    # Beyond the Jordan.
    "aroer": (31.47, 35.80),
    "r_se": (31.47, 35.95),
    "r_ne": (31.80, 35.95),
    "heshbon": (31.80, 35.81),
    "g_e": (32.00, 36.05),
    "m_se": (32.25, 36.10),
    "g_ne": (32.20, 35.80),
    "gs1": (32.40, 35.64),
    "gad_n": (32.68, 35.63),
    "m_e": (32.60, 36.40),
    "m_ne": (33.25, 36.30),
    "hermon": (33.40, 35.85),
}

JORDAN_DOWN = [
    "j_lake_s",
    "j57",
    "i_se",
    "j30",
    "j20",
    "jm",
    "j95",
    "jb",
    "j86",
    "rg_j",
    "j_mouth",
]


def ring(*names):
    return [list(V[n]) for n in names]


def pt(name, site, ref, at=None, note=None):
    lat, lon = at if at else (None, None)
    return dict(name=name, lat=lat, lon=lon, site=site, ref=ref, note=note)


def tribe(
    id, name, refs, summary, rings, labels, points, holes=(), later=None, note=None
):
    return dict(
        id=id,
        name=name,
        kind="Tribe",
        refs=refs,
        summary=summary,
        rings=rings,
        holes=list(holes),
        labels=[[list(x)] if isinstance(x, tuple) else [list(y) for y in x] for x in labels],  # each name, with spots to fall back on
        points=points,
        later=later,
        note=note,
        sources=["aharoni_land", "rainey_notley"],
    )


SIMEON = (
    [
        [31.42, 34.55],
        [31.42, 34.95],
        [31.28, 35.05],
        [31.08, 34.98],
        [31.10, 34.50],
    ]
)

LAND = dict(
    id="land",
    name="The borders of the land",
    kind="Land",
    refs=["Numbers 34:1-12"],
    summary="Before Israel crossed the Jordan, the Lord gave Moses the borders of the land of Canaan. The south "
    "border ran from the end of the Salt Sea past Kadesh-barnea to the Brook of Egypt. The Great Sea "
    "was the west border. The north border ran from the sea to Lebo-hamath and on to Hazar-enan. The "
    "east border came down to the Sea of Chinnereth and followed the Jordan to the Salt Sea.",
    rings=[
        [
            [34.47, 35.70],
            [34.42, 36.05],
            [34.19, 36.35],
            [34.31, 36.93],
            [34.28, 37.07],
            [34.23, 37.24],
            [33.90, 36.70],
            [33.40, 35.95],
            [33.05, 35.75],
            [32.83, 35.66],
            *ring(*JORDAN_DOWN),
            *ring(
                "ds_mid",
                "ds_s",
                "scorpion",
                "zin",
                "kadesh_s",
                "hazar_addar",
                "azmon",
                "brook_mid",
                "arish_sea",
                "sea_gaza",
                "sea_ashdod",
            ),
            [32.10, 34.66],
            [32.83, 34.85],
            [33.30, 35.10],
            [33.60, 35.25],
            [34.10, 35.55],
        ]
    ],
    holes=[],
    labels=[],
    points=[
        pt("The end of the Salt Sea", "Certain", "Numbers 34:3", (31.10, 35.43)),
        pt(
            "The Scorpion Ascent",
            "Probable",
            "Numbers 34:4",
            (30.97, 35.12),
            "The pass of Maale Aqrabbim, which climbs from the Arabah toward the Negev hills.",
        ),
        pt("The Wilderness of Zin", "Probable", "Numbers 34:4", (30.82, 34.85)),
        pt(
            "Kadesh-barnea",
            "Probable",
            "Numbers 34:4",
            (30.65, 34.42),
            "Ein el-Qudeirat, the richest spring of the northern Sinai. The border passed south of it.",
        ),
        pt("Hazar-addar", "Uncertain", "Numbers 34:4", (30.60, 34.37)),
        pt("Azmon", "Uncertain", "Numbers 34:4", (30.66, 34.28)),
        pt(
            "The Brook of Egypt",
            "Probable",
            "Numbers 34:5",
            (31.13, 33.80),
            "Wadi el-Arish, which reaches the sea at El-Arish.",
        ),
        pt("The Great Sea", "Certain", "Numbers 34:6"),
        pt(
            "Mount Hor",
            "Uncertain",
            "Numbers 34:7",
            note="A peak of the Lebanon range, not the Mount Hor where Aaron died. No one has placed it.",
        ),
        pt(
            "Lebo-hamath",
            "Probable",
            "Numbers 34:8",
            (34.19, 36.35),
            "Lebweh, at the head of the Beqaa valley, where the way north to Hamath begins.",
        ),
        pt(
            "Zedad",
            "Probable",
            "Numbers 34:8",
            (34.31, 36.93),
            "Sadad, in the steppe east of the Anti-Lebanon.",
        ),
        pt("Ziphron", "Uncertain", "Numbers 34:9", (34.28, 37.07)),
        pt(
            "Hazar-enan",
            "Uncertain",
            "Numbers 34:9",
            (34.23, 37.24),
            "Placed by Aharoni at the oasis of Qaryatein.",
        ),
        pt("Shepham", "Uncertain", "Numbers 34:10", note="The site is unknown."),
        pt(
            "Riblah, east of Ain",
            "Uncertain",
            "Numbers 34:11",
            note="The text is hard here, and the sites are unknown. The line runs from the known points in the "
            "north down to the hills east of the lake.",
        ),
        pt("The Sea of Chinnereth", "Certain", "Numbers 34:11", (32.83, 35.66)),
        pt("The Jordan", "Certain", "Numbers 34:12"),
    ],
    later=None,
    note="Reuben, Gad and half of Manasseh asked for the grazing land east of the Jordan, so their shares lie "
    "outside this line (Numbers 32:33; Numbers 34:13-15). Levi received no share of land. The Lord was their "
    "inheritance, and they were given towns to live in among the other tribes (Joshua 13:14; Joshua 21:41).",
    sources=["aharoni_land", "rainey_notley"],
)

TRIBES = [
    tribe(
        "reuben",
        "Reuben",
        ["Joshua 13:15-23"],
        "Reuben took the tableland east of the Dead Sea. It ran from Aroer on the edge of the Arnon gorge north "
        "past Dibon and Medeba to Heshbon.",
        [ring("j_mouth", "rg_j", "heshbon", "r_ne", "r_se", "aroer", "ds_mid")],
        [(31.62, 35.80)],
        [
            pt("Aroer", "Certain", "Joshua 13:16", (31.47, 35.80)),
            pt("Dibon", "Certain", "Joshua 13:17", (31.50, 35.78)),
            pt("Medeba", "Certain", "Joshua 13:16", (31.72, 35.80)),
            pt("Heshbon", "Probable", "Joshua 13:17", (31.80, 35.81)),
            pt("Beth-jeshimoth", "Probable", "Joshua 13:20", (31.82, 35.60)),
        ],
    ),
    tribe(
        "gad",
        "Gad",
        ["Joshua 13:24-28"],
        "Gad took Jazer and half of Gilead, east to Rabbah of the Ammonites. In the Jordan valley its share "
        "ran north to the end of the Sea of Chinnereth.",
        [
            ring(
                "rg_j",
                "heshbon",
                "r_ne",
                "g_e",
                "m_se",
                "g_ne",
                "gs1",
                "gad_n",
                *JORDAN_DOWN[:-1],
            )
        ],
        [(32.05, 35.80)],
        [
            pt(
                "Rabbah",
                "Certain",
                "Joshua 13:25",
                (31.95, 35.93),
                "Amman, the Ammonite capital. The share ran to Aroer near it.",
            ),
            pt("Mahanaim", "Uncertain", "Joshua 13:26", (32.18, 35.68)),
            pt("Beth-nimrah", "Probable", "Joshua 13:27", (31.90, 35.62)),
            pt(
                "Succoth",
                "Probable",
                "Joshua 13:27",
                (32.20, 35.62),
                "Tell Deir Alla, by the Jabbok.",
            ),
        ],
    ),
    tribe(
        "manasseh",
        "Manasseh",
        ["Joshua 13:29-31", "Joshua 17:1-13"],
        "Half of Manasseh took Bashan and the north of Gilead, from Mahanaim to Ashtaroth and Edrei. The other "
        "half settled west of the Jordan, from the brook of Kanah north to the Jezreel valley and Carmel.",
        [
            ring(
                "carmel_sea",
                "jok",
                "i_s",
                "i_se",
                "j30",
                "j20",
                "jm",
                "janoah",
                "taanath",
                "michmethath",
                "tappuah",
                "kanah",
                "sea_yarkon",
                "sea_sharon",
            ),
            ring(
                "gad_n",
                "gs1",
                "g_ne",
                "m_se",
                "m_e",
                "m_ne",
                "hermon",
                "n_ne",
                "dan_e",
                "u1",
                "u2",
                "l_n",
                "l_mid",
                "j_lake_s",
            ),
        ],
        [[(32.33, 35.18), (32.40, 35.05), (32.25, 35.10)], [(32.85, 36.05), (32.95, 35.95)]],
        [
            pt("Tappuah", "Probable", "Joshua 17:8", (32.12, 35.18)),
            pt("Michmethath", "Uncertain", "Joshua 17:7", (32.20, 35.25)),
            pt(
                "The brook of Kanah",
                "Probable",
                "Joshua 17:9",
                (32.13, 35.00),
                "Wadi Qana, which runs west to the Yarkon.",
            ),
            pt("Dor", "Certain", "Joshua 17:11", (32.62, 34.92)),
            pt("Megiddo", "Certain", "Joshua 17:11", (32.585, 35.185)),
            pt("Beth-shan", "Certain", "Joshua 17:11", (32.50, 35.50)),
            pt("Ashtaroth", "Probable", "Joshua 13:31", (32.80, 36.01)),
            pt("Edrei", "Probable", "Joshua 13:31", (32.62, 36.10)),
        ],
        note="Manasseh held Beth-shan, Megiddo and other towns inside the shares of Issachar and Asher, but it "
        "could not drive out the Canaanites who lived there (Joshua 17:11-12).",
    ),
    tribe(
        "judah",
        "Judah",
        ["Joshua 15:1-12"],
        "Judah drew the first lot west of the Jordan. Its south border was the south border of the whole land. "
        "Its north border climbed from the mouth of the Jordan past En-rogel, below the Jebusite city, and "
        "went west by Kiriath-jearim and Beth-shemesh to the sea at Jabneel.",
        [
            ring(
                "j_mouth",
                "ds_mid",
                "ds_s",
                "scorpion",
                "zin",
                "kadesh_s",
                "hazar_addar",
                "azmon",
                "brook_mid",
                "arish_sea",
                "sea_gaza",
                "sea_ashdod",
                "jabneel_sea",
                "ekron",
                "timnah",
                "beth_shemesh",
                "kiriath_jearim",
                "nephtoah",
                "en_rogel",
                "en_shemesh",
                "beth_hoglah",
            )
        ],
        [(31.56, 35.12)],
        [
            pt("Beth-hoglah", "Probable", "Joshua 15:6", (31.80, 35.50)),
            pt("En-shemesh", "Probable", "Joshua 15:7", (31.77, 35.27)),
            pt(
                "En-rogel",
                "Probable",
                "Joshua 15:7",
                (31.768, 35.235),
                "The spring below the city of David.",
            ),
            pt("Kiriath-jearim", "Probable", "Joshua 15:9", (31.805, 35.10)),
            pt("Beth-shemesh", "Certain", "Joshua 15:10", (31.75, 34.99)),
            pt("Ekron", "Certain", "Joshua 15:11", (31.78, 34.85)),
            pt("Jabneel", "Probable", "Joshua 15:11", (31.87, 34.74)),
            pt("Kadesh-barnea", "Probable", "Joshua 15:3", (30.65, 34.42)),
        ],
        holes=[SIMEON],
    ),
    tribe(
        "simeon",
        "Simeon",
        ["Joshua 19:1-9"],
        "Simeon's share lay inside Judah's, around Beersheba, because Judah's portion was larger than it "
        "needed.",
        [SIMEON],
        [(31.25, 34.78)],
        [
            pt("Beersheba", "Certain", "Joshua 19:2", (31.245, 34.84)),
            pt("Hormah", "Uncertain", "Joshua 19:4", (31.25, 34.94)),
            pt("Ziklag", "Uncertain", "Joshua 19:5", (31.39, 34.68)),
            pt("Sharuhen", "Uncertain", "Joshua 19:6", (31.28, 34.48)),
        ],
    ),
    tribe(
        "benjamin",
        "Benjamin",
        ["Joshua 18:11-28"],
        "Benjamin's lot fell between Judah and Joseph. It ran from the Jordan by Jericho up past Bethel to "
        "Lower Beth-horon, and its south border was Judah's north border. Jerusalem, then the Jebusite city, "
        "was counted in Benjamin.",
        [
            ring(
                "jb",
                "j86",
                "rg_j",
                "j_mouth",
                "beth_hoglah",
                "en_shemesh",
                "en_rogel",
                "nephtoah",
                "kiriath_jearim",
                "beth_horon",
                "bethel",
                "b_wild",
            )
        ],
        [[(31.85, 35.36), (31.88, 35.30), (31.83, 35.42)]],
        [
            pt("Jericho", "Certain", "Joshua 18:12", (31.87, 35.44)),
            pt("Bethel", "Probable", "Joshua 18:13", (31.93, 35.22)),
            pt("Lower Beth-horon", "Probable", "Joshua 18:13", (31.885, 35.12)),
            pt("Kiriath-jearim", "Probable", "Joshua 18:14", (31.805, 35.10)),
            pt("Jerusalem", "Certain", "Joshua 18:28", (31.778, 35.235)),
        ],
    ),
    tribe(
        "ephraim",
        "Ephraim",
        ["Joshua 16:1-10"],
        "Ephraim held the hill country north of Benjamin. Its south border ran from the Jordan by Jericho up "
        "to Bethel and Lower Beth-horon and on to Gezer. Its north border with Manasseh ran from Janoah past "
        "Tappuah and down the brook of Kanah to the sea.",
        [
            ring(
                "jm",
                "j95",
                "jb",
                "b_wild",
                "bethel",
                "beth_horon",
                "gezer",
                "e_d",
                "sea_yarkon",
                "kanah",
                "tappuah",
                "michmethath",
                "taanath",
                "janoah",
            )
        ],
        [[(32.06, 35.22), (32.00, 35.10), (32.08, 35.33)]],
        [
            pt("Gezer", "Certain", "Joshua 16:3", (31.86, 34.92)),
            pt("Janoah", "Probable", "Joshua 16:6", (32.13, 35.40)),
            pt("Taanath-shiloh", "Probable", "Joshua 16:6", (32.16, 35.33)),
            pt("Ataroth", "Uncertain", "Joshua 16:7"),
        ],
        note="Ephraim did not drive out the Canaanites of Gezer, who stayed and were put to forced labor "
        "(Joshua 16:10).",
    ),
    tribe(
        "dan",
        "Dan",
        ["Joshua 19:40-48"],
        "Dan's first share lay west of Benjamin, in the low hills and the plain toward Joppa. It held Zorah, "
        "Eshtaol and Aijalon.",
        [
            ring(
                "sea_yarkon",
                "e_d",
                "gezer",
                "beth_horon",
                "kiriath_jearim",
                "beth_shemesh",
                "timnah",
                "ekron",
                "jabneel_sea",
            )
        ],
        [[(31.93, 34.88), (31.86, 34.97)]],
        [
            pt("Zorah", "Probable", "Joshua 19:41", (31.77, 34.98)),
            pt("Eshtaol", "Probable", "Joshua 19:41", (31.79, 35.01)),
            pt("Aijalon", "Probable", "Joshua 19:42", (31.84, 35.03)),
            pt("Timnah", "Probable", "Joshua 19:43", (31.785, 34.91)),
            pt("Joppa", "Certain", "Joshua 19:46", (32.05, 34.75)),
        ],
        later=pt(
            "Leshem, renamed Dan",
            "Certain",
            "Joshua 19:47",
            (33.248, 35.652),
            "Dan lost its land, went north, took Leshem, and named it Dan. The story is told again in "
            "Judges 18.",
        ),
        note="Dan could not hold its share. Most of the tribe moved to the far north (Joshua 19:47).",
    ),
    tribe(
        "issachar",
        "Issachar",
        ["Joshua 19:17-23"],
        "Issachar took the Jezreel valley and the hills east of it, from Mount Tabor down to the Jordan.",
        [ring("tabor", "l_mid", "j_lake_s", "j57", "i_se", "i_s", "jok")],
        [[(32.57, 35.43), (32.52, 35.48), (32.62, 35.47)]],
        [
            pt("Jezreel", "Certain", "Joshua 19:18", (32.556, 35.33)),
            pt("Shunem", "Probable", "Joshua 19:18", (32.61, 35.33)),
            pt("En-gannim", "Probable", "Joshua 19:21", (32.46, 35.30)),
            pt("Mount Tabor", "Certain", "Joshua 19:22", (32.687, 35.39)),
        ],
    ),
    tribe(
        "zebulun",
        "Zebulun",
        ["Joshua 19:10-16"],
        "Zebulun took the hills of lower Galilee between Jokneam and Mount Tabor. Nazareth lay inside this "
        "share.",
        [ring("an1", "tabor", "jok", "az")],
        [[(32.77, 35.25), (32.74, 35.18), (32.80, 35.27)]],
        [
            pt("Jokneam", "Certain", "Joshua 19:11", (32.665, 35.11)),
            pt("Chisloth-tabor", "Probable", "Joshua 19:12", (32.68, 35.32)),
            pt("Japhia", "Probable", "Joshua 19:12", (32.69, 35.27)),
            pt("Gath-hepher", "Probable", "Joshua 19:13", (32.74, 35.33)),
            pt("Sarid", "Uncertain", "Joshua 19:10"),
        ],
    ),
    tribe(
        "asher",
        "Asher",
        ["Joshua 19:24-31"],
        "Asher took the coast from Carmel north past Tyre to Greater Sidon, with the hills behind it.",
        [
            ring(
                "sea_sidon",
                "a_sidon_e",
                "an2",
                "an1",
                "az",
                "jok",
                "carmel_sea",
                "sea_achzib",
            )
        ],
        [[(33.15, 35.24), (33.35, 35.33), (32.98, 35.18)]],
        [
            pt("Carmel", "Certain", "Joshua 19:26", (32.73, 35.05)),
            pt("Cabul", "Probable", "Joshua 19:27", (32.87, 35.21)),
            pt("Kanah", "Probable", "Joshua 19:28", (33.21, 35.30)),
            pt("Greater Sidon", "Certain", "Joshua 19:28", (33.56, 35.37)),
            pt("Tyre", "Certain", "Joshua 19:29", (33.27, 35.20)),
            pt("Achzib", "Certain", "Joshua 19:29", (33.05, 35.10)),
        ],
    ),
    tribe(
        "naphtali",
        "Naphtali",
        ["Joshua 19:32-39"],
        "Naphtali took upper Galilee and the west shore of the lake, from Mount Tabor north past Hazor and "
        "Kedesh. Capernaum lay inside this share.",
        [
            ring(
                "a_sidon_e",
                "n_ne",
                "dan_e",
                "u1",
                "u2",
                "l_n",
                "l_mid",
                "tabor",
                "an1",
                "an2",
            )
        ],
        [[(33.10, 35.47), (33.30, 35.52), (32.95, 35.45)]],
        [
            pt("Aznoth-tabor", "Uncertain", "Joshua 19:34"),
            pt("Hukkok", "Uncertain", "Joshua 19:34"),
            pt("Chinnereth", "Probable", "Joshua 19:35", (32.87, 35.54)),
            pt("Hazor", "Certain", "Joshua 19:36", (33.017, 35.567)),
            pt("Kedesh", "Certain", "Joshua 19:37", (33.11, 35.53)),
        ],
    ),
]

TERRITORIES = [LAND, *TRIBES]
