"""Festivals, Gospel differences, assumptions, calibration, method notes and citations.

Festival stops and the stops tied to each difference are filled in by the build
from the tags on the stops themselves, so each link is written once.
"""

FESTIVALS = [
    dict(id="passover_1", name="Passover", also_called="Pesach", year=1, season="Spring",
         month="Nisan (March or April)", went_to_jerusalem=True, refs=["John 2:13", "John 2:23"],
         summary="He went up from Capernaum, drove the traders from the temple courts and did signs that "
                 "many saw. Nicodemus came to him at night.",
         significance="Passover kept the night Israel left Egypt, with a lamb slain for each household (Exodus "
                      "12:1-14). John the Baptist had just called Jesus the Lamb of God (John 1:29). His first "
                      "public act in Jerusalem came at this feast.",
         sources=["carson_john", "edersheim"]),
    dict(id="unnamed_feast", name="Unnamed feast", also_called="A feast of the Jews", year=2, season="Spring",
         month="Unnamed", went_to_jerusalem=True, refs=["John 5:1"],
         summary="He healed a man at the pool of Bethesda who had been an invalid for thirty-eight years. It "
                 "was the Sabbath, and the dispute that followed turned on his claim to work as his Father "
                 "works.",
         significance="John leaves the feast unnamed. Robertson marks it as possibly the second Passover, and "
                      "many harmonies count it so. Hoehner argues for the Feast of Booths, and others for "
                      "Pentecost or Purim. If it was a Passover, the ministry ran about three and a half "
                      "years.",
         sources=["robertson_harmony", "hoehner_chronology"]),
    dict(id="passover_3", name="Passover", also_called="Pesach", year=3, season="Spring",
         month="Nisan (March or April)", went_to_jerusalem=False, refs=["John 6:4", "John 7:1"],
         summary="The Passover was near when he fed five thousand on the east shore. He stayed in Galilee "
                 "that spring, because the leaders in Judea were seeking to kill him.",
         significance="He gave bread in the wilderness at Passover time and then taught in Capernaum that he "
                      "is the bread of life (John 6:35). The crowd wanted to make him king by force "
                      "(John 6:15).",
         sources=["carson_john"]),
    dict(id="tabernacles", name="Tabernacles", also_called="Sukkot, the Feast of Booths", year=3,
         season="Autumn", month="Tishri (September or October)", went_to_jerusalem=True,
         refs=["John 7:2", "John 7:10", "John 7:14", "John 7:37"],
         summary="He went up in private after his brothers and began to teach in the temple at the middle of "
                 "the feast. On the last day he cried out that the thirsty should come to him.",
         significance="For seven days priests poured water from Siloam at the altar, and great lamps burned "
                      "in the Court of the Women. Against that setting he offered living water "
                      "(John 7:37-38) and called himself the light of the world (John 8:12).",
         sources=["mishnah_sukkah", "edersheim"]),
    dict(id="dedication", name="Dedication", also_called="Hanukkah, the Feast of Lights", year=3,
         season="Winter", month="Kislev (December)", went_to_jerusalem=True, refs=["John 10:22-23"],
         summary="It was winter, and he walked in Solomon's colonnade. Asked plainly if he was the Christ, he "
                 "answered that he and the Father are one, and they took up stones to stone him.",
         significance="The feast remembered the cleansing of the temple in 164 BC, after Antiochus defiled "
                      "it. At the feast of the temple's rededication he spoke of himself as the one the "
                      "Father consecrated and sent into the world (John 10:36).",
         sources=["macc_4_36", "edersheim"]),
    dict(id="passover_4", name="Passover", also_called="Pesach", year=4, season="Spring",
         month="Nisan (March or April)", went_to_jerusalem=True,
         refs=["John 11:55", "John 12:1", "John 12:12", "Matthew 26:2", "Mark 14:1", "Luke 22:1"],
         summary="He reached Bethany six days before the feast and rode into the city the next day. He "
                 "taught in the temple, ate the Passover with the Twelve and was crucified.",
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
         resolution="Morris, Köstenberger and MacArthur hold that he cleared the courts twice, and Carson "
                    "judges that the most natural reading. The details differ. In John he makes a whip of "
                    "cords and speaks of his Father's house as a house of trade. In the Synoptics he quotes "
                    "Isaiah and Jeremiah and calls it a den of robbers. Traders driven out once would have "
                    "been back within three years.",
         other_views="Many scholars hold that there was one cleansing and that John moved it forward to open "
                     "his Gospel with its theme. They note that the Synoptics record only one visit to "
                     "Jerusalem, so they had one place to tell it.",
         sources=["carson_john", "morris_john", "kostenberger_john", "macarthur_study"]),
    dict(id="sermon_mount_plain", title="The Sermon on the Mount and the Sermon on the Plain",
         kind="Arrangement",
         passages=dict(matthew="Matthew 5:1-7:29", luke="Luke 6:17-49"),
         observation="Matthew says he went up on the mountain and sat down, and gives 107 verses. Luke says "
                     "he came down and stood on a level place, and gives 30.",
         resolution="Calvin and most Reformed commentators since read them as one sermon reported at two "
                    "lengths. Carson notes that Luke's level place can be a plateau in the hills, so the "
                    "settings agree. Both reports begin with beatitudes, end with the two builders, and are "
                    "followed by the centurion at Capernaum.",
         other_views="Augustine thought he spoke twice the same day: first to the disciples on the height, "
                     "then to the crowd below. Others note that a traveling teacher repeats his best "
                     "material in many towns.",
         sources=["calvin_harmony", "carson_matthew", "augustine_harmony", "macarthur_study"]),
    dict(id="matthew_arrangement", title="Matthew's order by theme", kind="Arrangement",
         passages=dict(matthew="Matthew 8:1-9:34; 10:1-42; 12:1-14", mark="Mark 1:29-3:6; 4:35-5:43; 6:7-13",
                       luke="Luke 4:38-6:11; 8:22-56; 9:1-6"),
         observation="Matthew sets ten miracles together in chapters 8 and 9, after the Sermon. Mark and Luke "
                     "place several of them earlier or later. Matthew also tells of the Sabbath disputes and "
                     "the mission of the Twelve at other points than Mark and Luke do.",
         resolution="Matthew arranges by subject. Chapters 5 to 7 give the King's words, and chapters 8 and "
                    "9 the King's works. Calvin observed that the Evangelists did not always keep the order "
                    "of time, and Carson and Blomberg read Matthew the same way. Matthew seldom claims "
                    "strict sequence in these chapters. This map follows Mark and Luke where they agree "
                    "on order.",
         sources=["calvin_harmony", "carson_matthew", "blomberg_reliability"]),
    dict(id="nazareth_rejection", title="One rejection at Nazareth or two", kind="Chronology",
         passages=dict(luke="Luke 4:16-30", matthew="Matthew 13:54-58", mark="Mark 6:1-6"),
         observation="Luke sets a rejection at Nazareth at the opening of the Galilean ministry. Matthew and "
                     "Mark set one much later, after the parables and the raising of Jairus's daughter.",
         resolution="Robertson and Thomas and Gundry hold that he went twice. Luke's visit ends with an "
                    "attempt on his life. Mark's ends with unbelief and a few healings (Mark 6:5-6), and his "
                    "disciples are with him. This map shows both visits.",
         other_views="Bock and others think Luke moved a single visit forward to open the ministry with its "
                     "program. They note that Luke 4:23 already assumes work done in Capernaum.",
         sources=["robertson_harmony", "thomas_gundry", "bock_luke"]),
    dict(id="centurion", title="Who spoke for the centurion", kind="Detail",
         passages=dict(matthew="Matthew 8:5-13", luke="Luke 7:1-10"),
         observation="In Matthew the centurion comes and speaks to Jesus. In Luke he sends Jewish elders and "
                     "then friends, and the two never meet.",
         resolution="Augustine and Calvin answer from ordinary speech: a man does what he does through his "
                    "agents. Matthew states the request in brief, and Luke names the messengers. Poythress "
                    "adds that Matthew's short form keeps the reader's eye on the Gentile's faith, which is "
                    "Matthew's point.",
         other_views="Some suggest the centurion sent messengers first and came out himself at the end.",
         sources=["augustine_harmony", "calvin_harmony", "poythress"]),
    dict(id="gadarene_demoniac", title="Gadarenes or Gerasenes, one man or two", kind="Detail",
         passages=dict(matthew="Matthew 8:28-34", mark="Mark 5:1-20", luke="Luke 8:26-39"),
         observation="Matthew names the country of the Gadarenes and tells of two men. Mark and Luke name "
                     "the Gerasenes and tell of one.",
         resolution="Gadara was the chief city of the district, six miles from the lake. Gerasa was a larger "
                    "Decapolis city thirty miles off. Either name could label the region for readers far "
                    "away. Origen knew a town called Gergesa on the shore itself, and Kursi fits his "
                    "description. On the number, Mark and Luke follow the man who spoke and was sent home, "
                    "and Matthew counts both. Calvin and Archer read it this way.",
         sources=["origen_john", "calvin_harmony", "archer", "tzaferis_kursi"]),
    dict(id="jericho_blind", title="The blind men at Jericho", kind="Detail",
         passages=dict(matthew="Matthew 20:29-34", mark="Mark 10:46-52", luke="Luke 18:35-43"),
         observation="Matthew tells of two blind men healed as he left Jericho. Mark tells of one, "
                     "Bartimaeus, as he left. Luke tells of one as he drew near.",
         resolution="Two answers are common. There were two Jerichos in that day: the old mound and Herod's "
                    "new city a mile south, so a healing between them was leaving one and nearing the other. "
                    "Or the man called out as Jesus came in and was healed as he went out, and Luke tells it "
                    "in one piece before Zacchaeus. Calvin took the second. On the number, Mark names the "
                    "one the church knew. Carson and Archer set out both answers.",
         sources=["carson_matthew", "archer", "calvin_harmony"]),
    dict(id="bethany_anointing", title="When Mary anointed him", kind="Chronology",
         passages=dict(john="John 12:1-8", matthew="Matthew 26:6-13", mark="Mark 14:3-9", luke="Luke 7:36-50"),
         observation="John dates the supper at Bethany six days before the Passover, before the entry. "
                     "Matthew and Mark tell it after noting that the Passover was two days off. Luke has an "
                     "anointing in Galilee much earlier.",
         resolution="John gives the date: he came to Bethany six days before the Passover, and they gave him "
                    "a supper there (John 12:1-2). Carson places the supper on the Saturday evening before "
                    "the entry. On this reading Matthew and Mark tell the story by topic and set Mary's gift "
                    "beside Judas's bargain. Neither says the supper fell two days before the feast. Luke's "
                    "scene is another woman at another table: a sinner in a Pharisee's house in Galilee.",
         other_views="Robertson keeps the place Matthew and Mark give it. He sets the supper on the Tuesday "
                     "evening and has Judas go to the priests that night, stung by the rebuke.",
         sources=["robertson_harmony", "carson_john", "carson_matthew"]),
    dict(id="passovers_length", title="How long the ministry lasted", kind="Chronology",
         passages=dict(john="John 2:13; 5:1; 6:4; 11:55", matthew="Matthew 26:2", mark="Mark 14:1",
                       luke="Luke 22:1"),
         observation="Matthew, Mark and Luke name one Passover, the last. John names three and an "
                     "unnamed feast.",
         resolution="John supplies the calendar. Three Passovers require a ministry of more than two years. "
                    "Hoehner argues for about three and a half, with a fourth Passover between John 2:13 and "
                    "John 6:4. Robertson marks the feast of John 5:1 as possibly that Passover. The Synoptics "
                    "hint at the same span: ripe grain in Mark 2:23 and green grass at the feeding in Mark "
                    "6:39 mark two springs before the last.",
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
         resolution="Matthew compresses, as he often does. He finishes the fig tree in one paragraph. Mark "
                    "keeps the two mornings and sets the temple between them, so that the barren tree comments "
                    "on the barren temple. Matthew's 'immediately' holds true: the tree was dead within a day. "
                    "Carson and Blomberg read it this way.",
         sources=["carson_matthew", "blomberg_reliability"]),
    dict(id="first_disciples", title="When the first disciples were called", kind="Chronology",
         passages=dict(john="John 1:35-51", matthew="Matthew 4:18-22", mark="Mark 1:16-20", luke="Luke 5:1-11"),
         observation="In John, Andrew, Peter, Philip and Nathanael meet him at the Jordan. In the Synoptics "
                     "he calls Peter, Andrew, James and John from their boats in Galilee.",
         resolution="These are two stages. The men first met him in Judea as followers of the Baptist and went "
                    "north with him (John 2:2). Months later he called them from their nets to leave the trade "
                    "for good. The earlier meeting explains why they went at a word (Mark 1:18). Morris, "
                    "Carson and Robertson read the two accounts this way.",
         other_views="Luke tells the call with a great catch of fish and sets it after the first Sabbath at "
                     "Capernaum (Luke 5:1-11). Robertson prints it beside Mark's account. Others read it as "
                     "a later, third call.",
         sources=["morris_john", "carson_john", "robertson_harmony"]),
    dict(id="luke_journey", title="Luke's one journey and John's several visits", kind="Arrangement",
         passages=dict(luke="Luke 9:51-19:27", john="John 7:10; 10:22; 10:40; 11:7; 11:54; 12:1"),
         observation="Luke 9:51 to 19:27 reads as one long journey to Jerusalem. John records several trips "
                     "in the same months: the Feast of Booths, the Dedication, Bethany and Ephraim.",
         resolution="Luke marks the journey three times, at Luke 9:51, Luke 13:22 and Luke 17:11. Robertson "
                    "and Thomas and Gundry fit John's three approaches to Jerusalem to those three marks. Luke "
                    "orders the section by purpose. From Luke 9:51 on, Jesus is on his way to the cross. "
                    "Mackie and Collins present these chapters as a journey that Luke designed to teach "
                    "discipleship on the way there. This map follows John for the places and Luke for the "
                    "teaching.",
         sources=["robertson_harmony", "thomas_gundry", "bock_luke", "mackie_bibleproject"]),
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
         observation="Matthew names two women and one angel. Mark names three women and a young man in "
                     "white. Luke names several women and two men. John follows Mary Magdalene alone.",
         resolution="The accounts are selective. A group of women went at dawn. Mary Magdalene saw the stone "
                    "moved and ran to tell Peter and John before the rest went in (John 20:1-2). Where two "
                    "angels stood, a writer may report the one who spoke. No Gospel claims to give the whole "
                    "list of women or of angels. Wenham works the four accounts into one sequence.",
         sources=["wenham_easter", "carson_john"]),
    dict(id="temptation_order", title="The order of the temptations", kind="Arrangement",
         passages=dict(matthew="Matthew 4:5-10", luke="Luke 4:5-12"),
         observation="Matthew's order is the stones, the temple and the mountain. Luke's order is the "
                     "stones, the mountain and the temple.",
         resolution="Matthew gives the sequence. He links the scenes with 'then' and 'again', and ends with "
                    "the command, 'Away from Me, Satan!' (Matthew 4:10), which closes the encounter. Luke's "
                    "Greek joins the scenes with a plain 'and', which claims no order. He ends at the temple "
                    "in Jerusalem, where his Gospel begins and ends. Carson and Bock give this reading.",
         sources=["carson_matthew", "bock_luke"]),
    dict(id="crucifixion_hour", title="The third hour and the sixth", kind="Detail",
         passages=dict(mark="Mark 15:25", john="John 19:14"),
         observation="Mark says they crucified him at the third hour. John says it was about the sixth hour "
                     "when Pilate brought him out.",
         resolution="Carson and Morris point out that people without clocks named the nearest quarter of the "
                    "day. A time in the late morning could be called the third hour by one witness and about "
                    "the sixth by another. John himself says 'about'.",
         other_views="Others hold that John counts the hours from midnight, as Roman law did for the civil "
                     "day. That puts Pilate's verdict near six in the morning and agrees with Mark's "
                     "nine o'clock.",
         sources=["carson_john", "morris_john"]),
]

