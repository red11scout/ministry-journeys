"""Festivals, Gospel differences, assumptions, calibration, method notes and citations.

Festival stops and the stops tied to each difference are filled in by the build
from the tags on the stops themselves, so each link is written once.
"""

FESTIVALS = [
    dict(id="passover_1", name="Passover", also_called="Pesach", year=1, season="Spring",
         month="Nisan (March or April)", went_to_jerusalem=True, refs=["John 2:13", "John 2:12-25", "John 3:1-2"],
         summary="He went up from Capernaum, drove the traders from the temple courts and did signs that "
                 "many saw. Nicodemus came to him at night.",
         significance="Passover kept the night Israel left Egypt, with a lamb slain for each household (Exodus "
                      "12:1-14). John the Baptist had just called Jesus the Lamb of God (John 1:29). His first "
                      "public act in Jerusalem came at this feast.",
         sources=["carson_john", "edersheim"]),
    dict(id="unnamed_feast", name="Unnamed feast", also_called="A feast of the Jews", year=2, season="Spring",
         month="Unnamed", went_to_jerusalem=True, refs=["John 5:1", "John 5:2-18"],
         summary="He healed a man at the pool of Bethesda who had been an invalid for thirty-eight years. It "
                 "was the Sabbath, and the dispute that followed turned on his claim to work as his Father "
                 "works.",
         significance="John leaves the feast unnamed. Robertson marks it as possibly the second Passover, and "
                      "many harmonies count it so. Hoehner prefers the Feast of Booths and grants that "
                      "certainty is probably out of reach. Others propose Pentecost or Purim. If it was a "
                      "Passover, the ministry ran about three and a half years. Hoehner keeps about three and "
                      "a half years with Booths by setting a Passover that John does not mention between John "
                      "2:13 and John 6:4. The map sets the feast in spring, as the Passover reading does. A "
                      "Booths reading would put it in autumn.",
         sources=["robertson_harmony", "hoehner_chronology"]),
    dict(id="passover_3", name="Passover", also_called="Pesach", year=3, season="Spring",
         month="Nisan (March or April)", went_to_jerusalem=False, refs=["John 6:4", "John 6:1-15", "John 6:35", "John 7:1"],
         summary="The Passover was near when he fed five thousand on the east shore. After that he stayed out "
                 "of Judea until the Feast of Booths was near, because the leaders there were seeking to kill "
                 "him.",
         significance="He gave bread in the wilderness at Passover time and then taught in Capernaum that he "
                      "is the bread of life (John 6:35). The crowd wanted to make him king by force "
                      "(John 6:15).",
         sources=["carson_john"]),
    dict(id="tabernacles", name="Tabernacles", also_called="Sukkot, the Feast of Booths", year=3,
         season="Autumn", month="Tishri (September or October)", went_to_jerusalem=True,
         refs=["John 7:2", "John 7:10", "John 7:14", "John 7:37-38", "John 8:12"],
         summary="He went up in private after his brothers and began to teach in the temple at the middle of "
                 "the feast. On the last day he cried out that the thirsty should come to him.",
         significance="The Mishnah says a priest poured water from Siloam at the altar on each of the seven "
                      "days, and that golden lampstands stood in the Court of the Women and lit every "
                      "courtyard in Jerusalem. Against that setting he offered living water on the last day of "
                      "the feast (John 7:37-38). At the same visit he called himself the light of the world "
                      "(John 8:12).",
         sources=["mishnah_sukkah", "edersheim"]),
    dict(id="dedication", name="Dedication", also_called="Hanukkah, the Feast of Lights", year=3,
         season="Winter", month="Kislev (November or December)", went_to_jerusalem=True, refs=["John 10:22-23", "John 10:24-39"],
         summary="It was winter, and he walked in Solomon's colonnade. Asked plainly if he was the Christ, he "
                 "answered that he and the Father are one, and they took up stones to stone him.",
         significance="The feast remembered the cleansing of the temple in 164 BC, after Antiochus defiled "
                      "it. At the feast of the temple's rededication he spoke of himself as the one the "
                      "Father consecrated and sent into the world (John 10:36).",
         sources=["macc_4_36", "edersheim"]),
    dict(id="passover_4", name="Passover", also_called="Pesach", year=4, season="Spring",
         month="Nisan (March or April)", went_to_jerusalem=True,
         refs=["John 11:55", "John 12:1", "John 12:12", "Matthew 26:2", "Mark 14:1", "Luke 22:1"],
         summary="He reached Bethany six days before the feast. He rode into the city the day after the supper "
                 "there (John 12:12). He taught in the temple, ate the Passover with the Twelve and was "
                 "crucified.",
         significance="Paul later wrote that Christ, our Passover lamb, has been sacrificed "
                      "(1 Corinthians 5:7). John notes that none of his bones was broken, as the law "
                      "required of the lamb (John 19:36).",
         sources=["kostenberger_final_days", "hoehner_chronology"]),
]

