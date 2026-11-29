"""The journey: six phases and sixty-five stops in order.

Each stop that he walked or sailed to carries its inbound leg: the mode, how the
move is known, and the road as a chain of [place, road class] links. The build
turns these into stop ids (s01...), leg ids (l01...) and segments.
"""

PHASES = [
    dict(id="early_judean", seq=1, name="Early Judean Ministry", short="Early Judea",
         span="From the baptism to the return through Samaria",
         summary="John baptizes him in the Jordan, and he is tested in the wilderness. He gathers his first "
                 "disciples and keeps the first Passover in Jerusalem. Then he stays some months in Judea and "
                 "goes home through Samaria. John's Gospel is the main witness."),
    dict(id="galilean", seq=2, name="Great Galilean Ministry", short="Galilee",
         span="From the move to Capernaum to the Bread of Life",
         summary="Capernaum is his base for about a year and a half. He tours the towns of Galilee, chooses "
                 "the Twelve, preaches the Sermon on the Mount and teaches in parables. Most of the boat "
                 "crossings fall here."),
    dict(id="withdrawals", seq=3, name="Withdrawals to Gentile Regions", short="Gentile regions",
         span="From Tyre and Sidon to the last days in Capernaum",
         summary="In one summer he withdraws to four regions outside Galilee: the Phoenician coast, the "
                 "Decapolis, Bethsaida and Caesarea Philippi. He trains the Twelve away from the crowds and "
                 "begins to tell them of the cross."),
    dict(id="later_judean_perean", seq=4, name="Later Judean and Perean Ministry", short="Judea and Perea",
         span="From the Feast of Booths to the supper at Bethany",
         summary="He goes up to two feasts in Jerusalem, teaches in Judea and across the Jordan, raises "
                 "Lazarus and withdraws to Ephraim. Then he comes to Jericho and goes up toward Jerusalem with "
                 "his disciples and a large crowd. Six days before the Passover he reaches Bethany."),
    dict(id="passion", seq=5, name="Passion Week", short="Passion Week",
         span="From the entry into Jerusalem to the burial",
         summary="He rides into the city on Sunday and teaches in the temple by day. Each night he lodges "
                 "outside the walls. On Thursday he eats the Passover with the Twelve. On Friday he is tried, "
                 "crucified and buried."),
    dict(id="resurrection", seq=6, name="Resurrection and Ascension", short="Risen",
         span="Forty days, from the empty tomb to Olivet",
         summary="He rises on the third day and appears to his disciples in Jerusalem and in Galilee over "
                 "forty days. The Gospels narrate two walks in that time: the road to Emmaus and the way out "
                 "to the Mount of Olives."),
]

# The shore road between Capernaum and Magdala bends around the northwest corner of the lake.
SHORE_SOUTH = [["tabgha", "valley"], ["gennesaret", "valley"], ["magdala", "valley"]]
SHORE_NORTH = [["gennesaret", "valley"], ["tabgha", "valley"], ["capernaum", "valley"]]
# The pilgrim road by the Jordan valley, Capernaum to Jerusalem and back.
VALLEY_SOUTH = SHORE_SOUTH + [["sennabris", "valley"], ["scythopolis", "valley"], ["jericho", "valley"],
                              ["jerusalem", "steep"]]
VALLEY_NORTH = [["jericho", "steep"], ["scythopolis", "valley"], ["sennabris", "valley"],
                ["magdala", "valley"]] + SHORE_NORTH
OVER_OLIVET_IN = [["mount_olives", "steep"], ["jerusalem", "steep"]]   # Bethany to the temple
OVER_OLIVET_OUT = [["mount_olives", "steep"], ["bethany", "steep"]]   # the temple to Bethany


def E(title, kind, **refs):
    return dict(title=title, kind=kind, refs=refs)


def walk(basis, note, route):
    return dict(mode="Walking", basis=basis, note=note, route=route)


def sail(basis, note, route):
    return dict(mode="Boat", basis=basis, note=note, route=route)


def stop(place, phase, title, year, season, when, why, summary, harmony, events, leg=None, arrival=None,
         festival=None, differences=(), also=(), sources=()):
    return dict(place_id=place, phase_id=phase, title=title, year=year, season=season, when=when,
                arrival=arrival or ("leg" if leg else "appearance"), why=why, summary=summary,
                harmony_note=harmony, events=events, leg=leg, festival_id=festival,
                difference_ids=list(differences), also=list(also), sources=list(sources))