# The order here is the row order of the Assumptions sheet: row 2 first.
ASSUMPTIONS = [
    dict(id="walk_mph", label="Walking pace on level ground", value=2.75, unit="mph", minimum=2.0, maximum=3.5,
         step=0.05,
         basis="A fit adult walks about 3 mph on a level road. A mixed company on foot for days, with loads, "
               "averages less. The model uses 2.75 mph, inside the documented band of 2.5 to 3.0. Josephus "
               "allows three days from Galilee to Jerusalem through Samaria, which is about 25 miles a day.",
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
         quote="Josephus puts the Mount of Olives six stadia from the city."),
    dict(id="cal_emmaus", label="Jerusalem to Emmaus", from_place_id="jerusalem", to_place_id="emmaus",
         road="hill", stadia=60, source="gospel_luke_24_13", enforced=False, tolerance_pct=10,
         quote="Luke puts Emmaus about sixty stadia from Jerusalem. The site is disputed, so this row is shown "
               "for comparison and places no limit on the model."),
]

METHOD = [
    dict(id="floor", title="A documented floor",
         text="The totals count the moves the Gospels narrate between named places. Three preaching tours of "
              "Galilee and the months in Perea have no itinerary. Each is pinned to one named place and marked "
              "as a stand-in. The appearances after the resurrection are set down with no road between them. "
              "So the totals are a floor, and he walked more than this."),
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
              "argue for 33. The order of events follows the harmonies of Robertson and of Thomas and Gundry, "
              "with Mark and Luke as the spine in Galilee and John for the feasts. The days of the last week "
              "follow Köstenberger and Taylor."),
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
    cite("jos_war_3_57", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "The lands of Philip's tetrarchy were inhabited by Jews and Syrians together.", "3.56-58"),
    cite("jos_war_3_447", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "Vespasian camped at Sennabris, thirty stadia from Tiberias, at the south end of the lake.",
         "3.447"),
    cite("jos_war_4_2", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "Lake Semechonitis is thirty stadia wide and sixty long, and its marshes reach as far as Daphne.",
         "4.2-3"),
    cite("jos_war_3_506", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "A description of the lake of Gennesar, its fish, the plain of Gennesaret and the spring called "
         "Capharnaum.", "3.506-521"),
    cite("jos_war_4_474", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "Jericho lies 150 stadia from Jerusalem and 60 from the Jordan.", "4.474"),
    cite("jos_war_5_70", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "The Mount of Olives lies opposite the city on the east, six stadia away.", "5.70"),
    cite("jos_war_5_193", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "Slabs in Greek and Latin on the temple balustrade warned that no foreigner might enter the holy "
         "place.", "5.193-194"),
    cite("jos_war_7_217", "Ancient", "Josephus", "The Jewish War", "c. AD 75",
         "Vespasian settled eight hundred veterans at a place called Emmaus, thirty stadia from Jerusalem.",
         "7.217"),
    cite("jos_apion_1_70", "Ancient", "Josephus", "Against Apion", "c. AD 97",
         "Among the Phoenicians, the Tyrians are known as the bitterest enemies of the Jews.", "1.70"),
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
         "At the Feast of Booths priests poured water from Siloam at the altar, and great lamps were lit in "
         "the Court of the Women.", "4:9-5:4"),
    cite("origen_john", "Ancient", "Origen", "Commentary on John", "c. AD 235",
         "Origen knew a town called Gergesa on the lake, with a steep place beside the water.", "book 6"),
    cite("eusebius_onomasticon", "Ancient", "Eusebius of Caesarea", "Onomasticon", "c. AD 325",
         "A gazetteer of biblical places as they stood in the fourth century, with entries for Nain, "
         "Chorazin and Ephraim."),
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
         "Ephraim."),
    cite("dorsey_roads", "Geography", "David A. Dorsey", "The Roads and Highways of Ancient Israel", "1991",
         "The lines of the ancient roads: the Jordan valley road, the ridge road through Samaria and the "
         "ascents from Jericho."),
    cite("roll_roads", "Geography", "Israel Roll", "The Roman Road System in Judaea", "1983",
         "The Roman roads of Judea and their milestones, including the road from Jerusalem to Jericho.",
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
         "Excavation reports for Nazareth, Cana, Capernaum, Magdala, Chorazin and other Galilean sites."),
    cite("reed_archaeology", "Archaeology", "Jonathan L. Reed", "Archaeology and the Galilean Jesus", "2000",
         "Stone vessels, ritual baths and burial customs mark the villages of Galilee as Jewish."),
    cite("mccollough_cana", "Archaeology", "C. Thomas McCollough",
         "Searching for Cana: Where Jesus Turned Water into Wine", "2015",
         "The case for Khirbet Qana as Cana of Galilee.", "Biblical Archaeology Review 41.6"),
    cite("loffreda_capernaum", "Archaeology", "Stanislao Loffreda", "Recovering Capharnaum", "1993",
         "The Franciscan excavations of the houses, the synagogue and the house venerated as Peter's.",
         "2nd edition"),
    cite("tzaferis_kursi", "Archaeology", "Vassilios Tzaferis", "The Excavations of Kursi-Gergesa", "1983",
         "The Byzantine monastery and chapel that marked the place of the swine miracle on the east shore.",
         "Atiqot 16"),
    cite("notley_bethsaida", "Archaeology", "R. Steven Notley", "Et-Tell Is Not Bethsaida", "2007",
         "The argument that Bethsaida lay on the shore, away from the inland mound of et-Tell.",
         "Near Eastern Archaeology 70.4, pp. 220-230"),
    cite("nun_harbors", "Archaeology", "Mendel Nun", "Ports of Galilee", "1999",
         "A survey of the ancient harbors around the lake, found when the water fell, and of the fishing "
         "grounds at Tabgha.", "Biblical Archaeology Review 25.4"),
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
         "A ministry of about three and a half years, with the baptism in AD 29 and the crucifixion on "
         "Friday, April 3, AD 33."),
    cite("kostenberger_final_days", "Chronology", "Andreas J. Köstenberger and Justin Taylor",
         "The Final Days of Jesus", "2014",
         "A day-by-day account of Passion Week, with the crucifixion dated to AD 33."),
    # --- Commentary and harmony
    cite("robertson_harmony", "Commentary", "A. T. Robertson",
         "A Harmony of the Gospels for Students of the Life of Christ", "1922",
         "The order of events used for this map, and the placing of Luke's journey section beside John's "
         "feasts."),
    cite("thomas_gundry", "Commentary", "Robert L. Thomas and Stanley N. Gundry", "A Harmony of the Gospels",
         "1978",
         "A modern harmony with essays on the order of events and the differences between the accounts."),
    cite("macarthur_study", "Commentary", "John MacArthur", "The MacArthur Study Bible", "1997",
         "Notes that take two temple cleansings and treat the Sermon on the Mount and the Sermon on the "
         "Plain as one discourse."),
    cite("carson_john", "Commentary", "D. A. Carson", "The Gospel according to John", "1991",
         "Exegesis of John's feasts, the two cleansings, the day of the Last Supper and the hour of the "
         "trial.", "Pillar commentary series"),
    cite("carson_matthew", "Commentary", "D. A. Carson", "Matthew", "1984",
         "Matthew's arrangement by theme, the setting of the Sermon, and the Jericho and fig-tree accounts.",
         "The Expositor's Bible Commentary, volume 8"),
    cite("morris_john", "Commentary", "Leon Morris", "The Gospel according to John", "1995",
         "A defense of two temple cleansings and of the early meeting with the first disciples.",
         "revised edition, NICNT"),
    cite("kostenberger_john", "Commentary", "Andreas J. Köstenberger", "John", "2004",
         "The chronology of John's Passovers, and a reading of John 18:28 that agrees with the Synoptic date "
         "of the supper.", "Baker Exegetical Commentary"),
    cite("blomberg_reliability", "Commentary", "Craig L. Blomberg", "The Historical Reliability of the Gospels",
         "2007",
         "Ancient writers often arranged by topic and compressed events, and those habits explain most "
         "differences in order and detail.", "2nd edition"),
    cite("poythress", "Commentary", "Vern S. Poythress",
         "Inerrancy and the Gospels: A God-Centered Approach to the Challenges of Harmonization", "2012",
         "A Reformed account of harmonization, worked out first on the centurion's servant."),
    cite("sproul_john", "Commentary", "R. C. Sproul", "John", "2009",
         "Reformed exposition of the signs and discourses of John, including the Bread of Life.",
         "St. Andrew's Expositional Commentary"),
    cite("calvin_harmony", "Commentary", "John Calvin",
         "Commentary on a Harmony of the Evangelists, Matthew, Mark, and Luke", "1555",
         "The Evangelists did not always keep the order of time. Calvin reads the Sermon as one discourse "
         "and counts Luke's eight days from both ends."),
    cite("augustine_harmony", "Commentary", "Augustine of Hippo",
         "The Harmony of the Gospels (De consensu evangelistarum)", "c. AD 400",
         "The earliest full treatment of the differences, including the centurion's messengers and the two "
         "settings of the Sermon."),
    cite("bock_luke", "Commentary", "Darrell L. Bock", "Luke", "1994-1996",
         "The structure of Luke's journey section and the placing of the Nazareth sermon.",
         "Baker Exegetical Commentary, 2 volumes"),
    cite("lane_mark", "Commentary", "William L. Lane", "The Gospel according to Mark", "1974",
         "The route through Tyre, Sidon and the Decapolis as a withdrawal from the territory of Herod "
         "Antipas.", "NICNT"),
    cite("archer", "Commentary", "Gleason L. Archer", "Encyclopedia of Bible Difficulties", "1982",
         "Proposed harmonies for the blind men of Jericho and the demoniacs of the east shore."),
    cite("wenham_easter", "Commentary", "John Wenham",
         "Easter Enigma: Are the Resurrection Accounts in Conflict?", "1984",
         "A reconstruction of the resurrection morning that fits the four accounts into one sequence."),
    cite("heiser_unseen", "Commentary", "Michael S. Heiser",
         "The Unseen Realm: Recovering the Supernatural Worldview of the Bible", "2015",
         "Caesarea Philippi and Hermon lay in ancient Bashan, a region tied in Jewish thought to the powers "
         "of darkness, which sharpens the words about the gates of Hades."),
    cite("mackie_bibleproject", "Commentary", "Tim Mackie and Jon Collins",
         "Overview: Luke 1-9 and Overview: Luke 10-24", "2016",
         "Luke shapes the central chapters of his Gospel as one long journey to Jerusalem.", "BibleProject"),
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