DIFFERENCES = [
    dict(id="temple_cleansing", title="One temple cleansing or two", kind="Chronology",
         passages=dict(john="John 2:13-22", matthew="Matthew 21:12-17", mark="Mark 11:15-18",
                       luke="Luke 19:45-48"),
         observation="John places a cleansing of the temple at the first Passover. Matthew, Mark and Luke "
                     "place one in the last week.",
         resolution="Morris, Köstenberger and MacArthur hold that he cleared the courts twice. Carson calls "
                    "the arguments for one cleansing weak and subjective. He says the most natural reading "
                    "favors two and grants that the question cannot be settled with certainty. The details "
                    "differ. In John he makes a whip of cords and speaks of his Father's house as a house of "
                    "trade. In the Synoptics he quotes Isaiah and Jeremiah and calls it a den of robbers. "
                    "Traders driven out once could have been back within three years.",
         other_views="Many scholars hold that there was one cleansing and that John moved it forward to open "
                     "his Gospel with its theme. They note that the Synoptics record only one visit to "
                     "Jerusalem, so they had one place to tell it.",
         sources=["carson_john", "morris_john", "kostenberger_john", "macarthur_study"]),
    dict(id="sermon_mount_plain", title="The Sermon on the Mount and the Sermon on the Plain",
         kind="Arrangement",
         passages=dict(matthew="Matthew 5:1-7:29", luke="Luke 6:17-49"),
         observation="Matthew says he went up on the mountain and sat down, and gives 107 verses. Luke says "
                     "he came down and stood on a level place, and gives 30.",
         resolution="Calvin reads them as one discourse and takes each report as a brief summary of Christ's "
                    "teaching. He does not tie Luke's level place to the sermon, because Luke passes from "
                    "miracles to teaching without marking time or place. MacArthur's study notes take the two "
                    "as more likely one event and say the settings agree if Luke means a plateau or a level "
                    "place on the mountainside. Both reports begin with beatitudes and end with the two "
                    "builders. In Luke the centurion at Capernaum follows at once (Luke 7:1-10). In Matthew "
                    "the leper comes first (Matthew 8:1-4), then the centurion (Matthew 8:5-13).",
         other_views="Augustine allows two similar sermons close together in time: the first on the mountain "
                     "to the disciples, the second on a level place below, with the disciples and a great "
                     "crowd. He also offers a reading with one sermon, given on a level place on the slope of "
                     "the mountain. Others note that a traveling teacher repeats his best material in many "
                     "towns.",
         sources=["calvin_harmony", "augustine_harmony", "macarthur_study"]),
    dict(id="matthew_arrangement", title="Matthew's order by theme", kind="Arrangement",
         passages=dict(matthew="Matthew 8:1-9:34; 10:1-42; 12:1-14", mark="Mark 1:29-3:6; 4:35-5:43; 6:7-13",
                       luke="Luke 4:38-6:11; 8:22-56; 9:1-6"),
         observation="Matthew sets ten miracles together in chapters 8 and 9, after the Sermon. Mark and Luke "
                     "place several of them earlier or later. Matthew also tells of the Sabbath disputes and "
                     "the mission of the Twelve at other points than Mark and Luke do.",
         resolution="Matthew arranges by subject. Chapters 5 to 7 give the King's words, and chapters 8 and 9 "
                    "the King's works. Calvin observed that the Evangelists did not always keep the order of "
                    "time. Carson says Matthew arranged chapter 8 by topic, and Blomberg says the Evangelists "
                    "often arranged passages by topic. Matthew seldom claims strict sequence in these "
                    "chapters. This map follows Mark and Luke where they agree on order.",
         sources=["calvin_harmony", "carson_matthew", "blomberg_reliability"]),
    dict(id="nazareth_rejection", title="One rejection at Nazareth or two", kind="Chronology",
         passages=dict(luke="Luke 4:16-30", matthew="Matthew 13:54-58", mark="Mark 6:1-6"),
         observation="Luke sets a rejection at Nazareth at the opening of the Galilean ministry. Matthew and "
                     "Mark set one much later, after the parables and the raising of Jairus's daughter.",
         resolution="Robertson holds that he went twice. Luke's visit ends with an attempt on his life. Mark's "
                    "ends with unbelief and a few healings (Mark 6:5-6), and his disciples are with him. This "
                    "map shows both visits.",
         other_views="Bock and others think Luke moved a single visit forward to open the ministry with its "
                     "program. They note that Luke 4:23 already assumes work done in Capernaum.",
         sources=["robertson_harmony", "bock_luke"]),
    dict(id="centurion", title="Who spoke for the centurion", kind="Detail",
         passages=dict(matthew="Matthew 8:5-13", luke="Luke 7:1-10"),
         observation="In Matthew the centurion comes and speaks to Jesus. In Luke he sends Jewish elders and "
                     "then friends, and the two never meet.",
         resolution="Augustine and Calvin answer from ordinary speech: a man is said to do what he does "
                    "through others. Matthew puts the request briefly, and Luke names the messengers. "
                    "Poythress takes this case as the first worked example in his book on harmonization.",
         other_views="Some suggest the centurion sent messengers first and came out himself at the end.",
         sources=["augustine_harmony", "calvin_harmony", "poythress"]),
    dict(id="gadarene_demoniac", title="Gadarenes or Gerasenes, one man or two", kind="Detail",
         passages=dict(matthew="Matthew 8:28-34", mark="Mark 5:1-20", luke="Luke 8:26-39"),
         observation="Matthew names the country of the Gadarenes and tells of two men. Mark and Luke name "
                     "the Gerasenes and tell of one.",
         resolution="Gadara lay about six miles from the lake, and Gerasa more than thirty. Either name could "
                    "label the region for readers far away. Origen rejected both names and knew an old town "
                    "called Gergesa near the lake, with a steep bank at the water's edge. Kursi fits his "
                    "description. On the number, Calvin follows Augustine: there were two men, and Mark and "
                    "Luke tell of the better known one, whose suffering was worse.",
         sources=["origen_john", "calvin_harmony", "augustine_harmony", "tzaferis_kursi"]),
    dict(id="jericho_blind", title="The blind men at Jericho", kind="Detail",
         passages=dict(matthew="Matthew 20:29-34", mark="Mark 10:46-52", luke="Luke 18:35-43"),
         observation="Matthew tells of two blind men healed as he left Jericho. Mark tells of one, "
                     "Bartimaeus, as he left. Luke tells of one as he drew near.",
         resolution="Two answers have been given. One says there were two Jerichos in that day, the old mound "
                    "and Herod's new city about a mile and a third to the south-southwest, so a healing "
                    "between them was leaving one and nearing the other. The other says the man called out as "
                    "Jesus came in and was healed as he went out, and Luke tells it in one piece before "
                    "Zacchaeus. Calvin and Archer take the second. On the number, Mark and Luke may mention "
                    "only the better-known man, and Mark gives his name.",
         sources=["archer", "calvin_harmony"]),
    dict(id="bethany_anointing", title="When Mary anointed him", kind="Chronology",
         passages=dict(john="John 12:1-8", matthew="Matthew 26:6-13", mark="Mark 14:3-9", luke="Luke 7:36-50"),
         observation="John dates Jesus' arrival at Bethany six days before the Passover, and the supper there "
                     "comes before the entry. Matthew and Mark tell it after noting that the Passover was two "
                     "days off. Luke has an anointing in Galilee much earlier.",
         resolution="John gives the date: he came to Bethany six days before the Passover, and they gave him a "
                    "supper there (John 12:1-2). The entry into Jerusalem came the next day (John 12:12). The "
                    "map sets the supper at Bethany before the entry. On this reading Matthew and Mark tell "
                    "the story by topic and set Mary's gift beside Judas's bargain. Neither says the supper "
                    "fell two days before the feast. Luke's scene is another woman at another table: a sinner "
                    "in a Pharisee's house in Galilee.",
         other_views="Robertson keeps the place Matthew and Mark give it. He sets the supper on the Tuesday "
                     "evening and has Judas go to the priests that night, stung by the rebuke.",
         sources=["robertson_harmony"]),
    dict(id="passovers_length", title="How long the ministry lasted", kind="Chronology",
         passages=dict(john="John 2:13; 5:1; 6:4; 11:55", matthew="Matthew 26:2", mark="Mark 2:23; 6:39; 14:1",
                       luke="Luke 22:1"),
         observation="Matthew, Mark and Luke name one Passover, the last. John names three and an "
                     "unnamed feast.",
         resolution="John supplies the calendar. Three Passovers require a ministry of more than two years. "
                    "Hoehner argues for about three and a half, with a fourth Passover between John 2:13 and "
                    "John 6:4 that John does not mention. Hoehner takes the feast of John 5:1 as a separate "
                    "feast. He prefers Booths and grants that certainty is probably out of reach. Robertson "
                    "marks that feast as possibly a Passover. The Synoptics hint at the same span: heads of "
                    "grain in Mark 2:23 and green grass at the feeding in Mark 6:39 suggest two springs before "
                    "the last.",
         other_views="Those who date the crucifixion to AD 30 often hold a ministry of two to three years, "
                     "with three Passovers only.",
         sources=["hoehner_chronology", "robertson_harmony", "kostenberger_john"]),
    dict(id="last_supper_day", title="The day of the Last Supper", kind="Chronology",
         passages=dict(matthew="Matthew 26:17-19", mark="Mark 14:12-16", luke="Luke 22:7-15",
                       john="John 13:1; 18:28; 19:14"),
         observation="In the Synoptics the Last Supper is a Passover meal. In John the priests have yet to "
                     "eat the Passover on Friday morning, and the day is called the Preparation of the "
                     "Passover.",
         resolution="Carson and Köstenberger read John in line with the Synoptics. To eat the Passover can "
                    "mean the feast-week sacrifices that followed the lamb. The Preparation of the Passover "
                    "means Friday of Passover week, since Preparation was the common name for the day before "
                    "the Sabbath (Mark 15:42). On this reading he ate the Passover on Thursday night and "
                    "died on Friday.",
         other_views="Hoehner proposes two reckonings of the day. Galileans and Pharisees counted from "
                     "sunrise, Judeans and Sadducees from sunset, so lambs were slain on two afternoons. "
                     "Others hold that Jesus kept the meal a day early.",
         sources=["carson_john", "kostenberger_john", "hoehner_chronology", "kostenberger_final_days"]),
    dict(id="fig_tree", title="The fig tree: one morning or two", kind="Arrangement",
         passages=dict(matthew="Matthew 21:18-22", mark="Mark 11:12-14, 20-25"),
         observation="In Mark he curses the tree on Monday, and the disciples see it withered on Tuesday, with "
                     "the temple cleansing between. Matthew tells the curse and the withering together and "
                     "says the tree withered immediately.",
         resolution="Matthew tells the fig tree as one story. He joins the cursing and the withering in one "
                    "paragraph. Mark keeps the two mornings and sets the temple between them, so that the "
                    "barren tree comments on the barren temple. Carson calls Matthew's arrangement topical. "
                    "Blomberg says Matthew telescoped two days into one paragraph. He adds that the tree may "
                    "have begun to die at once, since Mark says only that the disciples saw it withered the "
                    "next morning (Mark 11:20).",
         sources=["carson_matthew", "blomberg_reliability"]),
    dict(id="first_disciples", title="When the first disciples were called", kind="Chronology",
         passages=dict(john="John 1:35-51", matthew="Matthew 4:18-22", mark="Mark 1:16-20", luke="Luke 5:1-11"),
         observation="In John, Andrew, an unnamed disciple and Peter meet him at Bethany beyond the Jordan, "
                     "and Philip and Nathanael are found as he sets out for Galilee. In the Synoptics he calls "
                     "Peter, Andrew, James and John from their boats in Galilee.",
         resolution="These are two stages. Andrew, an unnamed disciple and Peter first met him at Bethany "
                    "beyond the Jordan, where the Baptist was baptizing (John 1:28, 35-42). Philip and "
                    "Nathanael joined as he set out for Galilee (John 1:43-51), and his disciples were with "
                    "him at Cana (John 2:2). Later he called Peter, Andrew, James and John from their nets to "
                    "leave the trade for good. The map reads the earlier meeting as the reason Peter and "
                    "Andrew went at a word (Mark 1:18). Robertson reads John 1:35-51 as an earlier meeting and "
                    "the call by the lake as a later one.",
         other_views="Luke tells the call with a great catch of fish and sets it after the first Sabbath at "
                     "Capernaum (Luke 5:1-11). Robertson prints it beside Mark's account. Others read it as "
                     "a later, third call.",
         sources=["robertson_harmony"]),
    dict(id="luke_journey", title="Luke's one journey and John's several visits", kind="Arrangement",
         passages=dict(luke="Luke 9:51-19:27", john="John 7:10; 10:22; 10:40; 11:7; 11:54; 12:1"),
         observation="Luke 9:51 to 19:27 reads as one long journey to Jerusalem. John records several trips "
                     "in the same months: the Feast of Booths, the Dedication, Bethany and Ephraim.",
         resolution="Luke marks the journey three times, at Luke 9:51, Luke 13:22 and Luke 17:11. Robertson, "
                    "following Wieseler, fits John's three approaches to Jerusalem to those three marks: the "
                    "Feast of Booths (John 7:2), the trip to Bethany (John 11:17) and the last Passover (John "
                    "12:1). He rates the match as possible, even probable. The Dedication visit (John 10:22) "
                    "falls between the first two. Luke orders the section by purpose. From Luke 9:51 on, Jesus "
                    "is on his way to the cross. BibleProject presents these chapters as Jesus' journey to "
                    "Jerusalem, on which he teaches his followers what it means to follow him. This map "
                    "follows John for the places and Luke for the teaching.",
         sources=["robertson_harmony", "bock_luke", "mackie_bibleproject"]),
    dict(id="transfiguration_days", title="Six days or about eight", kind="Detail",
         passages=dict(matthew="Matthew 17:1", mark="Mark 9:2", luke="Luke 9:28"),
         observation="Matthew and Mark say he went up the mountain after six days. Luke says about eight "
                     "days after.",
         resolution="Luke says 'about' and counts both ends: the day of the confession, six days between, "
                    "and the day of the climb. Matthew and Mark count the days between. Calvin gives "
                    "this answer.",
         sources=["calvin_harmony"]),
    dict(id="resurrection_morning", title="The women and the angels at the tomb", kind="Detail",
         passages=dict(matthew="Matthew 28:1-10", mark="Mark 16:1-8", luke="Luke 24:1-12", john="John 20:1-18"),
         observation="Matthew names two women and one angel. Mark names three women and a young man in white. "
                     "Luke names several women and two men. John follows Mary Magdalene to the tomb. She tells "
                     "Peter and the other disciple, 'we do not know where they have put Him' (John 20:2), "
                     "which hints that she had not gone alone. Then Peter and the other disciple go to the "
                     "tomb, then Mary again, who sees two angels in white.",
         resolution="The accounts are selective. A group of women went at dawn. Mary Magdalene saw the stone "
                    "moved and ran to tell Peter and John before the rest went in (John 20:1-2). Where two "
                    "angels stood, a writer may mention only one. No Gospel claims to give the whole list of "
                    "women or of angels. Wenham works the four accounts into one sequence.",
         sources=["wenham_easter"]),
    dict(id="temptation_order", title="The order of the temptations", kind="Arrangement",
         passages=dict(matthew="Matthew 4:3-10", luke="Luke 4:3-12"),
         observation="Matthew's order is the stones, the temple and the mountain. Luke's order is the "
                     "stones, the mountain and the temple.",
         resolution="Matthew gives the sequence. He links the scenes with 'then' and 'again' (Matthew 4:5, 8), "
                    "and ends with the command, 'Away from Me, Satan!' (Matthew 4:10), which closes the "
                    "encounter. Luke's Greek joins the scenes with 'and' and with a light connective, and "
                    "neither claims an order (Luke 4:5, 9). The Berean Standard Bible prints 'Then' at both "
                    "verses, though neither Greek word marks time. Luke ends the temptations at the temple in "
                    "Jerusalem. His Gospel also opens and closes at the temple (Luke 1:8-23; 24:53). Bock "
                    "judges it more likely that Luke rearranged the scenes. He follows Schulz in seeing "
                    "Jerusalem as the place where Luke's story reaches its conflict.",
         sources=["bock_luke"]),
    dict(id="crucifixion_hour", title="The third hour and the sixth", kind="Detail",
         passages=dict(mark="Mark 15:25", john="John 19:13-14"),
         observation="Mark says they crucified him at the third hour. John says it was about the sixth hour "
                     "when Pilate brought him out.",
         resolution="Calvin takes up John's hour in his comment on Mark 15:25. He answers that the day was "
                    "divided into four parts, and each part took its name from the hour that began it. The "
                    "third hour ran until noon. Mark means the close of the third hour (Mark 15:25), and John "
                    "says 'about the sixth hour' as noon came near (John 19:14). Calvin thinks it highly "
                    "probable that Jesus hung on the cross no more than three hours. The map notes that three "
                    "hours from about noon match the darkness Mark reports from the sixth hour until the "
                    "ninth, when Jesus cried out (Mark 15:33-34).",
         other_views="Others hold that John counts the hours from midnight, as Roman law did for the civil "
                     "day. That puts Pilate's verdict near six in the morning and agrees with Mark's "
                     "nine o'clock.",
         sources=["calvin_harmony"]),
]