STOPS = [
    # ------------------------------------------------------------------ Phase 1
    stop("nazareth", "early_judean", "He leaves home", 0, "Autumn", "The months before the first Passover",
         why="The journey starts where he grew up. He was about thirty years old (Luke 3:23), and he went from "
             "Galilee to the Jordan to be baptized by John (Matthew 3:13).",
         summary="He left the village and the carpenter's trade and walked south to the river. Nazareth was a "
                 "small place. Nathanael of Cana asked whether anything good could come from it (John 1:46).",
         harmony="All four Gospels name Nazareth as his home. Matthew says the family settled there (Matthew "
                 "2:23). Luke tells of the boy growing up there (Luke 2:39-40, 51-52). Mark first names "
                 "Nazareth when Jesus comes to be baptized (Mark 1:9).",
         events=[E("Nazareth is his home town", "Event", matthew="Matthew 2:23", luke="Luke 2:39-40, 51-52",
                   john="John 1:45-46"),
                 E("He leaves Nazareth for the Jordan", "Event", matthew="Matthew 3:13", mark="Mark 1:9")],
         arrival="start", sources=["fiensy_strange"]),
    stop("bethany_jordan", "early_judean", "The baptism", 0, "Autumn", "Summer or autumn, by Hoehner's "
                                                                       "reckoning",
         why="John was baptizing here, across from Jericho. Jesus came to be baptized with the people he "
             "came to save, to fulfill all righteousness (Matthew 3:15).",
         summary="John baptized him in the Jordan. The Spirit came down on him like a dove, and a voice from "
                 "heaven called him the beloved Son.",
         harmony="Matthew, Mark and Luke narrate the baptism. John's Gospel has no baptism scene. In it the "
                 "Baptist says he saw the Spirit descend like a dove (John 1:32-34), and John 1:28 names the "
                 "place where he was baptizing.",
         events=[E("John baptizes him in the Jordan", "Event", matthew="Matthew 3:13-17", mark="Mark 1:9-11",
                   luke="Luke 3:21-22")],
         leg=walk("Text", "Matthew says he came from Galilee to the Jordan (Matthew 3:13). Mark says he came "
                          "from Nazareth in Galilee (Mark 1:9). The model takes the Harod valley down to "
                          "Scythopolis and the valley road south to the fords east of Jericho.",
                  [["scythopolis", "valley"], ["jericho", "valley"], ["bethany_jordan", "valley"]]),
         sources=["riesner_bethany", "madaba_map", "hoehner_chronology"]),
    stop("wilderness", "early_judean", "Forty days in the wilderness", 0, "Winter", "Forty days",
         why="The Spirit led him there at once (Mark 1:12). He went to be tested as Israel was tested in the "
             "wilderness, and to stand where Israel fell.",
         summary="He fasted forty days. The devil tempted him three times, and he answered each time from "
                 "Deuteronomy. Then angels came and served him.",
         harmony="Mark tells it in two verses. Matthew and Luke give the three temptations and differ in the "
                 "order of the last two.",
         events=[E("The devil tempts him", "Event", matthew="Matthew 4:1-11", mark="Mark 1:12-13",
                   luke="Luke 4:1-13")],
         leg=walk("Text", "The Spirit led him from the Jordan into the wilderness (Luke 4:1). The model climbs "
                          "from the Jericho plain to the ridge that tradition names. The Gospels give no site.",
                  [["jericho", "valley"], ["wilderness", "steep"]]),
         differences=["temptation_order"]),
    stop("bethany_jordan", "early_judean", "The first disciples", 0, "Winter", "Late winter",
         why="John's Gospel finds him at Bethany beyond the Jordan, where the Baptist was baptizing (John "
             "1:28-29). The Baptist had told the men sent from Jerusalem that one stood among them whom they "
             "did not know (John 1:19, 26).",
         summary="John saw him walk by and said, 'Look, the Lamb of God!' Andrew and another disciple followed "
                 "him and stayed the day. Andrew brought his brother Simon. The next day Jesus called Philip, "
                 "and Philip found Nathanael.",
         harmony="Only John records these days. They help explain why the fishermen left their nets so quickly "
                 "when he called them later in Galilee.",
         events=[E("The Baptist names the Lamb of God", "Encounter", john="John 1:29-34"),
                 E("Andrew, Simon, Philip and Nathanael follow", "Encounter", john="John 1:35-51")],
         leg=walk("Text", "John's Gospel sets the scene at Bethany beyond the Jordan, where the Baptist "
                              "was baptizing (John 1:28). The next day the Baptist saw Jesus coming toward him "
                              "(John 1:29). The Gospel does not say where Jesus had been. The model walks down "
                              "to Jericho and out to the fords.",
                  [["jericho", "steep"], ["bethany_jordan", "valley"]]),
         differences=["first_disciples"]),
    stop("cana", "early_judean", "Water into wine", 0, "Winter", "Late winter, on the third day (John 2:1)",
         why="He went home to Galilee with his new disciples. His mother was at a wedding in Cana, and they "
             "were invited (John 2:1-2).",
         summary="The wine ran out. He had the servants fill six stone jars with water, and it became wine, "
                 "better than the first. John calls it the first of his signs and says his disciples believed "
                 "in him.",
         harmony="Only John tells of Cana. The Synoptics pass from the temptation to the later ministry "
                 "in Galilee.",
         events=[E("Water becomes wine at a wedding", "Miracle", john="John 2:1-11")],
         leg=walk("Text", "He decided to go to Galilee (John 1:43) and was at Cana on the third day (John 2:1). "
                          "The model goes up the Jordan valley to Scythopolis and across the hills. From the "
                          "southern fords that is a hard march for three days.",
                  [["scythopolis", "valley"], ["cana", "hill"]]),
         sources=["mccollough_cana"]),
    stop("capernaum", "early_judean", "A few days by the lake", 1, "Spring", "Days before Passover",
         why="He went down from Cana to Capernaum, on the lake. He stayed a short while before the feast.",
         summary="He stayed a few days with his mother, his brothers and his disciples. Then he went up to "
                 "Jerusalem for the Passover.",
         harmony="John alone records this first visit. Capernaum becomes his base after the return from "
                 "Judea (Matthew 4:13).",
         events=[E("A short stay with family and disciples", "Event", john="John 2:12")],
         leg=walk("Text", "John says he went down to Capernaum with his family and his disciples (John 2:12). "
                          "The road drops through the Arbel pass to the lake at Magdala and follows the shore.",
                  [["magdala", "hill"]] + SHORE_NORTH)),
    stop("jerusalem", "early_judean", "The first Passover", 1, "Spring", "Passover, in the month of Nisan",
         why="The Law called every man of Israel to the feast (Deuteronomy 16:16). John says he went up when "
             "the Passover was near (John 2:13).",
         summary="He found traders and money-changers in the temple courts and drove them out with a whip of "
                 "cords. Asked for a sign, he spoke of raising the temple in three days. A Pharisee named "
                 "Nicodemus came by night and heard that he must be born again.",
         harmony="Only John records this visit. The Synoptics tell of a temple cleansing in the last week.",
         events=[E("He clears the temple courts", "Event", john="John 2:13-22"),
                 E("Signs at the feast", "Miracle", john="John 2:23-25"),
                 E("Nicodemus comes by night", "Teaching", john="John 3:1-21")],
         leg=walk("Text", "He went up to Jerusalem for the Passover (John 2:13). John gives no route. From the "
                          "lake the plain road runs down the Jordan valley to Jericho and climbs to the city.",
                  VALLEY_SOUTH),
         festival="passover_1", differences=["temple_cleansing", "passovers_length"],
         sources=["carson_john", "morris_john", "dorsey_roads"]),
    stop("judea_jordan", "early_judean", "Baptizing in Judea", 1, "Summer", "Summer and autumn",
         why="After the feast he stayed in Judea. His disciples baptized, and the crowds that had gone to "
             "John began to come to him.",
         summary="He remained in the countryside for some months. John the Baptist, baptizing farther north at "
                 "Aenon, said that Jesus must increase and he himself must decrease. When the Pharisees heard "
                 "that he was making more disciples than John, Jesus left for Galilee.",
         harmony="Only John records the Judean months. The Synoptics resume when John is arrested and Jesus "
                 "withdraws to Galilee (Matthew 4:12; Mark 1:14).",
         events=[E("He stays in Judea and his disciples baptize", "Event", john="John 3:22-36"),
                 E("He leaves when the Pharisees take notice", "Event", john="John 4:1-3")],
         leg=walk("Stand-in", "He went into the Judean countryside and baptized (John 3:22). John names a "
                              "district and no town. The model sets it at the river below Jericho.",
                  [["jericho", "steep"], ["judea_jordan", "valley"]])),
    stop("sychar", "early_judean", "The woman at the well", 1, "Winter",
         "Four months before harvest (John 4:35)",
         why="The ridge road through Samaria was the short way home. John says he had to go this way "
             "(John 4:4).",
         summary="Tired from the road, he sat by Jacob's well about the sixth hour and asked a Samaritan "
                 "woman for a drink. He told her of living water and of worship in spirit and truth, and "
                 "said plainly that he was the Messiah. The town asked him to stay, and he stayed two days.",
         harmony="Only John tells it. It is the first recorded time he names himself Messiah, and he says it "
                 "to a Samaritan.",
         events=[E("He speaks with a Samaritan woman at Jacob's well", "Encounter", john="John 4:4-26"),
                 E("The fields are ripe for harvest", "Teaching", john="John 4:27-38"),
                 E("Two days in a Samaritan town", "Event", john="John 4:39-42")],
         leg=walk("Text", "He left Judea for Galilee and had to pass through Samaria (John 4:3-4). He came to "
                          "a town of Samaria called Sychar (John 4:5). The model climbs from the Jordan to the "
                          "ridge at Bethel and follows the ridge road north to Jacob's well.",
                  [["jericho", "valley"], ["bethel", "steep"], ["sychar", "hill"]]),
         sources=["jos_ant_13_255"]),
    stop("cana", "early_judean", "Back in Galilee", 1, "Winter", "Winter",
         why="John's Gospel says he left Judea when the Pharisees learned that he was gaining more disciples "
             "than the Baptist (John 4:1-3). Matthew and Mark tie the move to the Baptist's arrest (Matthew "
             "4:12; Mark 1:14). He went north into Galilee and began to preach there (Mark 1:14-15).",
         summary="The Galileans welcomed him, for they had seen what he did at the feast. At Cana a royal "
                 "official begged him to come down to Capernaum, where his son lay dying. 'Go,' said Jesus. "
                 "'Your son will live.' The fever left the boy at that hour, a day's walk away.",
         harmony="All four mark the return to Galilee. John alone tells of the official's son, the second "
                 "sign at Cana (John 4:54).",
         events=[E("He comes into Galilee preaching the kingdom", "Teaching", matthew="Matthew 4:12, 17",
                   mark="Mark 1:14-15", luke="Luke 4:14-15", john="John 4:43-45"),
                 E("An official's son healed at a distance", "Miracle", john="John 4:46-54")],
         leg=walk("Text", "After two days he went on to Galilee and came again to Cana (John 4:43-46). The "
                          "model follows the ridge road to Ginae and crosses the Jezreel plain.",
                  [["ginae", "hill"], ["cana", "hill"]])),
    # ------------------------------------------------------------------ Phase 2
    stop("nazareth", "galilean", "Rejected at Nazareth", 1, "Winter", "Winter",
         why="He came back to his own town and went to the synagogue on the Sabbath, as his custom was.",
         summary="He read from Isaiah, 'The Spirit of the Lord is on Me,' and said the Scripture was fulfilled "
                 "that day. When he spoke of God's mercy to a widow of Sidon and to Naaman the Syrian, the "
                 "town drove him to the brow of the hill to throw him down. He passed through them and went "
                 "away.",
         harmony="Luke places this rejection at the opening of the Galilean ministry. Matthew and Mark "
                 "record a rejection at Nazareth later.",
         events=[E("He reads Isaiah in the synagogue and is driven out", "Teaching", luke="Luke 4:16-30")],
         leg=walk("Text", "Luke brings him to Nazareth, the town where he grew up (Luke 4:16). It is a short "
                          "walk over the hills from Cana.",
                  [["nazareth", "hill"]]),
         differences=["nazareth_rejection"]),
    stop("capernaum", "galilean", "A home by the lake", 1, "Winter", "Late winter",
         why="Nazareth had refused him. Matthew says he left and made his home in Capernaum (Matthew 4:13). "
             "Capernaum sat on the north shore of the lake. The Gospels place a synagogue there (Mark 1:21) "
             "and the home of Simon and Andrew (Mark 1:29).",
         summary="He made the town his base. He called Simon, Andrew, James and John from their boats. On "
                 "the Sabbath he cast out an unclean spirit in the synagogue and healed Simon's "
                 "mother-in-law of a fever. At sundown he healed the sick of the whole town at the door.",
         harmony="Matthew sees Isaiah fulfilled: light in Galilee of the Gentiles (Matthew 4:14-16). Mark and "
                 "Luke give the Sabbath in order. Matthew places the healing of Simon's mother-in-law later, "
                 "among the miracles of chapters 8 and 9.",
         events=[E("He settles in Capernaum", "Event", matthew="Matthew 4:13-16", luke="Luke 4:31"),
                 E("Four fishermen leave their nets", "Encounter", matthew="Matthew 4:18-22",
                   mark="Mark 1:16-20", luke="Luke 5:1-11"),
                 E("An unclean spirit cast out in the synagogue", "Miracle", mark="Mark 1:21-28",
                   luke="Luke 4:31-37"),
                 E("Simon's mother-in-law and the crowd at sundown", "Miracle", matthew="Matthew 8:14-17",
                   mark="Mark 1:29-34", luke="Luke 4:38-41")],
         leg=walk("Text", "Matthew says he left Nazareth and made his home in Capernaum by the lake (Matthew "
                          "4:13). Luke says he went down (Luke 4:31): the road falls from the hills to a lake "
                          "below sea level.",
                  [["magdala", "hill"]] + SHORE_NORTH),
         differences=["first_disciples", "matthew_arrangement"], sources=["loffreda_capernaum"]),
    stop("chorazin", "galilean", "The first tour of Galilee", 1, "Winter", "Late winter",
         why="He rose before dawn to pray. When Simon and the others found him he said, 'Let us go on to the "
             "neighboring towns so I can preach there as well, for that is why I have come' (Mark 1:38).",
         summary="He preached in synagogues across Galilee and healed every kind of sickness. A leper knelt "
                 "and said, 'If You are willing, You can make me clean.' Jesus touched him, and he was clean. "
                 "Jesus told him to tell no one. The man spread the news, and Jesus could no longer enter a "
                 "town openly. He stayed in solitary places.",
         harmony="All three Synoptics record the tour and the leper. Luke 4:44 reads 'Judea' where Matthew "
                 "4:23 and Mark 1:39 say Galilee. Some manuscripts of Luke read Galilee there, and Luke can "
                 "use Judea for the whole Jewish land (Luke 23:5). Mark puts the leper right after the tour "
                 "(Mark 1:40-45). Luke puts him after the catch of fish (Luke 5:12). Matthew puts him after "
                 "the Sermon on the Mount, by topic. The map follows Mark's order.",
         events=[E("He preaches in synagogues across Galilee", "Teaching", matthew="Matthew 4:23-25",
                   mark="Mark 1:35-39", luke="Luke 4:42-44"),
                 E("A leper made clean", "Miracle", matthew="Matthew 8:2-4", mark="Mark 1:40-45",
                   luke="Luke 5:12-16")],
         leg=walk("Stand-in", "Mark says he preached in synagogues through all Galilee (Mark 1:39). No Gospel "
                              "lists the towns. The model pins the tour to Chorazin, which he later named "
                              "among the towns that saw most of his works (Matthew 11:20-21). The real tour "
                              "was far longer.",
                  [["chorazin", "steep"]]),
         differences=["matthew_arrangement"]),
    stop("capernaum", "galilean", "Authority to forgive", 1, "Winter", "Late winter",
         why="He came home after the tour, and word spread that he was in the house.",
         summary="Four men lowered a paralytic through the roof. Jesus forgave his sins and then healed him "
                 "to show he had the authority. He called Matthew from the tax booth and ate with tax "
                 "collectors. Asked why his disciples did not fast, he spoke of a bridegroom and of new wine.",
         harmony="Mark and Luke keep these three scenes together and early. Matthew places them in chapter 9, "
                 "after the storm and the Gadarenes.",
         events=[E("A paralytic forgiven and healed", "Miracle", matthew="Matthew 9:1-8", mark="Mark 2:1-12",
                   luke="Luke 5:17-26"),
                 E("Matthew called from the tax booth", "Encounter", matthew="Matthew 9:9-13",
                   mark="Mark 2:13-17", luke="Luke 5:27-32"),
                 E("The question about fasting", "Teaching", matthew="Matthew 9:14-17", mark="Mark 2:18-22",
                   luke="Luke 5:33-39")],
         leg=walk("Text", "He went back to Capernaum a few days later (Mark 2:1). Before that Mark has him "
                          "staying out in solitary places and names none of them (Mark 1:45). The model walks "
                          "back down from Chorazin.",
                  [["capernaum", "steep"]]),
         differences=["matthew_arrangement"]),
    stop("jerusalem", "galilean", "The pool of Bethesda", 2, "Spring", "A feast of the Jews (John 5:1)",
         why="He went up for a feast that John leaves unnamed.",
         summary="At the pool of Bethesda he told a man who had been an invalid for thirty-eight years to take "
                 "up his bed and walk. It was the Sabbath. Challenged, he said, 'To this very day My Father is "
                 "at His work, and I too am working.' They sought to kill him, because he made himself equal "
                 "with God.",
         harmony="Only John records this visit. If the feast was a Passover, it is the second of four, and "
                 "the ministry ran about three and a half years.",
         events=[E("An invalid healed at Bethesda on the Sabbath", "Miracle", john="John 5:1-18"),
                 E("The Son gives life and judges", "Teaching", john="John 5:19-47")],
         leg=walk("Text", "John says he went up to Jerusalem for a feast of the Jews (John 5:1). He gives no "
                          "route. The model takes the valley road by Jericho again.",
                  VALLEY_SOUTH),
         festival="unnamed_feast", differences=["passovers_length"],
         sources=["hoehner_chronology", "robertson_harmony"]),
    stop("capernaum", "galilean", "Lord of the Sabbath", 2, "Spring", "Spring, with heads of grain in the fields",
         why="The dispute about the Sabbath began in Jerusalem and went on in Galilee.",
         summary="His disciples picked grain on a Sabbath, and he said the Son of Man is lord of the Sabbath. "
                 "In the synagogue he healed a man with a withered hand while the Pharisees watched. They "
                 "went out and plotted with the Herodians to destroy him. He withdrew to the lake, and "
                 "crowds came from Judea, Idumea, Tyre and Sidon.",
         harmony="The three Synoptics agree on the order: the grainfields and then the withered hand. No town "
                 "is named. Mark's 'again' (Mark 3:1) points to the synagogue at Capernaum. Matthew sets both "
                 "scenes later, after the mission of the Twelve (Matthew 12:1-14).",
         events=[E("Grain picked on the Sabbath", "Teaching", matthew="Matthew 12:1-8", mark="Mark 2:23-28",
                   luke="Luke 6:1-5"),
                 E("A withered hand restored", "Miracle", matthew="Matthew 12:9-14", mark="Mark 3:1-6",
                   luke="Luke 6:6-11"),
                 E("Crowds at the lakeshore", "Miracle", matthew="Matthew 12:15-21", mark="Mark 3:7-12")],
         leg=walk("Inferred", "No Gospel narrates the road from Jerusalem. The Synoptics show him walking "
                              "through grainfields on a Sabbath (Mark 2:23). They name no place. The model "
                              "puts him back in Capernaum by the valley road.",
                  VALLEY_NORTH),
         differences=["matthew_arrangement"]),
    stop("mount_beatitudes", "galilean", "The Twelve and the Sermon", 2, "Summer", "Early summer",
         why="He went up the mountain and spent the whole night in prayer. In the morning he chose twelve "
             "from his disciples and named them apostles (Luke 6:12-13).",
         summary="He appointed the Twelve to be with him and to be sent out. Then he sat and taught the "
                 "crowd: the Beatitudes, the law fulfilled, prayer, and the house built on rock. The people "
                 "were astonished, for he taught as one who had authority.",
         harmony="Matthew gives 107 verses of teaching (Matthew 5:3-7:27) and Luke 30 (Luke 6:20-49). Mark "
                 "records the choosing of the Twelve and has no sermon.",
         events=[E("He chooses the Twelve", "Event", mark="Mark 3:13-19", luke="Luke 6:12-16"),
                 E("The Sermon on the Mount", "Teaching", matthew="Matthew 5:1-7:29", luke="Luke 6:17-49")],
         leg=walk("Text", "Mark says he went up on the mountain (Mark 3:13). Luke says he went out to the "
                          "mountain to pray (Luke 6:12). The hill is unnamed. Tradition points to the slope "
                          "above the Seven Springs.",
                  [["mount_beatitudes", "hill"]]),
         differences=["sermon_mount_plain"], sources=["calvin_harmony"]),
    stop("capernaum", "galilean", "A centurion's faith", 2, "Summer", "Summer",
         why="He came down from the mountain and went home.",
         summary="A centurion's servant lay near death. The officer sent word that Jesus need only say the "
                 "word. Jesus marveled and said he had found no such faith in Israel. The servant was healed "
                 "that hour.",
         harmony="Matthew and Luke both set this soon after the Sermon. Matthew has the centurion speak for "
                 "himself. Luke has him send Jewish elders and then friends.",
         events=[E("A centurion's servant healed by a word", "Miracle", matthew="Matthew 8:1, 5-13",
                   luke="Luke 7:1-10")],
         leg=walk("Text", "When he had finished, he entered Capernaum (Luke 7:1; Matthew 8:5). It is a short "
                          "walk down the hill.",
                  [["capernaum", "hill"]]),
         differences=["centurion"]),
    stop("nain", "galilean", "A widow's son", 2, "Summer", "Summer",
         why="Luke gives no reason. He was on the road with a crowd and met a funeral at the town gate.",
         summary="A widow was burying her only son. He had compassion on her and touched the bier. 'Young "
                 "man,' he said, 'I tell you, get up!' The dead man sat up. Soon after, John the Baptist sent "
                 "from prison to ask if he was the one to come. Jesus toured the towns again with the Twelve "
                 "and with women who paid the costs.",
         harmony="Only Luke tells of Nain. Matthew and Luke share John's question. Matthew tells it after the "
                 "mission of the Twelve (Matthew 11:1-2). The map follows Luke's order. Luke alone records the "
                 "woman who wept at a Pharisee's table and the women who provided for the company. The towns "
                 "of these scenes are unnamed.",
         events=[E("A widow's son raised at the town gate", "Miracle", luke="Luke 7:11-17"),
                 E("John's question from prison", "Teaching", matthew="Matthew 11:2-19", luke="Luke 7:18-35"),
                 E("Woes on the lake towns and the easy yoke", "Teaching", matthew="Matthew 11:20-30"),
                 E("A forgiven woman at a Pharisee's table", "Encounter", luke="Luke 7:36-50"),
                 E("A second tour, with the women who gave", "Event", luke="Luke 8:1-3")],
         leg=walk("Text", "Luke says he went soon afterward to a town called Nain, with his disciples and a "
                          "large crowd (Luke 7:11). The road climbs from the lake past Mount Tabor.",
                  SHORE_SOUTH + [["nain", "hill"]]),
         differences=["bethany_anointing"]),
    stop("capernaum", "galilean", "Parables by the sea", 2, "Autumn", "Autumn",
         why="The tour brought him back to Capernaum. Scribes who had come down from Jerusalem were saying he "
             "was possessed.",
         summary="The scribes said he cast out demons by Beelzebul. He answered that a house divided cannot "
                 "stand. His mother and brothers came for him, and he said that whoever does the will of God "
                 "is his family. That day he sat in a boat and taught the crowd on the shore in parables: "
                 "the sower, the weeds and the mustard seed among them.",
         harmony="Matthew gathers seven parables in chapter 13. Mark gives a shorter set with the seed that "
                 "grows by itself, which only he records. Luke places a Beelzebul dispute later (Luke "
                 "11:14-23) and the visit of his family after the parables (Luke 8:19-21).",
         events=[E("The Beelzebul charge", "Teaching", matthew="Matthew 12:22-37", mark="Mark 3:20-30"),
                 E("The sign of Jonah", "Teaching", matthew="Matthew 12:38-45"),
                 E("His true family", "Teaching", matthew="Matthew 12:46-50", mark="Mark 3:31-35",
                   luke="Luke 8:19-21"),
                 E("Parables from the boat and in the house", "Teaching", matthew="Matthew 13:1-53", mark="Mark 4:1-34",
                   luke="Luke 8:4-18")],
         leg=walk("Text", "Mark says Jesus went home, and a crowd gathered so that he and his disciples "
                              "could not even eat (Mark 3:20). Mark does not name the town here. Mark 2:1 puts "
                              "his home at Capernaum. The model returns by Magdala and the shore.",
                  [["magdala", "hill"]] + SHORE_NORTH)),
    stop("gergesa", "galilean", "The storm and the tombs", 2, "Autumn",
         "The evening after the parables (Mark 4:35)",
         why="He left the crowd and crossed to Gentile country. The Gospels give no reason. The only thing "
             "they record on that shore is the healing among the tombs.",
         summary="A windstorm filled the boat while he slept on the cushion. He rebuked the wind, and the "
                 "sea was calm. On the far shore a man with a legion of demons met him from the tombs. The "
                 "demons went into a herd of pigs, which ran down the bank and drowned. The people asked him "
                 "to leave. He sent the man home to tell what the Lord had done.",
         harmony="All three Synoptics tell both stories in the same order. They differ on the name of the "
                 "district and on whether one man or two came out. Matthew sets two would-be followers at the "
                 "shore before the crossing (Matthew 8:19-22). Luke has the same sayings on the road (Luke "
                 "9:57-62). Robertson prints the two side by side just before the journey to Jerusalem begins, "
                 "and leaves them out of the lake crossing. The map keeps each where its Gospel has it.",
         events=[E("Two men ask to follow him", "Encounter", matthew="Matthew 8:19-22"),
                 E("He stills the storm", "Miracle", matthew="Matthew 8:18, 23-27", mark="Mark 4:35-41",
                   luke="Luke 8:22-25"),
                 E("Legion and the swine", "Miracle", matthew="Matthew 8:28-34", mark="Mark 5:1-20",
                   luke="Luke 8:26-39")],
         leg=sail("Text", "That evening he said to the disciples, 'Let us cross to the other side' (Mark "
                          "4:35). They arrived on the other side, in the region of the Gerasenes (Mark 5:1). "
                          "Matthew reads the region of the Gadarenes (Matthew 8:28). Kursi is a place on the "
                          "east shore with a steep bank near the water.",
                  [["gergesa", "lake"]]),
         differences=["gadarene_demoniac", "matthew_arrangement"],
         sources=["tzaferis_kursi", "wachsmann_boat", "robertson_harmony"]),
    stop("capernaum", "galilean", "Jairus and the woman in the crowd", 2, "Autumn", "Autumn",
         why="The people of the east shore had asked him to go. A crowd was waiting on the west.",
         summary="Jairus, a ruler of the synagogue, begged him to come to his dying daughter. On the way a "
                 "woman who had bled for twelve years touched his cloak and was healed. Word came that the "
                 "girl was dead. He took her by the hand and said, 'Talitha koum!' and she got up.",
         harmony="Mark tells it at greatest length, with the Aramaic words. Matthew gives it in nine verses "
                 "and adds two blind men and a mute man healed afterward.",
         events=[E("Jairus's daughter and the woman who touched him", "Miracle", matthew="Matthew 9:18-26",
                   mark="Mark 5:21-43", luke="Luke 8:40-56"),
                 E("Two blind men and a mute man", "Miracle", matthew="Matthew 9:27-34")],
         leg=sail("Text", "Mark says he crossed back in the boat, and a large crowd gathered around him beside "
                          "the sea (Mark 5:21). Matthew says he crossed over and came to his own town (Matthew "
                          "9:1). Neither verse names the town. Matthew 4:13 says he lived in Capernaum.",
                  [["capernaum", "lake"]]),
         differences=["matthew_arrangement"]),
    stop("nazareth", "galilean", "Nazareth again, and the Twelve sent out", 2, "Winter", "Winter",
         why="He gave his own town a second hearing, this time with his disciples beside him.",
         summary="They knew him as the carpenter, Mary's son, and took offense. He marveled at their unbelief. Then "
                 "he went among the villages teaching, and sent the Twelve out two by two with authority "
                 "over unclean spirits. Herod Antipas heard of it and thought John, whom he had beheaded, "
                 "was raised.",
         harmony="Matthew and Mark record this visit. The third tour and the mission of the Twelve have no "
                 "itinerary, so this stop stands for them. Matthew tells of the mission earlier, before the "
                 "parables (Matthew 10:1-42).",
         events=[E("Nazareth refuses him again", "Teaching", matthew="Matthew 13:54-58", mark="Mark 6:1-6"),
                 E("A third tour, and the Twelve sent out", "Event", matthew="Matthew 9:35-11:1",
                   mark="Mark 6:6-13", luke="Luke 9:1-6"),
                 E("Herod hears, and John is dead", "Event", matthew="Matthew 14:1-12", mark="Mark 6:14-29",
                   luke="Luke 9:7-9")],
         leg=walk("Text", "Mark says he left there and came to his hometown with his disciples (Mark 6:1). "
                          "Mark does not name the town. Luke calls Nazareth the place where he had been "
                          "brought up (Luke 4:16).",
                  SHORE_SOUTH + [["nazareth", "hill"]]),
         differences=["nazareth_rejection", "matthew_arrangement"]),
    stop("capernaum", "galilean", "The Twelve return", 3, "Spring", "Just before Passover",
         why="The Twelve came back from their mission, and news came that John was dead. He wanted to take "
             "them somewhere quiet.",
         summary="So many were coming and going that they had no time to eat. He said, 'Come with Me privately "
                 "to a solitary place, and let us rest for a while.'",
         harmony="Mark and Luke connect the withdrawal to the apostles' return. Matthew connects it to the "
                 "news of John's death.",
         events=[E("The Twelve report, and he calls them to rest", "Event", mark="Mark 6:30-31",
                   luke="Luke 9:10"),
                 E("Word of John's death reaches him", "Event", matthew="Matthew 14:12-13")],
         leg=walk("Inferred", "Mark says the apostles gathered around Jesus and brought him news of all they "
                              "had done and taught (Mark 6:30). Luke says they returned (Luke 9:10). No Gospel "
                              "names the place or says that Jesus traveled. The boat that leaves next points "
                              "to the harbor at Capernaum.",
                  [["magdala", "hill"]] + SHORE_NORTH)),
    stop("bethsaida_plain", "galilean", "Five thousand fed", 3, "Spring", "Passover was near (John 6:4)",
         why="He took the Twelve away to rest after he heard of the Baptist's death. The crowd reached the "
             "place before the boat, and he had compassion on them.",
         summary="He taught them and healed their sick until evening. Then he took five loaves and two fish, "
                 "gave thanks, and fed five thousand men, with twelve baskets left over. The crowd meant to "
                 "make him king by force, and he went up the mountain alone.",
         harmony="This is the one miracle of the ministry that all four Gospels record. John adds the "
                 "season, the boy with the loaves and the crowd's plan to crown him.",
         events=[E("Five thousand fed with five loaves and two fish", "Miracle", matthew="Matthew 14:13-21",
                   mark="Mark 6:32-44", luke="Luke 9:10-17", john="John 6:1-15")],
         leg=sail("Text", "Mark says they left by boat for a solitary place (Mark 6:32). Luke names a town "
                          "called Bethsaida (Luke 9:10) and John the far side of the sea (John 6:1). The crowd "
                          "ran on foot from the towns and arrived first (Mark 6:33).",
                  [["bethsaida_plain", "lake"]]),
         festival="passover_3", differences=["passovers_length"]),
    stop("gennesaret", "galilean", "Walking on the sea", 3, "Spring", "That night and the next day",
         why="He sent the Twelve away from a crowd that wanted a king, and stayed behind to pray.",
         summary="About the fourth watch he came to them walking on the sea. Peter stepped out toward him and "
                 "began to sink, and Jesus caught him. The wind ceased and they worshiped him. At Gennesaret "
                 "the people carried their sick to him on their beds, and all who touched the fringe of his "
                 "garment were made well.",
         harmony="Matthew, Mark and John tell of the walking on the water. Only Matthew records Peter on "
                 "the waves. Luke passes from the feeding to Peter's confession.",
         events=[E("He walks on the sea", "Miracle", matthew="Matthew 14:22-33", mark="Mark 6:45-52",
                   john="John 6:16-21"),
                 E("Healings at Gennesaret", "Miracle", matthew="Matthew 14:34-36", mark="Mark 6:53-56")],
         leg=sail("Text", "He sent the disciples ahead in the boat (Mark 6:45). They rowed against the wind "
                          "most of the night. He came to them walking on the sea and climbed into the boat "
                          "(Mark 6:48, 51), and they landed at Gennesaret (Mark 6:53). Mark gives the heading "
                          "as Bethsaida, and John as Capernaum (John 6:17). The model counts the whole "
                          "crossing as boat miles.",
                  [["gennesaret", "lake"]])),
    stop("capernaum", "galilean", "The Bread of Life", 3, "Spring", "The day after the feeding",
         why="The people he had fed came looking for him. He taught them in the synagogue.",
         summary="He told them, 'I am the bread of life.' He said no one can come to him unless the Father "
                 "draws him, and that he would raise that one on the last day. Many disciples turned back. "
                 "Peter said, 'Lord, to whom would we go? You have the words of eternal life.' Scribes from "
                 "Jerusalem then challenged him about unwashed hands, and he taught that what defiles comes "
                 "from the heart.",
         harmony="Only John records the discourse. Matthew and Mark record the dispute over tradition "
                 "that follows.",
         events=[E("The Bread of Life", "Teaching", john="John 6:22-71"),
                 E("What defiles a person", "Teaching", matthew="Matthew 15:1-20", mark="Mark 7:1-23")],
         leg=walk("Inferred", "The crowd went to Capernaum the next day to look for him (John 6:22-24) and "
                              "found him on the other side of the sea from where they had been (John 6:25). He "
                              "taught in the synagogue in Capernaum (John 6:59). John has the boat bound for "
                              "Capernaum (John 6:17), and Mark lands it at Gennesaret (Mark 6:53). No verse "
                              "narrates a move from Gennesaret, so the short walk up the shore is inferred.",
                  [["tabgha", "valley"], ["capernaum", "valley"]]),
         sources=["sproul_john"]),
    # ------------------------------------------------------------------ Phase 3
    stop("tyre", "withdrawals", "A Gentile mother's faith", 3, "Summer", "Early summer",
         why="Matthew says he withdrew to the district of Tyre and Sidon (Matthew 15:21). Mark says he entered "
             "a house and wanted no one to know (Mark 7:24). The region lay outside Antipas's Galilee.",
         summary="A Syrophoenician woman begged him to free her daughter from a demon. He tested her with a "
                 "saying about the children's bread. She answered that even the dogs eat the crumbs. He "
                 "praised her faith, and the girl was healed at home.",
         harmony="Matthew calls her a Canaanite, the old name for the people of that coast. Mark, writing "
                 "for Gentiles, calls her a Greek, Syrophoenician by birth.",
         events=[E("A Syrophoenician mother's faith", "Miracle", matthew="Matthew 15:21-28",
                   mark="Mark 7:24-30")],
         leg=walk("Text", "Mark says he left that place and went to the region of Tyre (Mark 7:24). Mark does "
                          "not name the place he left, and neither does Matthew (Matthew 15:21). The map sets "
                          "the scene before it at Capernaum, where he had taught in the synagogue (John 6:59). "
                          "The model crosses Upper Galilee by Gischala and goes down to the coast.",
                  [["gischala", "steep"], ["tyre", "hill"]]),
         sources=["jos_apion_1_70"]),
    stop("sidon", "withdrawals", "North through Sidon", 3, "Summer", "Summer",
         why="Mark gives no reason. The route he reports is a wide loop north and then east (Mark 7:31).",
         summary="Mark gives the route in one verse and records no event. Sidon is the farthest north the "
                 "Gospels take him.",
         harmony="Only Mark says he went through Sidon (Mark 7:31). Matthew names the district of Tyre and "
                 "Sidon (Matthew 15:21) and says he moved on from there to the Sea of Galilee (Matthew 15:29).",
         events=[E("He passes through Sidon", "Event", mark="Mark 7:31")],
         leg=walk("Text", "Mark says he left the region of Tyre and went by way of Sidon (Mark 7:31). The "
                          "coast road runs north past Zarephath.",
                  [["zarephath", "valley"], ["sidon", "valley"]])),
    stop("decapolis_shore", "withdrawals", "Four thousand fed", 3, "Summer", "Summer",
         why="He came to the lake from the Gentile side. The man from the tombs had been telling his story "
             "in the Decapolis for months (Mark 5:20).",
         summary="They brought him a deaf man who could hardly speak. He put his fingers in the man's ears and "
                 "said, 'Ephphatha!' which means 'Be opened!' Crowds came to the hillside for three days, and "
                 "he healed the lame and the blind. Then he fed four thousand with seven loaves, and seven "
                 "baskets were left.",
         harmony="Matthew and Mark record both feedings, and Jesus later speaks of them as two (Mark 8:19-20). "
                 "The setting is Gentile, and Matthew says the crowd glorified the God of Israel (Matthew "
                 "15:31).",
         events=[E("A deaf man hears", "Miracle", mark="Mark 7:32-37"),
                 E("Crowds healed on the hillside", "Miracle", matthew="Matthew 15:29-31"),
                 E("Four thousand fed with seven loaves", "Miracle", matthew="Matthew 15:32-38",
                   mark="Mark 8:1-9")],
         leg=walk("Stand-in", "From Sidon he went to the Sea of Galilee and into the region of the Decapolis "
                              "(Mark 7:31). Mark names no town there. The pin marks the harbor below Hippos. The model "
                          "goes by Caesarea Philippi and down the east side of the Jordan, which keeps the "
                          "road outside Antipas's Galilee.",
                  [["caesarea_philippi", "hill"], ["bethsaida_plain", "hill"], ["gergesa", "valley"],
                   ["decapolis_shore", "valley"]]),
         sources=["pliny_nh_5_74"]),
    stop("magdala", "withdrawals", "A sign demanded", 3, "Summer", "Summer",
         why="He crossed back to the Jewish shore after the feeding.",
         summary="Pharisees and Sadducees came to test him and asked for a sign from heaven. He sighed "
                 "deeply and said no sign would be given except the sign of Jonah. He left them and got "
                 "back into the boat.",
         harmony="Matthew and Mark both record it. Neither of their place names is known from other sources, "
                 "and both are often linked with Magdala, though that is uncertain.",
         events=[E("The Pharisees demand a sign", "Teaching", matthew="Matthew 15:39-16:4",
                   mark="Mark 8:10-13")],
         leg=sail("Text", "Mark says he took the boat with his disciples to the district of Dalmanutha (Mark "
                          "8:10). Matthew calls it Magadan (Matthew 15:39). The map sets both on the Magdala "
                          "shore.",
                  [["magdala", "lake"]]),
         sources=["rainey_notley"]),
    stop("bethsaida", "withdrawals", "A blind man sees in two stages", 3, "Summer", "Summer",
         why="He left the Pharisees and headed north with the Twelve, out of Galilee again.",
         summary="In the boat he warned them about the leaven of the Pharisees and of Herod. They had one "
                 "loaf and thought he meant bread. At Bethsaida he led a blind man out of the village and "
                 "laid hands on him twice. The man first saw people like trees walking, and then saw "
                 "everything clearly.",
         harmony="Only Mark records this healing. It is the only miracle in the Gospels done in two steps, "
                 "and Mark sets it just before the disciples begin to see who Jesus is.",
         events=[E("The leaven of the Pharisees", "Teaching", matthew="Matthew 16:5-12", mark="Mark 8:14-21"),
                 E("A blind man healed in two stages", "Miracle", mark="Mark 8:22-26")],
         leg=sail("Text", "He left the Pharisees, took the boat again and crossed the lake (Mark 8:13). They "
                          "reached Bethsaida (Mark 8:22).",
                  [["bethsaida", "lake"]]),
         sources=["notley_bethsaida"]),
    stop("caesarea_philippi", "withdrawals", "You are the Christ", 3, "Summer", "Late summer",
         why="He took the Twelve far from the crowds, to Gentile villages under Mount Hermon, where he could "
             "question them alone.",
         summary="He asked, 'Who do you say I am?' Peter answered, 'You are the Christ, the Son of the living "
                 "God.' Jesus said he would build his church, and the gates of Hades would never prevail "
                 "against it. From that time he began to tell them plainly that he must suffer, be killed, and "
                 "rise on the third day.",
         harmony="All three Synoptics record the confession and the first prediction of the cross. Only "
                 "Matthew records the words about the church and the keys.",
         events=[E("Peter's confession", "Teaching", matthew="Matthew 16:13-20", mark="Mark 8:27-30",
                   luke="Luke 9:18-21"),
                 E("He foretells his death and rising", "Teaching", matthew="Matthew 16:21-28",
                   mark="Mark 8:31-9:1", luke="Luke 9:22-27")],
         leg=walk("Text", "Mark says he went on with his disciples to the villages around Caesarea Philippi "
                          "(Mark 8:27). The road climbs north along the headwaters of the Jordan.",
                  [["caesarea_philippi", "hill"]]),
         sources=["heiser_unseen", "jos_ant_15_363"]),
    stop("hermon", "withdrawals", "The transfiguration", 3, "Summer", "Six days later (Mark 9:2)",
         why="A week after telling them he must die, he showed three of them his glory.",
         summary="His face shone like the sun, and his clothes became white as light. Moses and Elijah "
                 "appeared and spoke with him of his departure, which he was about to accomplish at Jerusalem. "
                 "A voice from the cloud said, 'This is My beloved Son. Listen to Him!' The next day at the "
                 "foot of the mountain he healed a boy whom the disciples could not help.",
         harmony="All three Synoptics tell it. Matthew and Mark say six days and Luke about eight. Luke "
                 "alone gives the subject of the talk with Moses and Elijah (Luke 9:31).",
         events=[E("He is transfigured before three disciples", "Event", matthew="Matthew 17:1-13",
                   mark="Mark 9:2-13", luke="Luke 9:28-36"),
                 E("A boy the disciples could not heal", "Miracle", matthew="Matthew 17:14-20",
                   mark="Mark 9:14-29", luke="Luke 9:37-43")],
         leg=walk("Text", "Six days later he took Peter, James and John up a high mountain, alone (Mark 9:2). "
                          "The Gospels leave it unnamed. Hermon rises above Caesarea Philippi. Tabor, the "
                          "traditional site, is far to the south.",
                  [["hermon", "steep"]]),
         differences=["transfiguration_days"], sources=["heiser_unseen", "enoch_6_6"]),
    stop("capernaum", "withdrawals", "The last days in Galilee", 3, "Autumn", "Before the Feast of Booths",
         why="He came home quietly to teach the Twelve. The feast was near, and his brothers wanted him to "
             "go up and show himself.",
         summary="He told them again that he would be delivered up and killed. At Capernaum the collectors "
                 "asked about the temple tax, and Jesus told Peter to cast a hook in the sea and promised a "
                 "four-drachma coin in the mouth of the first fish. The disciples had argued on the road about "
                 "who was greatest. He set a child among them and taught them to forgive seventy-seven times.",
         harmony="The Synoptics give the teaching at Capernaum. John gives the talk with his brothers, who "
                 "did not yet believe in him (John 7:5).",
         events=[E("He foretells his death again", "Teaching", matthew="Matthew 17:22-23", mark="Mark 9:30-32",
                   luke="Luke 9:43-45"),
                 E("The temple tax and the fish", "Miracle", matthew="Matthew 17:24-27"),
                 E("Who is the greatest", "Teaching", matthew="Matthew 18:1-35", mark="Mark 9:33-50",
                   luke="Luke 9:46-50"),
                 E("His brothers urge the feast", "Encounter", john="John 7:1-9")],
         leg=walk("Text", "Mark says they passed through Galilee and that he wanted no one to know it (Mark "
                          "9:30). They reached Capernaum (Mark 9:33). The model takes the road west of Lake "
                          "Semechonitis.",
                  [["caesarea_philippi", "steep"], ["semechonitis", "hill"], ["chorazin", "hill"],
                   ["capernaum", "steep"]])),
    # ------------------------------------------------------------------ Phase 4
    stop("ginae", "later_judean_perean", "Refused in Samaria", 3, "Autumn", "On the way to the feast",
         why="Luke says the days drew near for him to be taken up (Luke 9:51). He went by the direct road "
             "through Samaria, in private, after his brothers had gone up (John 7:10).",
         summary="The Samaritans would not receive him, because his face was set toward Jerusalem. James and "
                 "John asked to call down fire. He rebuked them, and they went on to another village. On the "
                 "road he told three would-be followers what it would cost.",
         harmony="Luke opens his long journey section here. Robertson joins it to John's private trip to the "
                 "Feast of Booths (John 7:10). Matthew has two of the three sayings on following earlier, at "
                 "the lake (Matthew 8:19-22).",
         events=[E("A Samaritan village refuses him", "Encounter", luke="Luke 9:51-56"),
                 E("The cost of following", "Teaching", luke="Luke 9:57-62"),
                 E("He goes up in private", "Event", john="John 7:10")],
         leg=walk("Stand-in", "Luke says he set out for Jerusalem and sent messengers ahead to a Samaritan "
                              "village (Luke 9:51-52). He does not name it. The model uses Ginae, the first "
                              "Samaritan village on the pilgrim road.",
                  SHORE_SOUTH + [["ginae", "hill"]]),
         differences=["luke_journey"], sources=["jos_ant_20_118", "bock_luke", "robertson_harmony"]),
    stop("jerusalem", "later_judean_perean", "The Feast of Booths", 3, "Autumn",
         "The Feast of Booths, in the month of Tishri",
         why="He went up for the feast. He waited until the middle of it to teach.",
         summary="He taught in the temple while the crowd argued over who he was. On the last day he cried "
                 "out, 'If anyone is thirsty, let him come to Me and drink.' He called himself the light of "
                 "the world and said, 'Truly, truly, I tell you, before Abraham was born, I am!' He gave sight "
                 "to a man born blind and spoke of himself as the good shepherd who lays down his life for the "
                 "sheep.",
         harmony="Only John records this visit. John 7:53-8:11, the woman caught in adultery, is absent from "
                 "the earliest manuscripts. Most Bibles print it with a note.",
         events=[E("He teaches at the feast", "Teaching", john="John 7:11-52"),
                 E("The woman caught in adultery", "Encounter", john="John 7:53-8:11"),
                 E("The light of the world", "Teaching", john="John 8:12-59"),
                 E("A man born blind sees", "Miracle", john="John 9:1-41"),
                 E("The Good Shepherd", "Teaching", john="John 10:1-21")],
         leg=walk("Text", "He went up to the feast, in private (John 7:10). The model follows the ridge road "
                          "through Samaria by Sychar and Bethel, three days on foot by Josephus's count.",
                  [["sychar", "hill"], ["bethel", "hill"], ["jerusalem", "hill"]]),
         festival="tabernacles", differences=["luke_journey"],
         sources=["mishnah_sukkah", "carson_john", "jos_life_269"]),
    stop("bethany", "later_judean_perean", "The Judean months", 3, "Autumn", "Autumn into winter",
         why="He stayed in Judea between the two feasts. Bethany gave him a house close to the city.",
         summary="He sent seventy-two ahead of him in pairs, and they came back with joy. A lawyer asked who "
                 "his neighbor was and heard of a Samaritan on the Jericho road. Martha served while Mary "
                 "sat at his feet. He taught his disciples to pray, warned the Pharisees, and told of the "
                 "rich fool and the mustard seed.",
         harmony="Luke alone sets these scenes on this road, and he names few towns. Some of the teaching "
                 "stands elsewhere in Matthew, the Lord's Prayer among it (Matthew 6:9-13). Robertson sets the "
                 "section in Judea between the Feast of Booths and the Dedication.",
         events=[E("The seventy-two sent out", "Event", luke="Luke 10:1-24"),
                 E("The Good Samaritan", "Teaching", luke="Luke 10:25-37"),
                 E("Martha and Mary", "Encounter", luke="Luke 10:38-42"),
                 E("Teaching in Judea", "Teaching", luke="Luke 11:1-13:21")],
         leg=walk("Stand-in", "Luke says he entered a village where Martha welcomed him, and names no town "
                              "(Luke 10:38). John places Martha and Mary at Bethany (John 11:1). The model "
                              "pins the village there and walks him over the Mount of Olives.",
                  OVER_OLIVET_OUT),
         differences=["luke_journey"], sources=["robertson_harmony"]),
    stop("jerusalem", "later_judean_perean", "The Feast of Dedication", 3, "Winter",
         "The Dedication, in the month of Kislev",
         why="He was near the city when the feast came.",
         summary="They gathered around him and said, 'If You are the Christ, tell us plainly.' He answered "
                 "that his sheep hear his voice and no one can snatch them out of his hand, and he said, 'I "
                 "and the Father are one.' They picked up stones to stone him and charged him with blasphemy. "
                 "He pointed them to his works. They tried again to seize him, and he escaped.",
         harmony="Only John records it. It is the last time he teaches in the temple before the final week.",
         events=[E("I and the Father are one", "Teaching", john="John 10:22-39")],
         leg=walk("Inferred", "John places him in the temple at the Feast of Dedication, walking in Solomon's "
                              "colonnade in winter (John 10:22-23). John does not narrate the move. The model "
                              "assumes a short walk from the Judean stay before it.",
                  OVER_OLIVET_IN),
         festival="dedication", differences=["luke_journey"], sources=["macc_4_36"]),
    stop("bethany_jordan", "later_judean_perean", "Across the Jordan", 3, "Winter", "Winter",
         why="They had tried to stone him and then to seize him, and he escaped (John 10:31, 39). He went back "
             "across the Jordan to the place where the Baptist had first been baptizing (John 10:40). John "
             "gives no reason, and the map reads it as a move out of their reach.",
         summary="Many came to him there and said that everything John had said about this man was true, and "
                 "many believed in him. Robertson's harmony sets a long run of Luke's teaching in these "
                 "months: the narrow door, the great banquet, the lost sheep, the lost coin, the lost son, the "
                 "rich man and Lazarus.",
         harmony="John gives the place. Luke gives the teaching and says only that he was going through "
                 "towns and villages toward Jerusalem (Luke 13:22). The towns of Perea are unnamed, so this "
                 "stop stands for the whole stay.",
         events=[E("He withdraws across the Jordan", "Event", john="John 10:40-42"),
                 E("Teaching on the Perean road", "Teaching", luke="Luke 13:22-17:10")],
         leg=walk("Text", "John says he went back across the Jordan, to the place where the Baptist had first "
                          "baptized, and stayed there (John 10:40).",
                  [["jericho", "steep"], ["bethany_jordan", "valley"]]),
         differences=["luke_journey"], sources=["robertson_harmony"]),
    stop("bethany", "later_judean_perean", "Lazarus raised", 3, "Winter", "Late winter",
         why="Lazarus was sick, and the sisters sent word to him. He waited two days so that the glory of God "
             "would be seen, and then went, though the disciples feared the stoning.",
         summary="Lazarus had been in the tomb four days. Jesus told Martha, 'I am the resurrection and the "
                 "life.' He wept. Then he called out in a loud voice, 'Lazarus, come out!' The dead man came "
                 "out with the grave cloths still on him.",
         harmony="Only John records it. He shows it as the act that set the council's plan in motion "
                 "(John 11:53).",
         events=[E("Lazarus raised after four days", "Miracle", john="John 11:1-44")],
         leg=walk("Text", "He said to the disciples, 'Let us go back to Judea' (John 11:7). John has him "
                          "arrive at Bethany (John 11:17-18). The model has them cross the river and climb the "
                          "Jericho road.",
                  [["jericho", "valley"], ["bethany", "steep"]]),
         sources=["gospel_john_11_18"]),
    stop("ephraim", "later_judean_perean", "Withdrawal to Ephraim", 3, "Winter", "Late winter",
         why="From that day the council plotted to kill him (John 11:53). He withdrew to Ephraim, near the "
             "wilderness, and stayed there with the disciples (John 11:54). When the Passover was near, the "
             "chief priests and Pharisees had given orders that anyone who knew where he was must report it "
             "(John 11:55-57).",
         summary="Caiaphas had told the council that it was better for one man to die for the people. From "
                 "that day they planned his death. Jesus stayed at Ephraim with his disciples.",
         harmony="Only John records the council and the withdrawal. The Synoptics pick him up on the "
                 "road again.",
         events=[E("The council plots and he withdraws", "Event", john="John 11:45-54")],
         leg=walk("Text", "John says he no longer went about openly. He withdrew to a town called Ephraim, in "
                          "the country near the wilderness (John 11:54).",
                  [["ephraim", "hill"]])),
    stop("ginae", "later_judean_perean", "Ten lepers", 4, "Spring", "Weeks before the last Passover",
         why="He went north to the border and joined the pilgrim road for the last trip down to the feast.",
         summary="Ten lepers stood at a distance and called for mercy. He sent them to the priests, and they "
                 "were cleansed as they went. One came back to give thanks, and he was a Samaritan. Jesus "
                 "then taught about the days of the Son of Man and told of the widow and the judge, and of "
                 "the Pharisee and the tax collector.",
         harmony="Only Luke records these scenes. His third travel notice (Luke 17:11) fits the withdrawal "
                 "to Ephraim that John records.",
         events=[E("Ten lepers cleansed", "Miracle", luke="Luke 17:11-19"),
                 E("The coming of the kingdom, and two parables on prayer", "Teaching", luke="Luke 17:20-18:14")],
         leg=walk("Stand-in", "Luke says that on the way to Jerusalem he was passing between Samaria and "
                              "Galilee (Luke 17:11). As he entered a village, ten lepers met him (Luke 17:12). "
                              "Luke does not name the village. From Ephraim the border lies to the north. The "
                              "model uses Ginae again, the village on that border.",
                  [["sychar", "hill"], ["ginae", "hill"]]),
         differences=["luke_journey"], sources=["robertson_harmony"]),
    stop("perea_road", "later_judean_perean", "The road through Perea", 4, "Spring",
         "Weeks before the last Passover",
         why="Matthew says he left Galilee and went into the region of Judea beyond the Jordan (Matthew 19:1). "
             "The Synoptics next place him at Jericho (Matthew 20:29; Mark 10:46; Luke 18:35).",
         summary="Pharisees tested him on divorce, and he took them back to the beginning. He blessed the "
                 "children. A rich young ruler went away sad. He told of workers hired at the eleventh hour. "
                 "On the road he took the Twelve aside and told them a third time that he would be mocked, "
                 "flogged and crucified. James and John asked for the seats beside him.",
         harmony="Here Matthew and Mark rejoin Luke, and the three run together to Jericho. Only Matthew has "
                 "the workers in the vineyard.",
         events=[E("The question about divorce", "Teaching", matthew="Matthew 19:1-12", mark="Mark 10:1-12"),
                 E("He blesses the children", "Encounter", matthew="Matthew 19:13-15", mark="Mark 10:13-16",
                   luke="Luke 18:15-17"),
                 E("The rich young ruler", "Encounter", matthew="Matthew 19:16-30", mark="Mark 10:17-31",
                   luke="Luke 18:18-30"),
                 E("The workers in the vineyard", "Teaching", matthew="Matthew 20:1-16"),
                 E("He foretells his death a third time", "Teaching", matthew="Matthew 20:17-19",
                   mark="Mark 10:32-34", luke="Luke 18:31-34"),
                 E("James and John ask for thrones", "Teaching", matthew="Matthew 20:20-28",
                   mark="Mark 10:35-45")],
         leg=walk("Stand-in", "Mark says he went into the region of Judea, beyond the Jordan, and that the "
                              "crowds came to him again (Mark 10:1). Matthew says he left Galilee for it "
                              "(Matthew 19:1). Neither names a town. The pin marks a point on the valley road "
                              "east of the river. The model crosses at Scythopolis and goes down the east side "
                              "of the valley.",
                  [["scythopolis", "valley"], ["perea_road", "valley"]])),
    stop("jericho", "later_judean_perean", "Bartimaeus and Zacchaeus", 4, "Spring", "A week before Passover",
         why="Jericho was the last town before the climb to Jerusalem, and the pilgrim roads met there.",
         summary="A blind beggar, Bartimaeus, cried out, 'Son of David, have mercy on me!' Jesus gave him "
                 "sight, and he followed on the road. Zacchaeus, a chief tax collector, climbed a sycamore to "
                 "see him. Jesus stayed at his house and said that salvation had come to it. He told the "
                 "parable of the ten minas because he was near Jerusalem and the people thought the kingdom of "
                 "God would appear at once.",
         harmony="The three Synoptics record the healing and differ on the number of men and on which side "
                 "of the city it happened. Only Luke has Zacchaeus.",
         events=[E("Blind Bartimaeus receives his sight", "Miracle", matthew="Matthew 20:29-34",
                   mark="Mark 10:46-52", luke="Luke 18:35-43"),
                 E("Zacchaeus", "Encounter", luke="Luke 19:1-10"),
                 E("The ten minas", "Teaching", luke="Luke 19:11-27")],
         leg=walk("Text", "Mark says only that they came to Jericho (Mark 10:46). The pilgrim road crosses the "
                          "Jordan at the fords and enters the city from the east.",
                  [["jericho", "valley"]]),
         differences=["jericho_blind"]),
    stop("bethany", "later_judean_perean", "Six days before Passover", 4, "Spring",
         "Six days before Passover (John 12:1)",
         why="He came to the village of Lazarus, Martha and Mary to lodge for the feast.",
         summary="They gave a dinner for him. Mary took a pound of pure nard, anointed his feet and wiped them "
                 "with her hair. Judas objected to the cost. Jesus said she had done it for his burial. A "
                 "crowd came to see Lazarus, and the chief priests planned to kill Lazarus too.",
         harmony="John dates the dinner. Matthew and Mark tell it later, beside Judas's bargain. They name the "
                 "host, Simon the leper, and say she poured the perfume on his head (Mark 14:3). John says she "
                 "anointed his feet and wiped them with her hair (John 12:3). The map treats the two reports "
                 "as one supper.",
         events=[E("He arrives at Bethany for the feast", "Event", john="John 11:55-12:1"),
                 E("Mary anoints him at supper", "Encounter", matthew="Matthew 26:6-13", mark="Mark 14:3-9",
                   john="John 12:2-8"),
                 E("A crowd comes to see Lazarus", "Event", john="John 12:9-11")],
         leg=walk("Text", "He went on ahead toward Jerusalem (Luke 19:28) and reached Bethany six days before "
                          "the Passover (John 12:1). This is the ascent of the Jericho road, from far below "
                          "sea level to the ridge.",
                  [["bethany", "steep"]]),
         differences=["bethany_anointing"], sources=["jos_war_4_474"]),
    # ------------------------------------------------------------------ Phase 5
    stop("jerusalem", "passion", "The triumphal entry", 4, "Spring", "Sunday",
         why="He entered the city openly as its king, in the way Zechariah had written (Zechariah 9:9).",
         summary="The crowd spread cloaks and branches on the road and shouted, 'Hosanna! Blessed is He who "
                 "comes in the name of the Lord!' When he saw the city he wept over it. He went into the "
                 "temple, looked around at everything, and went out as it was late.",
         harmony="All four record the entry. Luke alone tells of his weeping (Luke 19:41-44). John explains "
                 "the size of the crowd: they had heard about Lazarus (John 12:17-18).",
         events=[E("He rides into Jerusalem on a colt", "Event", matthew="Matthew 21:1-11", mark="Mark 11:1-11",
                   luke="Luke 19:28-44", john="John 12:12-19")],
         leg=walk("Text", "He came over the Mount of Olives by Bethphage and rode a colt down into the city "
                          "(Mark 11:1-11; Luke 19:37; John 12:1, 12). The model counts the ride as land travel "
                          "at walking pace.",
                  OVER_OLIVET_IN),
         festival="passover_4", differences=["passovers_length"], sources=["kostenberger_final_days"]),
    stop("bethany", "passion", "Sunday night", 4, "Spring", "Sunday evening",
         why="It was already late (Mark 11:11). He lodged each night outside the city (Luke 21:37).",
         summary="He spent the night at Bethany with the Twelve. Mark names the next day (Mark 11:12), then an "
                 "evening and a morning (Mark 11:19-20).",
         harmony="Mark records him leaving the city twice, once when it was already late (Mark 11:11) and once "
                 "when evening came (Mark 11:19). Luke says he spent the nights on the Mount of Olives (Luke "
                 "21:37), and Bethany lies on its eastern slope.",
         events=[E("He lodges at Bethany", "Event", mark="Mark 11:11")],
         leg=walk("Text", "It was late, and he went out to Bethany with the Twelve (Mark 11:11).",
                  OVER_OLIVET_OUT)),
    stop("jerusalem", "passion", "The temple cleared", 4, "Spring", "Monday",
         why="He had looked around the temple the evening before. He came back in the morning to clear it.",
         summary="He found a fig tree with leaves and no fruit, and said no one would eat from it again. In "
                 "the temple he overturned the tables of the money-changers and the seats of those who sold "
                 "pigeons. He called it a house of prayer for all the nations that they had made a den of "
                 "robbers. The chief priests looked for a way to destroy him. They feared him, because the "
                 "whole crowd was astonished at his teaching.",
         harmony="Mark sets the cleansing on Monday, between the two fig-tree mornings. Matthew tells the "
                 "cleansing straight after the entry and the fig tree in one piece. John records a cleansing "
                 "three years earlier.",
         events=[E("The barren fig tree", "Miracle", matthew="Matthew 21:18-19", mark="Mark 11:12-14"),
                 E("He clears the temple", "Event", matthew="Matthew 21:12-16", mark="Mark 11:15-18",
                   luke="Luke 19:45-48")],
         leg=walk("Text", "The next morning, after they had left Bethany, he was hungry (Mark 11:12; Matthew "
                          "21:18). He cursed a fig tree by the road (Matthew 21:19; Mark 11:13-14). They came "
                          "to Jerusalem, and he went into the temple courts (Mark 11:15).",
                  OVER_OLIVET_IN),
         differences=["temple_cleansing", "fig_tree"]),
    stop("bethany", "passion", "Monday night", 4, "Spring", "Monday evening",
         why="He left the city at dusk, as he did each night that week.",
         summary="When evening came he left the city with the disciples and lodged at Bethany again.",
         harmony="Matthew and Mark both note the night outside the city.",
         events=[E("He leaves the city at evening", "Event", matthew="Matthew 21:17", mark="Mark 11:19")],
         leg=walk("Text", "At evening they left the city (Mark 11:19). Matthew names Bethany (Matthew 21:17).",
                  OVER_OLIVET_OUT)),
    stop("jerusalem", "passion", "A day of questions", 4, "Spring", "Tuesday",
         why="He returned for his last day of teaching in the temple.",
         summary="The chief priests asked by what authority he acted. He answered with three parables: the two "
                 "sons, the tenants and the wedding feast. Pharisees asked him about taxes to Caesar, "
                 "Sadducees about the resurrection, and a lawyer about the great commandment. After that no "
                 "one dared to ask him more. He pronounced seven woes on the scribes and Pharisees and praised "
                 "a widow's two small coins. Some Greeks asked to see him, and he said the hour had come.",
         harmony="The Synoptics give the debates in the same order. John alone records the Greeks and the "
                 "voice from heaven (John 12:20-36). He gives no day for it.",
         events=[E("The fig tree withered", "Miracle", matthew="Matthew 21:20-22", mark="Mark 11:20-25"),
                 E("Questions in the temple, and seven woes", "Teaching", matthew="Matthew 21:23-23:39",
                   mark="Mark 11:27-12:44", luke="Luke 20:1-21:4"),
                 E("Greeks ask to see Jesus", "Teaching", john="John 12:20-50")],
         leg=walk("Text", "In the morning, as they walked back, they saw the fig tree withered from its roots "
                          "(Mark 11:20). They returned to Jerusalem (Mark 11:27).",
                  OVER_OLIVET_IN),
         differences=["fig_tree"]),
    stop("mount_olives", "passion", "The Olivet Discourse", 4, "Spring", "Tuesday afternoon",
         why="He left the temple for the last time. The disciples pointed at its stones, and he sat down "
             "across the valley to answer them.",
         summary="He said the temple would be thrown down, stone from stone. Peter, James, John and Andrew "
                 "asked when. He spoke of false christs, of wars, of the fall of Jerusalem, and of the Son of "
                 "Man coming in clouds with great power. He told them to stay awake, and gave the parables "
                 "of the ten virgins, the talents, and the sheep and the goats.",
         harmony="All three Synoptics record the discourse. Matthew's is the longest and adds the parables "
                 "of chapter 25. John has no parallel.",
         events=[E("The Olivet Discourse", "Teaching", matthew="Matthew 24:1-25:46", mark="Mark 13:1-37",
                   luke="Luke 21:5-36")],
         leg=walk("Text", "He came out of the temple and sat on the Mount of Olives opposite it "
                          "(Mark 13:1-3).",
                  [["mount_olives", "steep"]])),
    stop("bethany", "passion", "The plot", 4, "Spring", "Wednesday",
         why="No Gospel dates an act of his to this day. The chief priests and scribes were looking for a "
             "covert way to arrest him, away from the feast crowd (Mark 14:1-2).",
         summary="It was two days before the Passover. The chief priests met in the palace of Caiaphas and "
                 "planned to arrest him quietly. Judas Iscariot went to them and agreed to hand him over for "
                 "thirty pieces of silver.",
         harmony="The three Synoptics record the plot and the bargain. Matthew and Mark tell of the anointing "
                 "between the two. Robertson keeps the supper where Matthew and Mark tell it and sets it on "
                 "the Tuesday evening, which he also calls the Jewish Wednesday. John 12:1-8 has Jesus come to "
                 "Bethany six days before the Passover and tells of the supper there. The map follows John's "
                 "date and sets the supper before the entry.",
         events=[E("The plot and Judas's bargain", "Event", matthew="Matthew 26:1-5, 14-16",
                   mark="Mark 14:1-2, 10-11", luke="Luke 22:1-6")],
         leg=walk("Inferred", "No Gospel dates an act of Jesus to the Wednesday. Luke says he taught at the "
                              "temple every day and spent the nights on the Mount of Olives (Luke 21:37). The "
                              "model puts him at Bethany, on the east slope of the mount, where he spent the "
                              "night after the entry (Matthew 21:17; Mark 11:11). It counts no walk into the "
                              "city that day. No verse narrates a walk to Bethany on the Wednesday.",
                  [["bethany", "steep"]]),
         differences=["bethany_anointing"], sources=["kostenberger_final_days", "robertson_harmony"]),
    stop("upper_room", "passion", "The Last Supper", 4, "Spring", "Thursday evening",
         why="He had earnestly desired to eat this Passover with them before he suffered (Luke 22:15).",
         summary="He washed the disciples' feet. He said one of them would betray him, and Judas went out "
                 "into the night. He took bread and the cup and gave them as his body and his blood of the "
                 "covenant. He foretold Peter's denial. Then he spoke long of the Father's house, the vine "
                 "and the Helper, and prayed for them and for all who would believe.",
         harmony="The Synoptics record the bread and the cup. John records the foot washing and five "
                 "chapters of teaching and prayer, and leaves the words over the bread to the others. The "
                 "four differ in how they describe the day.",
         events=[E("The Passover prepared", "Event", matthew="Matthew 26:17-19", mark="Mark 14:12-16",
                   luke="Luke 22:7-13"),
                 E("The Last Supper", "Event", matthew="Matthew 26:20-30", mark="Mark 14:17-26",
                   luke="Luke 22:14-38", john="John 13:1-38"),
                 E("The farewell discourse and prayer", "Teaching", john="John 14:1-17:26")],
         leg=walk("Text", "He sent Peter and John into the city to prepare (Luke 22:8-10). When evening came "
                          "he arrived with the Twelve (Mark 14:17). Mark does not say where he came from. The "
                          "traditional site is on the southwest hill.",
                  [["mount_olives", "steep"], ["upper_room", "steep"]]),
         differences=["last_supper_day"], sources=["kostenberger_final_days"]),
    stop("gethsemane", "passion", "Gethsemane", 4, "Spring", "Thursday night",
         why="He went to pray in a place Judas knew, for he often met there with his disciples (John 18:2).",
         summary="He prayed that the cup might pass, and gave himself to the Father's will. The disciples "
                 "slept. Judas came with soldiers and officers and kissed him. Peter cut off a servant's "
                 "ear, and Jesus healed it. Then all the disciples left him and fled.",
         harmony="All four record the arrest. The Synoptics give the prayer. John omits it and adds that the "
                 "soldiers fell back when he said, 'I am He' (John 18:6). Matthew and Mark set the warning to "
                 "Peter on the walk out. Luke and John set it at the table, and Robertson places all four "
                 "there.",
         events=[E("On the way he warns that all will fall away", "Teaching", matthew="Matthew 26:31-35",
                   mark="Mark 14:27-31"),
                 E("Prayer in the garden", "Event", matthew="Matthew 26:36-46", mark="Mark 14:32-42",
                   luke="Luke 22:39-46", john="John 18:1"),
                 E("Betrayal and arrest", "Event", matthew="Matthew 26:47-56", mark="Mark 14:43-52",
                   luke="Luke 22:47-53", john="John 18:2-12")],
         leg=walk("Text", "After they had sung a hymn they went out to the Mount of Olives (Mark 14:26). They "
                          "came to a place called Gethsemane (Mark 14:32). John says he crossed the Kidron "
                          "valley with his disciples and entered a garden (John 18:1).",
                  [["gethsemane", "steep"]]),
         sources=["robertson_harmony"]),
    stop("caiaphas", "passion", "Before the high priest", 4, "Spring", "Thursday night to Friday dawn",
         why="He was taken there under arrest.",
         summary="Annas questioned him and sent him to Caiaphas. False witnesses could not agree. The high "
                 "priest asked under oath if he was the Christ, the Son of God. He answered, 'You have said it "
                 "yourself,' and spoke of the Son of Man seated at the right hand of Power. They condemned him "
                 "for blasphemy, spat on him and struck him. In the courtyard Peter denied him three times, "
                 "and the rooster crowed.",
         harmony="John alone records the hearing before Annas. Luke places the council's formal session at "
                 "daybreak (Luke 22:66). All four record Peter's three denials.",
         events=[E("The hearing before Annas", "Event", john="John 18:13-14, 19-24"),
                 E("Before Caiaphas and the council", "Event", matthew="Matthew 26:57-68", mark="Mark 14:53-65",
                   luke="Luke 22:54, 63-71"),
                 E("Peter denies him three times", "Event", matthew="Matthew 26:69-75", mark="Mark 14:66-72",
                   luke="Luke 22:54-62", john="John 18:15-18, 25-27")],
         leg=walk("Text", "The soldiers bound him and took him first to Annas, the father-in-law of Caiaphas "
                          "(John 18:12-13). Annas sent him on to Caiaphas (John 18:24), where the scribes and "
                          "elders had gathered (Matthew 26:57).",
                  [["caiaphas", "steep"]]),
         sources=["jos_ant_18_35"]),
    stop("praetorium", "passion", "Before Pilate", 4, "Spring", "Friday morning",
         why="The council could condemn him, and only the governor could execute (John 18:31).",
         summary="Pilate questioned him and found no guilt. He sent him to Herod Antipas, who mocked him and "
                 "sent him back. The crowd chose Barabbas. Pilate had Jesus flogged, and the soldiers "
                 "dressed him in purple with a crown of thorns. Pilate washed his hands and delivered him to "
                 "be crucified.",
         harmony="Only Luke records the hearing before Herod. Only Matthew records the hand washing and the "
                 "dream of Pilate's wife. John gives the longest account of the talk between Pilate and Jesus. "
                 "Among the Gospels, only Matthew tells of the remorse and death of Judas (Matthew 27:3-10). "
                 "Acts 1:18-19 also tells of his death and the Field of Blood, in different terms.",
         events=[E("Before Pilate", "Event", matthew="Matthew 27:1-2, 11-14", mark="Mark 15:1-5",
                   luke="Luke 23:1-5", john="John 18:28-38"),
                 E("Sent to Herod Antipas", "Event", luke="Luke 23:6-12"),
                 E("Barabbas chosen, Jesus condemned", "Event", matthew="Matthew 27:15-26", mark="Mark 15:6-15",
                   luke="Luke 23:13-25", john="John 18:39-19:16"),
                 E("The soldiers mock him", "Event", matthew="Matthew 27:27-31", mark="Mark 15:16-20")],
         leg=walk("Text", "Early in the morning they took him from the house of Caiaphas to the governor's "
                          "headquarters (John 18:28).",
                  [["praetorium", "steep"]]),
         differences=["last_supper_day", "crucifixion_hour"], sources=["gibson_final_days"]),
    stop("golgotha", "passion", "The crucifixion", 4, "Spring", "Friday",
         why="He went to lay down his life. He had said that no one takes it from him (John 10:18).",
         summary="They crucified him between two robbers. He prayed for those who did it, promised paradise "
                 "to one robber, and gave his mother to John's care. From the sixth hour darkness covered "
                 "the land. At the ninth hour he cried out, said, 'It is finished,' and gave up his spirit. "
                 "The temple curtain tore from top to bottom. Joseph of Arimathea and Nicodemus laid him in "
                 "a new tomb in a garden close by.",
         harmony="The four together record seven sayings from the cross: three in Luke, three in John, and "
                 "one in Matthew and Mark. John, who stood there, adds the spear and the unbroken bones.",
         events=[E("The road to the cross", "Event", matthew="Matthew 27:32", mark="Mark 15:21",
                   luke="Luke 23:26-32", john="John 19:17"),
                 E("The crucifixion", "Event", matthew="Matthew 27:33-56", mark="Mark 15:22-41",
                   luke="Luke 23:33-49", john="John 19:18-37"),
                 E("Burial in Joseph's tomb", "Event", matthew="Matthew 27:57-61", mark="Mark 15:42-47",
                   luke="Luke 23:50-56", john="John 19:38-42")],
         leg=walk("Text", "John says he went out carrying his own cross to the Place of the Skull (John "
                          "19:17). Mark says the soldiers forced Simon of Cyrene to carry it (Mark 15:21).",
                  [["golgotha", "steep"]]),
         differences=["crucifixion_hour"], sources=["gibson_final_days", "washer_gospel"]),
    # ------------------------------------------------------------------ Phase 6
    stop("golgotha", "resurrection", "The empty tomb", 4, "Spring", "Sunday at dawn",
         why="The tomb was in the garden beside the place where he died (John 19:41). He rose there on the "
             "third day, as he had said.",
         summary="The women came at dawn with spices and found the stone rolled away. Angels told them he "
                 "had risen. Peter and John ran to the tomb and saw the linen cloths lying there. Mary "
                 "Magdalene stood weeping outside, and Jesus spoke her name.",
         harmony="All four record the empty tomb and the women as its first witnesses. They differ in which "
                 "women they name and in how many angels they mention. Matthew alone tells of the guard at the "
                 "tomb (Matthew 27:62-66; 28:11-15). Mark 16:9-20 is absent from the earliest manuscripts and "
                 "is not cited here.",
         events=[E("The empty tomb", "Event", matthew="Matthew 28:1-8", mark="Mark 16:1-8", luke="Luke 24:1-12",
                   john="John 20:1-10"),
                 E("He appears to Mary Magdalene and the women", "Encounter", matthew="Matthew 28:9-10",
                   john="John 20:11-18")],
         differences=["resurrection_morning"], sources=["wenham_easter", "lennox_gunning"]),
    stop("emmaus", "resurrection", "The road to Emmaus", 4, "Spring", "Sunday afternoon",
         why="Two disciples were walking to Emmaus, talking of all that had happened. He joined them on the "
             "road.",
         summary="They did not know him. Beginning with Moses and all the Prophets, he explained what the "
                 "Scriptures said about himself. At the table he took bread, blessed and broke it, and their "
                 "eyes were opened. He vanished, and they went back to Jerusalem that same hour.",
         harmony="Only Luke tells it in full. Of the two walks the Gospels narrate after he rose, it is the "
                 "longer.",
         events=[E("He walks with two disciples and breaks bread", "Encounter", luke="Luke 24:13-35")],
         leg=walk("Text", "That same day two disciples were going to a village called Emmaus, and Jesus came "
                          "up and walked with them (Luke 24:13-15). Luke does not say where Jesus had been. "
                          "Luke puts the village about sixty stadia out, close to seven miles. The site is "
                          "disputed. The model walks to Motza, the Emmaus that Josephus puts thirty stadia "
                          "from the city, so its figure falls short of Luke's.",
                  [["emmaus", "hill"]]),
         sources=["jos_war_7_217", "gospel_luke_24_13"]),
    stop("upper_room", "resurrection", "He stands among them", 4, "Spring",
         "Sunday evening, and eight days later",
         why="The disciples had locked themselves in for fear (John 20:19). He came and stood among them.",
         summary="He said, 'Peace be with you!' and showed them his hands and his side. He ate a piece of "
                 "broiled fish in front of them. Thomas was absent and would not believe. Eight days later "
                 "Jesus came again, and Thomas said, 'My Lord and my God!'",
         harmony="Luke and John record the first evening, and John alone records Thomas. No Gospel names the "
                 "house. Tradition places it at the upper room.",
         events=[E("He appears to the disciples behind locked doors", "Encounter", luke="Luke 24:36-43",
                   john="John 20:19-23"),
                 E("Thomas believes", "Encounter", john="John 20:24-29")]),
    stop("tabgha", "resurrection", "Breakfast by the lake", 4, "Spring", "Some days later",
         why="He had told them he would go before them to Galilee (Mark 14:28). Seven of them went out fishing "
             "in a boat (John 21:2-3).",
         summary="They fished all night and caught nothing. At dawn a man on the shore told them to cast on "
                 "the right side, and the net filled with 153 large fish. He had bread and fish ready on a "
                 "charcoal fire. Three times he asked Peter, 'Do you love Me?' He told him to feed his lambs, "
                 "to shepherd his sheep and to feed his sheep.",
         harmony="Only John records it, and he names no place on the shore. Tradition places it at Tabgha, at "
                 "the rock called the Table of Christ by the shore.",
         events=[E("A great catch, and breakfast on the shore", "Miracle", john="John 21:1-14"),
                 E("Peter restored", "Encounter", john="John 21:15-23")],
         sources=["luca_tabgha", "wilkinson_egeria"]),
    stop("mount_beatitudes", "resurrection", "The Great Commission", 4, "Spring", "Within the forty days",
         why="He had appointed a mountain in Galilee to meet them (Matthew 28:16).",
         summary="The eleven went to the mountain. They worshiped him, though some doubted. He said that all "
                 "authority in heaven and on earth had been given to him, and sent them to make disciples of "
                 "all nations.",
         harmony="Only Matthew records it, and he does not name the mountain. The pin borrows the hill above "
                 "the Seven Springs, and the true site is unknown.",
         events=[E("The Great Commission", "Teaching", matthew="Matthew 28:16-20")]),
    stop("upper_room", "resurrection", "Wait in the city", 4, "Spring", "Near the fortieth day",
         why="He told them to stay in Jerusalem and wait for the promise of the Father (Luke 24:49; Acts 1:4).",
         summary="He opened their minds to understand the Scriptures. The Christ had to suffer and rise, and "
                 "repentance and forgiveness were to be preached in his name to all nations, beginning from "
                 "Jerusalem. He told them to stay in the city until they were clothed with power.",
         harmony="Luke records it at the close of his Gospel and again at the opening of Acts, which adds that "
                 "he appeared to them over forty days (Acts 1:3). In Luke 24 this teaching (Luke 24:44-49) "
                 "follows the Sunday evening scene with no break (Luke 24:36-43), and read by itself it "
                 "belongs to that evening. The map follows Acts 1:3-8 and sets it near the end of the forty "
                 "days. No passage names the place, and the pin borrows the upper room of Acts 1:13.",
         events=[E("He opens the Scriptures and tells them to wait", "Teaching", luke="Luke 24:44-49")],
         also=["Acts 1:3-8"]),
    stop("mount_olives", "resurrection", "The ascension", 4, "Spring", "The fortieth day",
         why="He led them out to the ridge east of the city, where he had so often lodged.",
         summary="He lifted his hands and blessed them. While he blessed them he was carried up, and a cloud "
                 "took him out of their sight. Two men in white said he would come again in the same way. "
                 "They went back to Jerusalem with great joy.",
         harmony="Luke alone narrates the ascension, in his Gospel and in Acts 1:9-12.",
         events=[E("He blesses them and is taken up", "Event", luke="Luke 24:50-53")],
         leg=walk("Text", "Luke says he led them out as far as Bethany (Luke 24:50). Acts says they came back "
                          "to Jerusalem from the Mount of Olives, a Sabbath day's journey from the city (Acts "
                          "1:12). The pin stands on the mount, and Bethany lies on its east slope.",
                  [["mount_olives", "steep"]]),
         also=["Acts 1:9-12"]),
]
