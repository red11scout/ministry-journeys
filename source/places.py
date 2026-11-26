"""Places: every stop and every waypoint on the roads between them.

Coordinates are those of the modern site, to about three decimals. Elevations are
feet above sea level, rounded to ten. `visited` is filled in by the build.
"""


def place(id, name, modern, region, lat, lon, elevation_ft, culture, culture_note, site, sources, site_note=None):
    return dict(id=id, name=name, modern=modern, region=region, lat=lat, lon=lon, elevation_ft=elevation_ft,
                culture=culture, culture_note=culture_note, site=site, site_note=site_note, sources=sources)


PLACES = [
    place("nazareth", "Nazareth", "Nazareth, Israel", "Galilee", 32.7019, 35.2972, 1140, "Jewish",
          "A Jewish farming village of a few hundred people in the hills above the Jezreel plain. Stone "
          "vessels and rock-cut tombs outside the houses show families that kept the purity laws.",
          "Certain", ["fiensy_strange", "reed_archaeology"]),
    place("bethany_jordan", "Bethany beyond the Jordan", "Al-Maghtas, Jordan", "Perea", 31.8372, 35.5503, -1250,
          "Jewish",
          "Perea was Jewish land east of the river, ruled by Herod Antipas. Israel first entered Canaan near "
          "these fords, opposite Jericho (Joshua 3:14-17).",
          "Probable", ["madaba_map", "riesner_bethany", "rainey_notley"],
          "The Madaba map and the early pilgrims place the baptism at the river east of Jericho. Churches from "
          "the fifth century have been dug on the east bank at Wadi el-Kharrar. Riesner and Carson look north "
          "to Batanea, which shortens the walk to Cana."),
    place("wilderness", "Wilderness of Judea", "Jebel Quruntul, above Jericho", "Judea", 31.8747, 35.4306, 330,
          "Jewish",
          "The Judean wilderness falls about four thousand feet from the ridge to the Dead Sea in fifteen "
          "miles. It was empty Jewish country, a refuge for prophets and for rebels.",
          "Traditional", ["murphy_oconnor", "beitzel_atlas"],
          "No Gospel names the place. Monks settled the caves of the ridge above Jericho in the fourth "
          "century, and the Crusaders named it Quarantania for the forty days."),
    place("cana", "Cana of Galilee", "Khirbet Qana, Israel", "Galilee", 32.8212, 35.3028, 820, "Jewish",
          "A Jewish hill village above the Beit Netofa valley. The six stone jars in the story held water for "
          "purification (John 2:6), and stone vessels of that kind turn up across Jewish Galilee.",
          "Probable", ["mccollough_cana", "reed_archaeology"],
          "Khirbet Qana has a first-century Jewish village and a later pilgrim cave. Kafr Kanna, nearer "
          "Nazareth, is the site shown to visitors since the Middle Ages."),
    place("capernaum", "Capernaum", "Kfar Nahum, Israel", "Galilee", 32.8803, 35.5750, -680, "Jewish",
          "A Jewish fishing town of about a thousand people on the border between Antipas and Philip. It had "
          "a customs post (Matthew 9:9) and a garrison officer who built the synagogue (Luke 7:5).",
          "Certain", ["loffreda_capernaum", "reed_archaeology"]),
    place("jerusalem", "Jerusalem", "Temple Mount, Jerusalem", "Judea", 31.7780, 35.2354, 2430, "Jewish",
          "The temple city. A stone railing in the courts carried notices in Greek and Latin that warned "
          "foreigners to go no farther on pain of death.",
          "Certain", ["jos_war_5_193", "murphy_oconnor"]),
    place("judea_jordan", "Judea by the Jordan", "Jordan fords east of Jericho", "Judea", 31.8380, 35.5350, -1230,
          "Jewish",
          "Open Judean country near the river, a day's walk below Jerusalem. The crowds that came here were "
          "Jews from Judea and the city (Mark 1:5).",
          "Uncertain", ["beitzel_atlas"],
          "John says only that he went into the Judean countryside. The pin marks the river below Jericho, "
          "where there was water for baptizing and room for a crowd."),
    place("sychar", "Sychar", "Jacob's Well, Nablus", "Samaria", 32.2094, 35.2850, 1640, "Samaritan",
          "Samaritans kept the Law of Moses and worshiped on Mount Gerizim, in sight of the well. John "
          "Hyrcanus had destroyed their temple there late in the second century BC, and John notes that Jews "
          "had no dealings with Samaritans (John 4:9).",
          "Certain", ["jos_ant_13_255", "murphy_oconnor"],
          "Jacob's well is one of the surest sites in the land. Sychar is usually placed at Askar, half a "
          "mile north of it."),
    place("chorazin", "Chorazin", "Korazim, Israel", "Galilee", 32.9114, 35.5640, 180, "Jewish",
          "A Jewish town built of black basalt in the hills above Capernaum. Jesus named it with Bethsaida "
          "and Capernaum as a town that saw his works and stayed unmoved (Matthew 11:21).",
          "Certain", ["fiensy_strange", "eusebius_onomasticon"]),
    place("mount_beatitudes", "Mount of the Beatitudes", "Mount of Beatitudes, above Tabgha", "Galilee",
          32.8810, 35.5560, -80, "Jewish",
          "Hill country between Capernaum and the Seven Springs, above the Jewish northwest shore of the lake. "
          "The crowd that day had come from as far as Tyre, Sidon and the Decapolis (Luke 6:17; Matthew 4:25).",
          "Traditional", ["murphy_oconnor"],
          "The Gospels name no hill. A fourth-century pilgrim was shown a cave on the slope above the Seven "
          "Springs as the place of the Beatitudes."),
    place("nain", "Nain", "Nein, Israel", "Galilee", 32.6306, 35.3492, 720, "Jewish",
          "A small Jewish town on the north slope of the Hill of Moreh. Shunem, where Elisha raised a woman's "
          "only son, lies on the other side of the same hill (2 Kings 4:8-37).",
          "Certain", ["eusebius_onomasticon", "beitzel_atlas"]),
    place("gergesa", "Gergesa", "Kursi, east shore", "Decapolis", 32.8258, 35.6503, -680, "Gentile",
          "The east shore belonged to the Decapolis, a league of Greek cities. A herd of about two thousand "
          "pigs marks it as Gentile ground, since Jews kept no swine (Mark 5:11-13).",
          "Probable", ["tzaferis_kursi", "origen_john", "pliny_nh_5_74"],
          "The manuscripts read Gerasenes, Gadarenes and Gergesenes. Kursi is the one spot on the east shore "
          "where a steep slope runs close to the water, and a large Byzantine monastery marked it."),
    place("bethsaida_plain", "Plain of Bethsaida", "El-Batiha plain, northeast shore", "Philip's Tetrarchy",
          32.8720, 35.6480, -680, "Mixed",
          "The plain east of the Jordan's mouth lay in Philip's tetrarchy, outside Antipas's Galilee. "
          "Josephus says Philip's lands held Jews and Syrians together.",
          "Uncertain", ["jos_war_3_57", "rainey_notley"],
          "Luke places the feeding near Bethsaida and John on the far side of the sea. The pin marks the "
          "plain east of the river mouth. A later tradition moved the memory to Tabgha on the west shore."),
    place("gennesaret", "Gennesaret", "Ginosar, Israel", "Galilee", 32.8480, 35.5240, -680, "Jewish",
          "A fertile plain three miles long on the northwest shore, thick with Jewish villages. Josephus "
          "praised its soil and said walnuts, palms, figs and olives all grew there.",
          "Certain", ["jos_war_3_506"]),
    place("tyre", "Tyre", "Sour, Lebanon", "Phoenicia", 33.2705, 35.1964, 30, "Gentile",
          "A Phoenician port with its own coinage and gods. Galilee sold it grain (Acts 12:20), and Josephus "
          "called the Tyrians bitter enemies of the Jews.",
          "Certain", ["jos_apion_1_70", "lane_mark"],
          "Mark says the region of Tyre. The pin marks the city."),
    place("sidon", "Sidon", "Saida, Lebanon", "Phoenicia", 33.5631, 35.3689, 30, "Gentile",
          "The older Phoenician city, more than twenty miles up the coast from Tyre. It was the home country "
          "of Jezebel (1 Kings 16:31), and Jesus had reminded Nazareth that Elijah was sent to a widow in "
          "Sidon's territory (Luke 4:25-26).",
          "Certain", ["beitzel_atlas"]),
    place("decapolis_shore", "Decapolis shore", "Ein Gev, below Hippos", "Decapolis", 32.7830, 35.6400, -680,
          "Gentile",
          "The east shore here lay under Hippos, a Greek city of the Decapolis on the ridge above. The man "
          "healed across the lake had already told his story through this country (Mark 5:20).",
          "Uncertain", ["pliny_nh_5_74", "nun_harbors"],
          "Mark gives only the region. The pin marks the harbor below Hippos, the Decapolis city nearest "
          "the lake."),
    place("magdala", "Magdala", "Migdal, Israel", "Galilee", 32.8250, 35.5156, -680, "Jewish",
          "A Jewish fish-salting town, called Taricheae in Greek. Its first-century synagogue was found in "
          "2009 with a carved stone that shows the temple menorah.",
          "Probable", ["fiensy_strange", "rainey_notley"],
          "Matthew's Magadan and Mark's Dalmanutha are otherwise unknown. Most atlases place both on the "
          "Magdala shore."),
    place("bethsaida", "Bethsaida", "El-Araj, northeast shore", "Philip's Tetrarchy", 32.8910, 35.6190, -680,
          "Mixed",
          "A fishing village that Philip raised to a city and named Julias. It sat just inside his "
          "tetrarchy, where Jews and Syrians lived side by side. Peter, Andrew and Philip came from it "
          "(John 1:44).",
          "Probable", ["jos_ant_18_28", "notley_bethsaida"],
          "Two sites compete. Et-Tell is a large mound a mile and a half from the shore. El-Araj lies on the "
          "shore, and digging there since 2016 has found a Roman bathhouse and a Byzantine church. The pin "
          "follows el-Araj."),
    place("caesarea_philippi", "Caesarea Philippi", "Banias, Golan", "Philip's Tetrarchy", 33.2480, 35.6940,
          1150, "Gentile",
          "A Gentile city at the springs of the Jordan. A shrine to the god Pan filled the cliff, and Herod "
          "the Great had built a white marble temple to Augustus beside it.",
          "Certain", ["jos_ant_15_363", "jos_ant_18_28"]),
    place("hermon", "Mount Hermon", "Mount Hermon, southern slope", "Philip's Tetrarchy", 33.3000, 35.7600, 4900,
          "Gentile",
          "The highest ground in the region, above Gentile Paneas. Jewish tradition named Hermon as the "
          "place where the rebel Watchers came down (1 Enoch 6:6).",
          "Uncertain", ["enoch_6_6", "heiser_unseen"],
          "The Gospels say a high mountain. Hermon stands over Caesarea Philippi, where he was six days "
          "before. Tabor in lower Galilee has been the traditional site since the fourth century."),
    place("ginae", "Ginae", "Jenin, West Bank", "Samaria", 32.4610, 35.3000, 490, "Samaritan",
          "The first Samaritan village on the pilgrim road south from Galilee. About AD 52 its people killed "
          "Galilean pilgrims bound for a festival, and the fighting that followed reached the emperor.",
          "Uncertain", ["jos_ant_20_118", "jos_war_2_232"],
          "Luke names no village. Ginae was the first Samaritan village on the road from Galilee, so the "
          "pin stands there."),
    place("bethany", "Bethany", "Al-Eizariya, West Bank", "Judea", 31.7714, 35.2561, 2200, "Jewish",
          "A Jewish village on the far slope of the Mount of Olives, fifteen stadia from the city "
          "(John 11:18). Pilgrims lodged in the villages around Jerusalem when the feasts filled it.",
          "Certain", ["gospel_john_11_18", "murphy_oconnor"]),
    place("ephraim", "Ephraim", "Taybeh, West Bank", "Judea", 31.9540, 35.3000, 2850, "Jewish",
          "A Judean hill town at the edge of the wilderness, about thirteen miles north of Jerusalem. It was "
          "Jewish land far enough from the council to wait in (John 11:54).",
          "Probable", ["eusebius_onomasticon", "rainey_notley"],
          "Most identify it with et-Taiyibeh, the Ophrah of the Hebrew Scriptures, four miles northeast "
          "of Bethel."),
    place("perea_road", "Perea, beyond the Jordan", "East Jordan valley near Tell Ammata", "Perea", 32.2200,
          35.6100, -800, "Jewish",
          "Jewish country east of the Jordan under Antipas. John the Baptist had been arrested for speaking "
          "against the tetrarch's marriage. In that country the Pharisees' question about divorce was a "
          "dangerous one (Mark 10:2).",
          "Uncertain", ["jos_ant_18_116", "beitzel_atlas"],
          "Matthew and Mark name the region beyond the Jordan and no town. The pin marks the valley road "
          "halfway down."),
    place("jericho", "Jericho", "Tulul Abu el-Alayiq, Jericho", "Judea", 31.8550, 35.4450, -820, "Jewish",
          "A winter resort in the Jordan valley with Herodian palaces, balsam groves and a customs house. "
          "Zacchaeus was the chief tax collector there (Luke 19:2).",
          "Certain", ["jos_war_4_474", "murphy_oconnor"],
          "The city of the Gospels is Herod's Jericho at the mouth of Wadi Qelt, a mile south of the "
          "ancient mound."),
    place("mount_olives", "Mount of Olives", "Mount of Olives, Jerusalem", "Judea", 31.7785, 35.2450, 2680,
          "Jewish",
          "The ridge east of the temple, across the Kidron. Zechariah had said the Lord would stand on it in "
          "the day of battle (Zechariah 14:4).",
          "Certain", ["jos_war_5_70"]),
    place("upper_room", "Upper room", "Mount Zion, Jerusalem", "Judea", 31.7717, 35.2290, 2530, "Jewish",
          "The southwest hill was the wealthy Jewish quarter of the city. Priestly houses with ritual baths "
          "have been dug there.",
          "Traditional", ["murphy_oconnor", "gibson_final_days"],
          "The Cenacle on Mount Zion is a Crusader hall on an older foundation. Epiphanius wrote that a "
          "small church stood on the spot in Hadrian's time."),
    place("gethsemane", "Gethsemane", "Kidron valley, Jerusalem", "Judea", 31.7794, 35.2397, 2300, "Jewish",
          "An olive grove at the foot of the Mount of Olives. The name means oil press.",
          "Probable", ["murphy_oconnor"],
          "The garden lay across the Kidron at the foot of the mount. The exact spot among the old olive "
          "groves is unknown."),
    place("caiaphas", "House of Caiaphas", "Upper City, Jerusalem", "Judea", 31.7735, 35.2310, 2500, "Jewish",
          "The high priest's house stood in the Upper City. Caiaphas held the office from AD 18 to 36, "
          "longer than any other high priest of the century.",
          "Uncertain", ["jos_ant_18_35", "gibson_final_days"],
          "Two sites are shown: the Armenian property by the Zion Gate and the church of St. Peter in "
          "Gallicantu on the slope below. Priestly mansions of the period have been dug nearby."),
    place("praetorium", "Praetorium", "The Citadel, Jerusalem", "Judea", 31.7756, 35.2283, 2540, "Gentile",
          "The governor's headquarters was Roman ground inside the city. The priests stayed outside so that "
          "they could eat the Passover clean (John 18:28).",
          "Probable", ["gibson_final_days", "murphy_oconnor"],
          "Tradition starts the Way of the Cross at the Antonia fortress north of the temple. Most "
          "archaeologists now place the governor at Herod's palace by the present Jaffa Gate, where Philo "
          "and Josephus say the governors stayed."),
    place("golgotha", "Golgotha", "Church of the Holy Sepulchre, Jerusalem", "Judea", 31.7785, 35.2296, 2480,
          "Mixed",
          "A quarry outside the wall, beside a road. Pilate's notice was written in Aramaic, Latin and "
          "Greek, so that every passer-by could read it (John 19:20).",
          "Probable", ["gibson_final_days", "murphy_oconnor"],
          "The Church of the Holy Sepulchre stands on a first-century quarry that lay outside the wall, with "
          "tombs of the period beside it. The site has been venerated since at least the fourth century."),
    place("emmaus", "Emmaus", "Motza, west of Jerusalem", "Judea", 31.7947, 35.1639, 1870, "Jewish",
          "A Judean village west of Jerusalem. After the war of AD 70 Vespasian settled eight hundred "
          "veterans at an Emmaus thirty stadia from the city.",
          "Uncertain", ["jos_war_7_217", "gospel_luke_24_13"],
          "Four sites are proposed. Nicopolis is 160 stadia away and has the oldest tradition. El-Qubeibeh "
          "lies near 60 stadia and Abu Ghosh a little farther. Motza, which Josephus calls Emmaus, lies 30 "
          "stadia out. Those who favor it read Luke's sixty as the round trip. The pin stands at Motza."),
    place("tabgha", "Tabgha", "Tabgha, Israel", "Galilee", 32.8733, 35.5489, -680, "Jewish",
          "Warm springs enter the lake here, and fish gather in winter. It was the working shore of the "
          "Capernaum fishermen.",
          "Traditional", ["nun_harbors"],
          "John says only the Sea of Tiberias. Pilgrims since the fourth century have marked the rock at "
          "the springs."),
    # Waypoints on the roads. No stop falls here.
    place("scythopolis", "Scythopolis", "Beit She'an, Israel", "Decapolis", 32.5000, 35.5000, -390, "Gentile",
          "The one Decapolis city west of the Jordan, astride the valley road. Pilgrims walked past its "
          "temples on the way south.",
          "Certain", ["pliny_nh_5_74"]),
    place("gischala", "Gischala", "Jish, Israel", "Galilee", 33.0240, 35.4470, 2750, "Jewish",
          "A Jewish town in Upper Galilee on the road to Tyre, known for its olive oil.",
          "Certain", ["beitzel_atlas"]),
    place("zarephath", "Zarephath", "Sarafand, Lebanon", "Phoenicia", 33.4570, 35.2950, 30, "Gentile",
          "A Phoenician town between Tyre and Sidon. Elijah lodged with a widow here in the famine "
          "(Luke 4:25-26).",
          "Certain", ["beitzel_atlas"]),
    place("semechonitis", "Lake Semechonitis", "West shore of the former Lake Hula, Israel", "Galilee", 33.0890,
          35.5800, 260, "Jewish",
          "Josephus puts the lake at thirty stadia wide and sixty long. The main road from Dan to Hazor kept "
          "to its west shore, inside Galilee.",
          "Probable", ["jos_war_4_2", "beitzel_atlas"],
          "The lake was drained in the 1950s. The model puts the road at the foot of the western hills, on "
          "dry ground."),
    place("bethel", "Bethel", "Beitin, West Bank", "Judea", 31.9270, 35.2230, 2890, "Jewish",
          "A town on the ridge road north of Jerusalem, near the old border of Judah and Israel.",
          "Certain", ["rainey_notley"]),
    place("sennabris", "Sennabris", "Tel Bet Yerah, Israel", "Galilee", 32.7170, 35.5710, -680, "Jewish",
          "A village at the south end of the lake, where the Jordan flows out. The valley road to Jerusalem "
          "begins here.",
          "Probable", ["jos_war_3_447"]),
]