# The order here is the row order of the Assumptions sheet: row 2 first.
ASSUMPTIONS = [
    dict(id="walk_mph", label="Walking pace on level ground", value=2.75, unit="mph", minimum=2.0, maximum=3.5,
         step=0.05,
         basis="A fit adult walks about 3 mph on a level road. A mixed company on foot for days, with loads, "
               "averages less. The model uses 2.75 mph. Vegetius sets a faster pace for trained soldiers. "
               "Josephus says those in a hurry go from Galilee to Jerusalem through Samaria in three days. He "
               "gives no distance.",
         sources=["naismith", "vegetius_1_9", "jos_life_269"]),
    dict(id="climb_ft_per_hour", label="Feet of climb that add one hour", value=2000, unit="ft per hour",
         basis="Naismith's rule of 1892 adds one hour for every 2,000 feet of ascent. The model applies it "
               "to the net climb between waypoints and adds nothing for descent.",
         sources=["naismith"]),
    dict(id="boat_mph", label="Boat speed on the lake", value=3.75, unit="mph", minimum=3.0, maximum=4.5,
         step=0.05,
         basis="The first-century boat found near Ginosar in 1986 was about 27 feet long, with a mast and "
               "oars. Casson's figures for ancient ships give 4 to 6 knots with a fair wind and about 2 "
               "against it. A loaded fishing boat that rows part of the way does less. The model uses "
               "3.75 mph, inside a band of 3.0 to 4.5.",
         sources=["wachsmann_boat", "casson_speed"]),
    dict(id="earth_radius_mi", label="Mean radius of the Earth", value=3958.7613, unit="mi",
         basis="The mean radius of the Earth is 6,371.0088 km. At 1.609344 km to the mile that is "
               "3,958.7613 miles. The Haversine formula uses it.",
         sources=["moritz_grs80", "sinnott_haversine"]),
    dict(id="wind_lake", label="Winding factor, open water", value=1.10, unit="× straight line",
         basis="A boat under sail or oars seldom holds a straight line. Ten percent covers leeway and "
               "steering for a landing. It is an allowance set by judgment.",
         sources=["wachsmann_boat", "nun_harbors"]),
    dict(id="wind_valley", label="Winding factor, valley and shore roads", value=1.15, unit="× straight line",
         basis="Valley and shore roads run close to the line. Fifteen percent agrees with the sixty stadia "
               "Josephus gives from Jericho to the Jordan.",
         sources=["jos_war_4_474", "dorsey_roads"]),
    dict(id="wind_hill", label="Winding factor, hill roads", value=1.25, unit="× straight line",
         basis="Hill roads follow ridges and wadis. Twenty-five percent sits between the valley figure and "
               "the mountain figure. It is an allowance set by judgment.",
         sources=["dorsey_roads", "roll_roads"]),
    dict(id="wind_steep", label="Winding factor, mountain roads and city lanes", value=1.30,
         unit="× straight line",
         basis="Mountain roads and city lanes wind the most. Thirty percent reproduces the 150 stadia "
               "Josephus gives from Jerusalem to Jericho.",
         sources=["jos_war_4_474", "roll_roads"]),
    dict(id="stadion_mi", label="Length of the stadion", value=0.115, unit="mi",
         basis="The Roman stadium was 625 Roman feet, about 185 meters or 0.115 miles. It converts the "
               "distances that Josephus and the Gospels give.",
         sources=["pliny_nh_2_85"]),
    dict(id="day_hours", label="Hours on the road in a full day", value=8, unit="hours",
         basis="A full day on foot is counted as eight hours in motion. The figure turns total hours into "
               "days of travel and changes nothing else.",
         sources=["jos_life_269", "vegetius_1_9"]),
]

# Ancient distances that test the winding factors. `enforced` rows must agree within the tolerance.
CALIBRATION = [
    dict(id="cal_jericho", label="Jerusalem to Jericho", from_place_id="jerusalem", to_place_id="jericho",
         road="steep", stadia=150, source="jos_war_4_474", enforced=True, tolerance_pct=10,
         quote="Josephus puts Jericho 150 stadia from Jerusalem."),
    dict(id="cal_jordan", label="Jericho to the Jordan", from_place_id="jericho", to_place_id="bethany_jordan",
         road="valley", stadia=60, source="jos_war_4_474", enforced=True, tolerance_pct=10,
         quote="Josephus puts the Jordan 60 stadia from Jericho."),
    dict(id="cal_bethany", label="Jerusalem to Bethany", from_place_id="jerusalem", to_place_id="bethany",
         road="steep", stadia=15, source="gospel_john_11_18", enforced=True, tolerance_pct=10,
         quote="John puts Bethany about fifteen stadia from Jerusalem."),
    dict(id="cal_olivet", label="Jerusalem to the Mount of Olives", from_place_id="jerusalem",
         to_place_id="mount_olives", road="steep", stadia=6, source="jos_war_5_70", enforced=True,
         tolerance_pct=10,
         quote="In The Jewish War (5.70) Josephus has the tenth legion camp on the Mount of Olives, six stadia "
               "from the city. In the Antiquities (20.169) he gives five stadia for the same hill. The model "
               "is held to the six."),
    dict(id="cal_emmaus", label="Jerusalem to Emmaus", from_place_id="jerusalem", to_place_id="emmaus",
         road="hill", stadia=60, source="gospel_luke_24_13", enforced=False, tolerance_pct=10,
         quote="Luke puts Emmaus about sixty stadia from Jerusalem. Some early manuscripts, Sinaiticus among "
               "them, read 160 stadia, which is about 18 miles. The site is disputed, so this row is shown for "
               "comparison and places no limit on the model."),
]

METHOD = [
    dict(id="floor", title="A documented floor",
         text="The totals count the moves the Gospels narrate or imply between places, and each leg says "
              "which. Three preaching tours of Galilee and the months in Perea have no itinerary. Each is "
              "pinned to one place, and only the road to that place is counted. Where a Gospel names no town, "
              "only a district or an unnamed village, the map sets a pin to stand in, and the leg is marked as "
              "a stand-in. A district named by its town, such as the region of Tyre, counts as naming the "
              "town, so that leg is not a stand-in. After the resurrection only the walk to Emmaus and the "
              "walk out to the Mount of Olives are counted. The other appearances are set down with no road "
              "between them. So the totals are a floor, and he walked more than this."),
    dict(id="distance", title="Distance",
         text="Each leg is a chain of waypoints along a known road. The straight-line distance of each link "
              "comes from the Haversine formula, rounded to a hundredth of a mile. A winding factor for the "
              "kind of road turns it into route miles."),
    dict(id="time", title="Time",
         text="Walking hours are route miles divided by pace, plus one hour for each 2,000 feet of net climb "
              "between waypoints. Descents add nothing. Boat hours are route miles divided by boat speed. "
              "The hours are hours in motion: rests, nights and Sabbaths are left out."),
    dict(id="chronology", title="Chronology",
         text="Years are counted from the first Passover of the ministry (John 2:13). Year 4 is the Passover "
              "of the cross. The anchors fit a crucifixion in AD 30 or AD 33, and Hoehner and Köstenberger "
              "argue for 33. The order of events follows Robertson's harmony in the main, with Mark and Luke "
              "as the spine in Galilee and John for the feasts. The days of the last week follow Köstenberger "
              "and Taylor."),
    dict(id="sites", title="Sites",
         text="Each place carries a grade: certain, probable, traditional or uncertain. Coordinates are "
              "those of the modern site to about three decimals. Elevations are rounded to ten feet."),
    dict(id="verification", title="Verification",
         text="Python and Pandas compute every figure. HyperFormula, a spreadsheet engine, recomputes each "
              "one from the same inputs with spreadsheet formulas. The build fails unless the two agree "
              "cell for cell. The same workbook runs in this page, so every number you open is live."),
    dict(id="text", title="The Scripture text",
         text="Quotations follow the Berean Standard Bible, which is in the public domain. The rest is retold "
              "in plain words. Mark 16:9-20 and John 7:53-8:11 are absent from the earliest manuscripts. The "
              "map cites John 7:53-8:11 where it stands and marks it. No stop depends on Mark's longer ending."),
]


def cite(id, kind, author, title, year, supports, locator=None):
    return dict(id=id, kind=kind, author=author, title=title, year=year, locator=locator, supports=supports)


CITATIONS = [
    # --- Ancient sources
    cite("jos_life_269", "Ancient", "Josephus", "Life", "c. AD 95",
         "For those in a hurry, the road through Samaria takes three days from Galilee to Jerusalem.", "269"),
    cite("jos_ant_13_255", "Ancient", "Josephus", "Jewish Antiquities", "c. AD 93",
         "John Hyrcanus took Shechem and Mount Gerizim, and the Samaritan temple there was laid waste.",
         "13.254-256"),
    cite("jos_ant_15_363", "Ancient", "Josephus", "Jewish Antiquities", "c. AD 93",
         "Herod built a temple of white stone to Augustus near the place called Paneion, at the source of "
         "the Jordan.", "15.363-364"),
    cite("jos_ant_18_28", "Ancient", "Josephus", "Jewish Antiquities", "c. AD 93",
         "Philip built up Paneas and called it Caesarea. He raised the village of Bethsaida on the lake to a "
         "city and named it Julias.", "18.28"),
    cite("jos_ant_18_252", "Ancient", "Josephus", "Jewish Antiquities", "c. AD 93",
         "The emperor Gaius took Herod's tetrarchy and added it to Agrippa's kingdom. The passage names "
         "neither Antipas nor Galilee.", "18.252"),
    cite("jos_ant_18_35", "Ancient", "Josephus", "Jewish Antiquities", "c. AD 93",
         "Valerius Gratus appointed Joseph Caiaphas high priest, and Vitellius later removed him.",
         "18.35, 95"),
    cite("jos_ant_18_116", "Ancient", "Josephus", "Jewish Antiquities", "c. AD 93",
         "Herod Antipas imprisoned John the Baptist at Machaerus and put him to death.", "18.116-119"),
    cite("jos_ant_20_118", "Ancient", "Josephus", "Jewish Antiquities", "c. AD 93",
         "Galileans by custom traveled through Samaria to the festivals, and pilgrims were attacked at the "
         "village of Ginae.", "20.118"),
    cite("jos_war_2_232", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "A Galilean pilgrim was murdered at the village called Gema, in the great plain of Samaria.",
         "2.232"),
    cite("jos_war_2_301", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "The governor Florus took up his quarters at the palace in Jerusalem and set his tribunal in "
         "front of it.", "2.301"),
    cite("jos_war_3_48", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "Samaria begins at a village in the plain named Ginea.", "3.48"),
    cite("jos_war_3_57", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "Josephus says the country, part of Agrippa's kingdom, begins at Mount Lebanon and the springs of the "
         "Jordan and reaches in breadth to the lake of Tiberias. In length it runs from the village of Arpha "
         "to Julias. Its people are a mixture of Jews and Syrians.", "3.56-58"),
    cite("jos_war_3_447", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "Vespasian camped at Sennabris, thirty stadia from Tiberias.",
         "3.447"),
    cite("jos_war_4_2", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "Lake Semechonitis is thirty stadia wide and sixty long, and its marshes reach as far as Daphne.",
         "4.3"),
    cite("jos_war_3_506", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "A description of the lake of Gennesar, its fish, the plain of Gennesaret and the spring called "
         "Capharnaum.", "3.506-521"),
    cite("jos_war_4_474", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "Jericho lies 150 stadia from Jerusalem and 60 from the Jordan.", "4.474"),
    cite("jos_war_5_70", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "The tenth legion was ordered to camp six stadia from Jerusalem, at the Mount of Olives, which lies "
         "opposite the city on the east.", "5.70"),
    cite("jos_war_5_193", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "Slabs in Greek and Latin on the temple railing warned that no foreigner might enter the holy place. "
         "In a speech Josephus gives to Titus, Rome let the Jews put to death anyone who went past the "
         "railing, even a Roman.",
         "5.193-194; 6.124-126"),
    cite("jos_war_7_217", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "Vespasian settled eight hundred veterans at a place called Emmaus, thirty stadia from Jerusalem.",
         "7.217"),
    cite("jos_apion_1_70", "Ancient", "Josephus", "Against Apion", "c. AD 97",
         "Among the Phoenicians, the Tyrians are known as the bitterest enemies of the Jews.", "1.70"),
    cite("philo_embassy_299", "Ancient", "Philo of Alexandria", "On the Embassy to Gaius", "c. AD 41",
         "Pilate set up gilded shields in Herod's palace in Jerusalem, and Tiberius ordered them moved to "
         "Caesarea.", "299-305"),
    cite("pliny_nh_2_85", "Ancient", "Pliny the Elder", "Natural History", "c. AD 77",
         "A stadium equals 125 Roman paces, which is 625 Roman feet.", "2.85"),
    cite("pliny_nh_5_74", "Ancient", "Pliny the Elder", "Natural History", "c. AD 77",
         "A list of the cities of the Decapolis, including Scythopolis, Hippos, Gadara and Gerasa.", "5.74"),
    cite("vegetius_1_9", "Ancient", "Vegetius", "Epitoma rei militaris", "c. AD 390",
         "Recruits were trained to march twenty Roman miles in five summer hours at the military step.",
         "1.9"),
    cite("enoch_6_6", "Ancient", "1 Enoch", "The Book of the Watchers", "third century BC",
         "Two hundred Watchers came down on the summit of Mount Hermon and bound themselves by an oath.",
         "6:6"),
    cite("macc_4_36", "Ancient", "1 Maccabees", "First Book of Maccabees", "c. 100 BC",
         "Judas Maccabeus cleansed and rededicated the temple, and Israel kept the dedication for eight days "
         "each year.", "4:36-59"),
    cite("mishnah_sukkah", "Ancient", "Mishnah", "Tractate Sukkah", "c. AD 200",
         "At the Feast of Booths a priest poured water from Siloam at the altar on each of seven days, and "
         "golden lampstands were lit in the Court of the Women.", "4:1, 4:9, 5:2-3"),
    cite("origen_john", "Ancient", "Origen", "Commentary on John", "c. AD 235",
         "Origen rejects Gerasa and Gadara and names Gergesa, an old town near the lake with a steep bank at "
         "the water's edge.", "book 6, chapter 24"),
    cite("epiphanius_weights", "Ancient", "Epiphanius of Salamis", "On Weights and Measures",
         "late fourth century",
         "When Hadrian came to Jerusalem he found a small church of God on Zion, at the place where the "
         "disciples went up to the upper room.", "14"),
    cite("eusebius_onomasticon", "Ancient", "Eusebius of Caesarea", "Onomasticon", "c. AD 325",
         "A gazetteer of biblical places as they stood in the fourth century, with entries for Nain, "
         "Chorazin and Ephraim."),
    cite("peter_deacon_places", "Ancient", "Peter the Deacon", "Liber de locis sanctis", "1137",
         "Stone steps near Capernaum where the Lord stood, and in the same place by the lake a field with "
         "seven springs, where the stone of the loaves had been made into an altar. On a mountain nearby, a "
         "cave where he spoke the Beatitudes. The passage probably comes from a lost part of Egeria's account "
         "of her journey in 381 to 384.",
         "section V, pp. 196-200 in the translation of John Wilkinson, Egeria's Travels to the Holy Land "
         "(1981)"),
    cite("madaba_map", "Ancient", "Madaba Mosaic Map", "Floor mosaic, Church of St. George, Madaba",
         "sixth century",
         "The oldest surviving map of the land. It marks Bethabara and the place of John's baptism by "
         "the Jordan."),
    cite("gospel_john_11_18", "Ancient", "John", "The Gospel according to John", "first century",
         "Bethany was near Jerusalem, about fifteen stadia off.", "11:18"),
    cite("gospel_luke_24_13", "Ancient", "Luke", "The Gospel according to Luke", "first century",
         "Emmaus was about sixty stadia from Jerusalem.", "24:13"),
    # --- Geography and roads
    cite("beitzel_atlas", "Geography", "Barry J. Beitzel", "The New Moody Atlas of the Bible", "2009",
         "Maps and discussion of the roads, regions and sites of first-century Palestine."),
    cite("rainey_notley", "Geography", "Anson F. Rainey and R. Steven Notley",
         "The Sacred Bridge: Carta's Atlas of the Biblical World", "2006",
         "Site identifications for the Gospel period, including Bethany beyond the Jordan, Magadan and "
         "Ephraim, and the tribal borders of Joshua 13 to 19."),
    cite("aharoni_land", "Geography", "Yohanan Aharoni", "The Land of the Bible: A Historical Geography",
         "1979", "The borders of Canaan in Numbers 34 and the tribal boundaries of Joshua 13 to 19, traced town by "
         "town. The tribal overlay follows these lines."),
    cite("dorsey_roads", "Geography", "David A. Dorsey", "The Roads and Highways of Ancient Israel", "1991",
         "A study of the roads of ancient Israel in the time of the Hebrew Bible. The map assumes the same "
         "lines still served in the first century."),
    cite("roll_roads", "Geography", "Israel Roll", "The Roman Road System in Judaea", "1983",
         "The Roman roads of Judea and their milestones, and the line of the road from Jerusalem to Jericho.",
         "The Jerusalem Cathedra 3, pp. 136-161"),
    cite("riesner_bethany", "Geography", "Rainer Riesner",
         "Bethany Beyond the Jordan (John 1:28): Topography, Theology and History in the Fourth Gospel", "1987",
         "The case that John's Bethany is Batanea in the north, with a review of the southern tradition.",
         "Tyndale Bulletin 38, pp. 29-63"),
    # --- Archaeology
    cite("murphy_oconnor", "Archaeology", "Jerome Murphy-O'Connor",
         "The Holy Land: An Oxford Archaeological Guide", "2008",
         "Archaeological summaries of the Jerusalem sites, Jericho, Jacob's well and the lake towns.",
         "5th edition"),
    cite("fiensy_strange", "Archaeology", "David A. Fiensy and James Riley Strange, editors",
         "Galilee in the Late Second Temple and Mishnaic Periods, Volume 2: The Archaeological Record from "
         "Cities, Towns, and Villages", "2015",
         "Excavation reports for Nazareth, Cana, Capernaum, Magdala and other Galilean sites."),
    cite("yeivin_korazim", "Archaeology", "Ze'ev Yeivin",
         "The Synagogue at Korazim: The 1962-1964, 1980-1987 Excavations", "2000",
         "The excavation report for the synagogue at Chorazin.",
         "IAA Reports 10"),
    cite("reed_archaeology", "Archaeology", "Jonathan L. Reed", "Archaeology and the Galilean Jesus", "2000",
         "Stone vessels, ritual baths and burial customs mark the villages of Galilee as Jewish."),
    cite("mccollough_cana", "Archaeology", "C. Thomas McCollough",
         "Searching for Cana: Where Jesus Turned Water into Wine", "2015",
         "The case for Khirbet Qana as Cana of Galilee.", "Biblical Archaeology Review 41.6"),
    cite("loffreda_capernaum", "Archaeology", "Stanislao Loffreda", "Recovering Capharnaum", "1985",
         "The Franciscan excavations of the houses, the synagogue and the house venerated as Peter's.",
         "Studium Biblicum Franciscanum Guides 1"),
    cite("tzaferis_kursi", "Archaeology", "Vassilios Tzaferis", "The Excavations of Kursi-Gergesa", "1983",
         "The Byzantine monastery and chapel at Kursi on the east shore, which the excavators tie to the swine "
         "miracle.",
         "Atiqot 16"),
    cite("notley_bethsaida", "Archaeology", "R. Steven Notley", "Et-Tell Is Not Bethsaida", "2007",
         "The argument that Bethsaida lay on the shore, away from the inland mound of et-Tell.",
         "Near Eastern Archaeology 70.4, pp. 220-230"),
    cite("nun_harbors", "Archaeology", "Mendel Nun", "Ports of Galilee", "1999",
         "A survey of the ancient harbors around the lake, found when the water fell.", "Biblical Archaeology Review 25.4"),
    cite("nun_fishermen", "Archaeology", "Mendel Nun",
         "The Sea of Galilee and Its Fishermen in the New Testament", "1989",
         "The warm springs at Tabgha draw fish in winter, and the fishermen of Capernaum worked there in "
         "winter and early spring.", "p. 14"),
    cite("luca_tabgha", "Archaeology", "M. Luca", "Tabgha", "2024",
         "A church on the shore at Tabgha keeps the memory of the risen Jesus appearing to the apostles and of "
         "the primacy given to Peter (John 21:15-19). A text of the early ninth century is the first to link "
         "the place with the table (Latin mensa) where Jesus sat with his disciples. Luca takes the mensa "
         "named in the Commemoratorium to be the rock that became the focus of the church of the Primacy. A "
         "pilgrim of 1217 calls the church of the risen Jesus's appearance the church at the Lord's table. "
         "Steps cut in the rock are still seen on the south side of the church.",
         "pp. 1-4, published online by the Studium Biblicum Franciscanum, Jerusalem"),
    cite("wilkinson_egeria", "Archaeology", "John Wilkinson", "Egeria's Travels to the Holy Land", "1981",
         "Four steps remain beside a chapel on the shore at Tabgha, and a worn outcrop of rock lies just "
         "inside the chapel. Wilkinson thinks it likely the steps recall the risen Lord standing on the "
         "shore (John 21:4).", "p. 196, note 3"),
    cite("wachsmann_boat", "Archaeology", "Shelley Wachsmann",
         "The Sea of Galilee Boat: An Extraordinary 2000 Year Old Discovery", "1995",
         "The first-century boat found near Ginosar in 1986: about 27 feet long, with a mast and room for "
         "four rowers and a helmsman."),
    cite("gibson_final_days", "Archaeology", "Shimon Gibson",
         "The Final Days of Jesus: The Archaeological Evidence", "2009",
         "The archaeology of the trial and burial sites, with the governor's praetorium placed at Herod's "
         "palace."),
    # --- Chronology
    cite("hoehner_chronology", "Chronology", "Harold W. Hoehner", "Chronological Aspects of the Life of Christ",
         "1977",
         "A ministry of about three and a half years, with the baptism in AD 29 and the crucifixion on Friday, "
         "April 3, AD 33. Hoehner does not count the feast of John 5:1 as a Passover. He prefers Booths and "
         "grants that certainty is probably out of reach."),
    cite("kostenberger_final_days", "Chronology", "Andreas J. Köstenberger and Justin Taylor",
         "The Final Days of Jesus", "2014",
         "A day-by-day account of Passion Week, with the crucifixion dated to AD 33."),
    # --- Commentary and harmony
    cite("robertson_harmony", "Commentary", "A. T. Robertson",
         "A Harmony of the Gospels for Students of the Life of Christ", "1922",
         "The order of events used for this map and the placing of Luke's journey section beside John's "
         "feasts."),
    cite("macarthur_study", "Commentary", "John MacArthur", "The MacArthur Study Bible", "1997",
         "Study notes that take two temple cleansings and read the Sermon on the Mount and the Sermon on the "
         "Plain as more likely one event.",
         "notes on Luke 6:17-49 and John 2:15, as printed in the 2010 ESV edition (first published 1997)"),
    cite("carson_john", "Commentary", "D. A. Carson", "The Gospel according to John", "1991",
         "Exegesis of John's feasts, the two temple cleansings and the day of the Last Supper.",
         "Pillar commentary series"),
    cite("carson_matthew", "Commentary", "D. A. Carson", "Matthew", "1984",
         "Matthew's arrangement by topic in chapter 8 and in the fig-tree account.",
         "The Expositor's Bible Commentary, volume 8"),
    cite("morris_john", "Commentary", "Leon Morris", "The Gospel according to John", "1995",
         "A commentary that holds two temple cleansings.",
         "revised edition, NICNT"),
    cite("kostenberger_john", "Commentary", "Andreas J. Köstenberger", "John", "2004",
         "The chronology of John's Passovers, and a reading of John 18:28 that agrees with the Synoptic date "
         "of the supper.", "Baker Exegetical Commentary"),
    cite("blomberg_reliability", "Commentary", "Craig L. Blomberg", "The Historical Reliability of the Gospels",
         "2007",
         "The Evangelists often arranged passages by topic, and that habit explains some differences in order. "
         "On the fig tree Blomberg says Matthew telescoped two days into one paragraph, and that Mark allows "
         "the tree to have begun dying at once.", "2nd edition, p. 168 (topical order) and p. 178 (fig tree)"),
    cite("poythress", "Commentary", "Vern S. Poythress",
         "Inerrancy and the Gospels: A God-Centered Approach to the Challenges of Harmonization", "2012",
         "A God-centered account of harmonization, worked out first on the centurion's servant."),
    cite("sproul_john", "Commentary", "R. C. Sproul", "John", "2009",
         "Reformed exposition of the signs and discourses of John, including the Bread of Life.",
         "St. Andrew's Expositional Commentary"),
    cite("calvin_harmony", "Commentary", "John Calvin",
         "Commentary on a Harmony of the Evangelists, Matthew, Mark, and Luke", "1555",
         "The Evangelists did not always keep the order of time. The notes name Calvin where they report his "
         "readings: the Sermon as one discourse, the centurion who asks through others, the two men of Matthew "
         "8:28, Luke's eight days counted from both ends, the blind man who calls out as Jesus nears Jericho "
         "and is healed as he leaves, Mark's third hour as the part of the day that ran until noon, and his "
         "view that it is highly probable Jesus hung on the cross no more than three hours.",
         "comments on Matthew 5:1, 8:5, 8:28, 17:1 and 20:29 and on Mark 15:25, and the sections on "
         "Matthew 8:14-18 and 8:23-27 for the order of time"),
    cite("augustine_harmony", "Commentary", "Augustine of Hippo",
         "The Harmony of the Gospels (De consensu evangelistarum)", "c. AD 400",
         "The earliest full treatment of the differences, including the two settings of the Sermon, the "
         "centurion's messengers and the two men of Matthew 8:28.",
         "book 2, chapters 19, 20 and 24"),
    cite("bock_luke", "Commentary", "Darrell L. Bock", "Luke", "1994-1996",
         "The structure of Luke's journey section, the placing of the Nazareth sermon, his judgment that Luke "
         "more likely rearranged the order of the temptations, and the reason he credits to Schulz, that "
         "Jerusalem is the place where Luke's story reaches its conflict.",
         "Baker Exegetical Commentary, 2 volumes"),
    cite("archer", "Commentary", "Gleason L. Archer", "Encyclopedia of Bible Difficulties", "1982",
         "A proposed harmony for the blind men of Jericho: the plea as Jesus came in, the healing as he went "
         "out."),
    cite("wenham_easter", "Commentary", "John Wenham",
         "Easter Enigma: Are the Resurrection Accounts in Conflict?", "1984",
         "A reconstruction of the resurrection morning that fits the four accounts into one sequence."),
    cite("heiser_unseen", "Commentary", "Michael S. Heiser",
         "The Unseen Realm: Recovering the Supernatural Worldview of the Bible", "2015",
         "Caesarea Philippi and Hermon lay in ancient Bashan, a region tied in Jewish thought to the powers "
         "of darkness, which sharpens the words about the gates of Hades."),
    cite("mackie_bibleproject", "Commentary", "BibleProject", "Luke 1-9 and Luke 10-24", "2016",
         "The middle section of Luke, from Luke 9:51 to 19:27, is Jesus' long journey to Jerusalem, on which "
         "he teaches his followers what it means to follow him.",
         "overview videos, with the Luke guide, bibleproject.com"),
    cite("lennox_gunning", "Commentary", "John C. Lennox",
         "Gunning for God: Why the New Atheists Are Missing the Target", "2011",
         "The historical case for the empty tomb and the appearances, including the weight of the women's "
         "testimony."),
    cite("washer_gospel", "Commentary", "Paul Washer", "The Gospel's Power and Message", "2012",
         "An exposition of the cross as the place where the justice and the mercy of God meet."),
    cite("edersheim", "Commentary", "Alfred Edersheim", "The Life and Times of Jesus the Messiah", "1883",
         "The temple ceremonies of Passover, Tabernacles and the Dedication as the setting of his words at "
         "each feast."),
    # --- Method
    cite("naismith", "Method", "W. W. Naismith", "Excursions: Cruach Ardran, Stobinian, and Ben More", "1892",
         "The walking rule: an hour for every three miles on the map, with an added hour for every 2,000 "
         "feet of ascent.", "Scottish Mountaineering Club Journal 2, p. 136"),
    cite("casson_speed", "Method", "Lionel Casson", "Speed under Sail of Ancient Ships", "1951",
         "Ancient ships made 4 to 6 knots with a fair wind and about 2 knots against it.",
         "Transactions of the American Philological Association 82, pp. 136-148"),
    cite("sinnott_haversine", "Method", "R. W. Sinnott", "Virtues of the Haversine", "1984",
         "The Haversine formula for great-circle distance, which stays accurate over short distances.",
         "Sky and Telescope 68.2, p. 159"),
    cite("moritz_grs80", "Method", "H. Moritz", "Geodetic Reference System 1980", "2000",
         "The mean radius of the Earth, 6,371.0088 km.", "Journal of Geodesy 74, pp. 128-133"),
    cite("hyperformula", "Method", "Handsoncode", "HyperFormula", "version 3.5.0",
         "The spreadsheet engine that recomputes every figure in the build and in this page.",
         "GPL-3.0 license"),
]
