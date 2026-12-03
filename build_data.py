"""Build the verified dataset.

    uv run build_data.py

Reads the journey from `source/`, computes every figure with Pandas, lays the
same figures out as a spreadsheet workbook, runs that workbook in HyperFormula
(Node), and compares the two engines cell for cell. Writes `ministry_data.json`
and `verification_report.json`, and exits non-zero if any assertion fails.

Parity is exact, and it is exact by construction:
  * every compared figure is the result of a ROUND, computed with the same
    operations in the same order in both engines;
  * the one transcendental step (Haversine) is rounded to a hundredth of a mile
    before anything else touches it;
  * sums are rounded to the same decimals as their addends, so the order of
    addition cannot move a result across a rounding boundary.
"""

from __future__ import annotations

import hashlib
import json
import math
import platform
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pydantic
from pydantic import BaseModel, ValidationError

import schema
from source.notes import ASSUMPTIONS, CALIBRATION, CITATIONS, DIFFERENCES, FESTIVALS, METHOD
from source.places import PLACES
from source.stops import PHASES, STOPS
from source.tribes import TERRITORIES
from voice import lint

ROOT = Path(__file__).parent
BUILD = ROOT / "build"
GOSPELS = schema.GOSPELS
CULTURES = ("Jewish", "Samaritan", "Gentile", "Mixed")
PAIRS = [(a, b) for i, a in enumerate(GOSPELS) for b in GOSPELS[i + 1:]]
ENGINE_CITATION = "hyperformula"  # the page cites the engine beside every formula it shows

KPIS = [  # id, label, unit, decimals, every assumption it rests on (the page derives the same list), one plain line
    ("walk_miles", "Miles walked", "mi", 0, ["earth_radius_mi", "wind_valley", "wind_hill", "wind_steep"],
     "Route miles on foot, summed over every walking leg. It is a floor: only the moves the Gospels narrate "
     "or imply are counted."),
    ("boat_miles", "Miles sailed", "mi", 0, ["earth_radius_mi", "wind_lake"],
     "Route miles by boat on the Sea of Galilee, summed over every crossing."),
    ("total_hours", "Hours in motion", "h", 0,
     ["walk_mph", "climb_ft_per_hour", "boat_mph", "earth_radius_mi", "wind_lake", "wind_valley", "wind_hill", "wind_steep"],
     "Hours on the move at the paces set here. Rests, nights and Sabbaths are left out."),
    ("festival_trips", "Festival trips", "", 0, [],
     "Feasts he kept in Jerusalem. He spent the Passover of John 6:4 in Galilee, so it is left out."),
    ("total_miles", "Miles in all", "mi", 0, ["earth_radius_mi", "wind_lake", "wind_valley", "wind_hill", "wind_steep"],
     "Walking miles plus boat miles."),
    ("travel_days", "Days on the road", "days", 1,
     ["walk_mph", "climb_ft_per_hour", "boat_mph", "earth_radius_mi", "wind_lake", "wind_valley", "wind_hill", "wind_steep", "day_hours"],
     "Total hours divided by an eight-hour day on the road."),
    ("gain_ft", "Feet climbed", "ft", 0, [],
     "Net climb between waypoints, summed over every leg. Naismith's rule turns it into added hours."),
    ("stops", "Stops", "", 0, [], "Stops on the map, in the order he made them."),
    ("places_visited", "Places", "", 0, [], "Distinct places among the stops."),
]

LABELS = {  # plain names for the workbook columns and total rows, shown in the formula inspector
    "Assumptions": {"key": "Assumption", "value": "Value", "unit": "Unit", "label": "Meaning"},
    "Places": {"id": "Place", "name": "Name", "lat": "Latitude", "lon": "Longitude", "elevation_ft": "Elevation (ft)",
               "culture": "Culture", "region": "Region", "stops_here": "Stops here", "visited": "Visited"},
    "Segments": {"leg_id": "Leg", "seq": "Link", "from_place": "From", "to_place": "To", "lat1": "From latitude",
                 "lon1": "From longitude", "lat2": "To latitude", "lon2": "To longitude", "elev1": "From elevation (ft)",
                 "elev2": "To elevation (ft)", "straight_miles": "Straight-line miles", "road": "Road class",
                 "factor": "Winding factor", "route_miles": "Route miles", "gain_ft": "Climb (ft)",
                 "loss_ft": "Descent (ft)"},
    "Legs": {"leg_id": "Leg", "from_stop": "From stop", "to_stop": "To stop", "phase": "Phase", "mode": "Mode",
             "from_place": "From place", "to_place": "To place", "lat1": "From latitude", "lon1": "From longitude",
             "lat2": "To latitude", "lon2": "To longitude", "straight_miles": "Straight-line miles",
             "path_miles": "Waypoint path miles", "route_miles": "Route miles", "gain_ft": "Climb (ft)",
             "loss_ft": "Descent (ft)", "hours": "Hours", "cum_miles": "Miles so far", "cum_hours": "Hours so far",
             "cum_walk_miles": "Walking miles so far", "cum_boat_miles": "Boat miles so far"},
    "Stops": {"stop_id": "Stop", "seq": "Order", "place_id": "Place", "phase": "Phase", "culture": "Culture",
              "region": "Region", "matthew": "In Matthew", "mark": "In Mark", "luke": "In Luke", "john": "In John",
              "gospel_count": "Gospels that record it"},
    "Festivals": {"id": "Festival", "name": "Name", "went": "Went to Jerusalem", "stop_id": "Stop", "year": "Year"},
    "PhaseTotals": {"phase": "Phase", "walk_miles": "Miles walked", "boat_miles": "Miles sailed",
                    "miles": "Miles in all", "walk_hours": "Hours walking", "boat_hours": "Hours sailing",
                    "hours": "Hours in all", "stops": "Stops", "legs": "Legs"},
    "Calibration": {"id": "Check", "from_place": "From", "to_place": "To", "road": "Road class", "stadia": "Stadia",
                    "lat1": "From latitude", "lon1": "From longitude", "lat2": "To latitude", "lon2": "To longitude",
                    "straight_miles": "Straight-line miles", "factor": "Winding factor", "model_miles": "Model miles",
                    "attested_miles": "Ancient miles", "diff_pct": "Difference (%)"},
    "Totals": {
        "walk_miles": "Miles walked", "boat_miles": "Miles sailed", "total_miles": "Miles in all",
        "walk_hours": "Hours walking", "boat_hours": "Hours sailing", "total_hours": "Hours in motion",
        "travel_days": "Days on the road", "festival_trips": "Festival trips", "festivals_named": "Feasts named",
        "stops": "Stops", "legs": "Legs", "walk_legs": "Walking legs", "boat_legs": "Boat legs",
        "places_visited": "Places", "gain_ft": "Feet climbed", "loss_ft": "Feet descended",
        "straight_miles": "Straight-line miles", "jewish_stops": "Stops on Jewish ground",
        "samaritan_stops": "Stops on Samaritan ground", "gentile_stops": "Stops on Gentile ground",
        "mixed_stops": "Stops on mixed ground", "jewish_pct": "Jewish share (%)",
        "samaritan_pct": "Samaritan share (%)", "gentile_pct": "Gentile share (%)", "mixed_pct": "Mixed share (%)",
        "matthew_stops": "Stops in Matthew", "mark_stops": "Stops in Mark", "luke_stops": "Stops in Luke",
        "john_stops": "Stops in John", "only_matthew": "Only in Matthew", "only_mark": "Only in Mark",
        "only_luke": "Only in Luke", "only_john": "Only in John", "one_gospel": "In one Gospel",
        "two_gospels": "In two Gospels", "three_gospels": "In three Gospels", "all_four": "In all four Gospels",
        "matthew_mark": "In Matthew and Mark", "matthew_luke": "In Matthew and Luke",
        "matthew_john": "In Matthew and John", "mark_luke": "In Mark and Luke", "mark_john": "In Mark and John",
        "luke_john": "In Luke and John",
    },
}


# --- Arithmetic that mirrors the spreadsheet engine ---------------------------

def xl_round(value: float, places: int) -> float:
    """ROUND as HyperFormula computes it: Math.round(x * 10^p) / 10^p, away from zero at a half."""
    scale = 10 ** places

    def js_round(x: float) -> int:
        floor = math.floor(x)
        return floor + 1 if x - floor >= 0.5 else floor

    return -js_round(-value * scale) / scale if value < 0 else js_round(value * scale) / scale


def rounded(series: pd.Series, places: int) -> pd.Series:
    return series.map(lambda value: xl_round(float(value), places))


def haversine(lat1, lon1, lat2, lon2, radius: float):
    inner = (np.sin(np.radians(lat2 - lat1) / 2) ** 2
             + np.cos(np.radians(lat1)) * np.cos(np.radians(lat2)) * np.sin(np.radians(lon2 - lon1) / 2) ** 2)
    return 2 * radius * np.arcsin(np.sqrt(inner))


HAVERSINE = ("2*{r}*ASIN(SQRT(SIN(RADIANS({lat2}-{lat1})/2)^2"
             "+COS(RADIANS({lat1}))*COS(RADIANS({lat2}))*SIN(RADIANS({lon2}-{lon1})/2)^2))")


def leg_hours(legs: pd.DataFrame, walk_mph: float, boat_mph: float, climb: float) -> pd.Series:
    on_foot = legs["route_miles"] / walk_mph + legs["gain_ft"] / climb
    by_boat = legs["route_miles"] / boat_mph
    return rounded(on_foot.where(legs["mode"] == "Walking", by_boat), 2)


# --- A workbook: cells are literals or formulas with the value Pandas expects ---

class F:
    def __init__(self, formula: str, expected):
        self.formula, self.expected = formula, plain(expected)


def plain(value):
    """numpy scalars to plain Python, so JSON and comparisons stay simple."""
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    return value


def letters(index: int) -> str:
    text = ""
    index += 1
    while index:
        index, remainder = divmod(index - 1, 26)
        text = chr(65 + remainder) + text
    return text


class Sheet:
    def __init__(self, name: str, columns: list[str], count: int):
        self.name, self.columns, self.count, self.rows = name, columns, count, []

    def col(self, key: str) -> str:
        return letters(self.columns.index(key))

    def rng(self, key: str, local: bool = False) -> str:
        """The whole data column, anchored: Legs!$N$2:$N$60."""
        c = self.col(key)
        return f"{'' if local else self.name + '!'}${c}$2:${c}${self.count + 1}"

    def block(self, first: str, last: str) -> str:
        return f"{self.name}!${self.col(first)}$2:${self.col(last)}${self.count + 1}"

    def add(self, **cells) -> int:
        assert set(cells) == set(self.columns), set(cells) ^ set(self.columns)
        self.rows.append([cells[key] for key in self.columns])
        return len(self.rows) + 1

    def grid(self) -> list[list]:
        body = [[c.formula if isinstance(c, F) else plain(c) for c in row] for row in self.rows]
        return [self.columns] + body

    def checks(self) -> list[tuple[str, str, object]]:
        return [(self.name, f"{letters(c)}{r}", cell.expected)
                for r, row in enumerate(self.rows, start=2) for c, cell in enumerate(row) if isinstance(cell, F)]


# --- Step 1: expand the source into stops, legs and links ----------------------

def expand():
    stops, legs, links = [], [], []
    for position, raw in enumerate(STOPS, start=1):
        stop = dict(raw)
        leg = stop.pop("leg")
        stop.update(id=f"s{position:02d}", seq=position,
                    coverage={g: any(g in event["refs"] for event in stop["events"]) for g in GOSPELS})
        stops.append(stop)
        if not leg:
            continue
        origin = stops[-2]
        leg_id = f"l{len(legs) + 1:02d}"
        legs.append(dict(id=leg_id, seq=len(legs) + 1, phase_id=stop["phase_id"], from_stop_id=origin["id"],
                         to_stop_id=stop["id"], mode=leg["mode"], basis=leg["basis"], note=leg["note"],
                         from_place_id=origin["place_id"], to_place_id=stop["place_id"]))
        chain = [origin["place_id"]] + [place for place, _ in leg["route"]]
        for seq, (start, (end, road)) in enumerate(zip(chain, leg["route"]), start=1):
            links.append(dict(leg_id=leg_id, seq=seq, from_place_id=start, to_place_id=end, road=road))
    return stops, legs, links


# --- Step 2: Pandas --------------------------------------------------------------

def compute(stops, legs, links, value):
    """Every figure in the dataset, computed with Pandas. `value` maps assumption id to number."""
    place = pd.DataFrame(PLACES).set_index("id")
    radius = value["earth_radius_mi"]

    seg = pd.DataFrame(links)
    for side, key in (("1", "from_place_id"), ("2", "to_place_id")):
        seg[f"lat{side}"] = seg[key].map(place["lat"])
        seg[f"lon{side}"] = seg[key].map(place["lon"])
        seg[f"elev{side}"] = seg[key].map(place["elevation_ft"])
    seg["factor"] = seg["road"].map(lambda road: value[f"wind_{road}"])
    seg["straight_miles"] = rounded(haversine(seg.lat1, seg.lon1, seg.lat2, seg.lon2, radius), 2)
    seg["route_miles"] = rounded(seg["straight_miles"] * seg["factor"], 1)
    seg["gain_ft"] = (seg["elev2"] - seg["elev1"]).clip(lower=0)
    seg["loss_ft"] = (seg["elev1"] - seg["elev2"]).clip(lower=0)

    leg = pd.DataFrame(legs)
    for side, key in (("1", "from_place_id"), ("2", "to_place_id")):
        leg[f"lat{side}"] = leg[key].map(place["lat"])
        leg[f"lon{side}"] = leg[key].map(place["lon"])
    by_leg = seg.groupby("leg_id", sort=False)
    leg["straight_miles"] = rounded(haversine(leg.lat1, leg.lon1, leg.lat2, leg.lon2, radius), 1)
    leg["path_miles"] = rounded(leg["id"].map(by_leg["straight_miles"].sum()), 2)
    leg["route_miles"] = rounded(leg["id"].map(by_leg["route_miles"].sum()), 1)
    leg["gain_ft"] = leg["id"].map(by_leg["gain_ft"].sum())
    leg["loss_ft"] = leg["id"].map(by_leg["loss_ft"].sum())
    leg["hours"] = leg_hours(leg, value["walk_mph"], value["boat_mph"], value["climb_ft_per_hour"])
    walking = leg["mode"] == "Walking"
    leg["cum_miles"] = rounded(leg["route_miles"].cumsum(), 1)
    leg["cum_hours"] = rounded(leg["hours"].cumsum(), 2)
    leg["cum_walk_miles"] = rounded(leg["route_miles"].where(walking, 0.0).cumsum(), 1)
    leg["cum_boat_miles"] = rounded(leg["route_miles"].where(~walking, 0.0).cumsum(), 1)

    stop = pd.DataFrame([dict(id=s["id"], seq=s["seq"], place_id=s["place_id"], phase_id=s["phase_id"],
                              **{g: int(s["coverage"][g]) for g in GOSPELS}) for s in stops])
    stop["culture"] = stop["place_id"].map(place["culture"])
    stop["region"] = stop["place_id"].map(place["region"])
    stop["gospel_count"] = stop[list(GOSPELS)].sum(axis=1)

    place = place.copy()
    place["stops_here"] = stop["place_id"].value_counts().reindex(place.index, fill_value=0)
    place["visited"] = (place["stops_here"] > 0).astype(int)

    festival = pd.DataFrame([dict(id=f["id"], name=f["name"], went=int(f["went_to_jerusalem"]),
                                  stop_id=next((s["id"] for s in stops if s["festival_id"] == f["id"]), None),
                                  year=f["year"]) for f in FESTIVALS])

    def miles(mask):
        return xl_round(float(leg.loc[mask, "route_miles"].sum()), 1)

    def hours(mask):
        return xl_round(float(leg.loc[mask, "hours"].sum()), 2)

    t = {"walk_miles": miles(walking), "boat_miles": miles(~walking)}
    t["total_miles"] = xl_round(t["walk_miles"] + t["boat_miles"], 1)
    t["walk_hours"], t["boat_hours"] = hours(walking), hours(~walking)
    t["total_hours"] = xl_round(t["walk_hours"] + t["boat_hours"], 2)
    t["travel_days"] = xl_round(t["total_hours"] / value["day_hours"], 1)
    t["festival_trips"] = int(festival["went"].sum())
    t["festivals_named"] = len(festival)
    t["stops"], t["legs"] = len(stop), len(leg)
    t["walk_legs"], t["boat_legs"] = int(walking.sum()), int((~walking).sum())
    t["places_visited"] = int(place["visited"].sum())
    t["gain_ft"], t["loss_ft"] = int(leg["gain_ft"].sum()), int(leg["loss_ft"].sum())
    t["straight_miles"] = xl_round(float(leg["straight_miles"].sum()), 1)
    for culture in CULTURES:
        t[f"{culture.lower()}_stops"] = int((stop["culture"] == culture).sum())
    for culture in CULTURES:
        t[f"{culture.lower()}_pct"] = xl_round(t[f"{culture.lower()}_stops"] / t["stops"] * 100, 1)
    for g in GOSPELS:
        t[f"{g}_stops"] = int(stop[g].sum())
    for g in GOSPELS:
        t[f"only_{g}"] = int(((stop[g] == 1) & (stop["gospel_count"] == 1)).sum())
    for word, n in (("one_gospel", 1), ("two_gospels", 2), ("three_gospels", 3), ("all_four", 4)):
        t[word] = int((stop["gospel_count"] == n).sum())
    for a, b in PAIRS:
        t[f"{a}_{b}"] = int(((stop[a] == 1) & (stop[b] == 1)).sum())

    phase_rows = []
    for phase in PHASES:
        here = leg["phase_id"] == phase["id"]
        row = dict(phase=phase["id"], walk_miles=miles(here & walking), boat_miles=miles(here & ~walking),
                   walk_hours=hours(here & walking), boat_hours=hours(here & ~walking),
                   stops=int((stop["phase_id"] == phase["id"]).sum()), legs=int(here.sum()))
        row["miles"] = xl_round(row["walk_miles"] + row["boat_miles"], 1)
        row["hours"] = xl_round(row["walk_hours"] + row["boat_hours"], 2)
        phase_rows.append(row)

    cal = pd.DataFrame(CALIBRATION)
    for side, key in (("1", "from_place_id"), ("2", "to_place_id")):
        cal[f"lat{side}"] = cal[key].map(place["lat"])
        cal[f"lon{side}"] = cal[key].map(place["lon"])
    cal["factor"] = cal["road"].map(lambda road: value[f"wind_{road}"])
    cal["straight_miles"] = rounded(haversine(cal.lat1, cal.lon1, cal.lat2, cal.lon2, radius), 2)
    cal["model_miles"] = rounded(cal["straight_miles"] * cal["factor"], 2)
    cal["attested_miles"] = rounded(cal["stadia"] * value["stadion_mi"], 2)
    cal["diff_pct"] = rounded((cal["model_miles"] - cal["attested_miles"]) / cal["attested_miles"] * 100, 1)

    return dict(place=place, seg=seg, leg=leg, stop=stop, festival=festival, totals=t,
                phases=pd.DataFrame(phase_rows), cal=cal)


def sweep(leg: pd.DataFrame, value: dict, key: str, values: list[float]) -> dict:
    """Recompute hours across a range of one speed. The page's slider must reproduce this grid."""
    walking = leg["mode"] == "Walking"
    out = dict(values=values, leg_hours=[], walk_hours=[], boat_hours=[], total_hours=[], travel_days=[])
    for v in values:
        speeds = {**value, key: v}
        h = leg_hours(leg, speeds["walk_mph"], speeds["boat_mph"], speeds["climb_ft_per_hour"])
        walk, boat = xl_round(float(h[walking].sum()), 2), xl_round(float(h[~walking].sum()), 2)
        total = xl_round(walk + boat, 2)
        out["leg_hours"].append(h.tolist())
        out["walk_hours"].append(walk)
        out["boat_hours"].append(boat)
        out["total_hours"].append(total)
        out["travel_days"].append(xl_round(total / value["day_hours"], 1))
    return out


# --- Step 3: the same figures as a spreadsheet ---------------------------------

def workbook(d, value):
    place, seg, leg, stop, festival, cal = d["place"], d["seg"], d["leg"], d["stop"], d["festival"], d["cal"]
    A = Sheet("Assumptions", ["key", "value", "unit", "label"], len(ASSUMPTIONS))
    P = Sheet("Places", ["id", "name", "lat", "lon", "elevation_ft", "culture", "region", "stops_here", "visited"],
              len(place))
    S = Sheet("Segments", ["leg_id", "seq", "from_place", "to_place", "lat1", "lon1", "lat2", "lon2", "elev1",
                           "elev2", "straight_miles", "road", "factor", "route_miles", "gain_ft", "loss_ft"],
              len(seg))
    L = Sheet("Legs", ["leg_id", "from_stop", "to_stop", "phase", "mode", "from_place", "to_place", "lat1", "lon1",
                       "lat2", "lon2", "straight_miles", "path_miles", "route_miles", "gain_ft", "loss_ft", "hours",
                       "cum_miles", "cum_hours", "cum_walk_miles", "cum_boat_miles"], len(leg))
    T = Sheet("Stops", ["stop_id", "seq", "place_id", "phase", "culture", "region", *GOSPELS, "gospel_count"],
              len(stop))
    V = Sheet("Festivals", ["id", "name", "went", "stop_id", "year"], len(festival))
    C = Sheet("Calibration", ["id", "from_place", "to_place", "road", "stadia", "lat1", "lon1", "lat2", "lon2",
                              "straight_miles", "factor", "model_miles", "attested_miles", "diff_pct"], len(cal))
    totals = d["totals"]
    K = Sheet("Totals", ["key", "value"], len(totals))
    H = Sheet("PhaseTotals", ["phase", "walk_miles", "boat_miles", "miles", "walk_hours", "boat_hours", "hours",
                              "stops", "legs"], len(PHASES))

    for a in ASSUMPTIONS:
        A.add(key=a["id"], value=a["value"], unit=a["unit"], label=a["label"])
    cell = {a["id"]: f"Assumptions!$B${row}" for row, a in enumerate(ASSUMPTIONS, start=2)}
    places_block = P.block("id", "region")
    wind = lambda ref: f'=VLOOKUP("wind_"&{ref},{A.block("key", "value")},2,FALSE())'  # noqa: E731
    lookup = lambda ref, column: f"=VLOOKUP({ref},{places_block},{P.columns.index(column) + 1},FALSE())"  # noqa: E731

    for row, (pid, p) in enumerate(place.iterrows(), start=2):
        P.add(id=pid, name=p["name"], lat=p["lat"], lon=p["lon"], elevation_ft=p["elevation_ft"],
              culture=p["culture"], region=p["region"],
              stops_here=F(f"=COUNTIF({T.rng('place_id')},A{row})", p["stops_here"]),
              visited=F(f"=IF(H{row}>0,1,0)", p["visited"]))

    for row, s in enumerate(seg.itertuples(), start=2):
        hav = HAVERSINE.format(r=cell["earth_radius_mi"], lat1=f"E{row}", lon1=f"F{row}", lat2=f"G{row}",
                               lon2=f"H{row}")
        S.add(leg_id=s.leg_id, seq=s.seq, from_place=s.from_place_id, to_place=s.to_place_id,
              lat1=F(lookup(f"C{row}", "lat"), s.lat1), lon1=F(lookup(f"C{row}", "lon"), s.lon1),
              lat2=F(lookup(f"D{row}", "lat"), s.lat2), lon2=F(lookup(f"D{row}", "lon"), s.lon2),
              elev1=F(lookup(f"C{row}", "elevation_ft"), s.elev1),
              elev2=F(lookup(f"D{row}", "elevation_ft"), s.elev2),
              straight_miles=F(f"=ROUND({hav},2)", s.straight_miles), road=s.road,
              factor=F(wind(f"L{row}"), s.factor),
              route_miles=F(f"=ROUND(K{row}*M{row},1)", s.route_miles),
              gain_ft=F(f"=MAX(J{row}-I{row},0)", s.gain_ft), loss_ft=F(f"=MAX(I{row}-J{row},0)", s.loss_ft))

    stop_block = T.block("stop_id", "place_id")
    seg_legs = S.rng("leg_id")
    for row, g in enumerate(leg.itertuples(), start=2):
        hav = HAVERSINE.format(r=cell["earth_radius_mi"], lat1=f"H{row}", lon1=f"I{row}", lat2=f"J{row}",
                               lon2=f"K{row}")
        hours = (f'=IF(E{row}="Boat",ROUND(N{row}/{cell["boat_mph"]},2),'
                 f'ROUND(N{row}/{cell["walk_mph"]}+O{row}/{cell["climb_ft_per_hour"]},2))')
        L.add(leg_id=g.id, from_stop=g.from_stop_id, to_stop=g.to_stop_id, phase=g.phase_id, mode=g.mode,
              from_place=F(f"=VLOOKUP(B{row},{stop_block},3,FALSE())", g.from_place_id),
              to_place=F(f"=VLOOKUP(C{row},{stop_block},3,FALSE())", g.to_place_id),
              lat1=F(lookup(f"F{row}", "lat"), g.lat1), lon1=F(lookup(f"F{row}", "lon"), g.lon1),
              lat2=F(lookup(f"G{row}", "lat"), g.lat2), lon2=F(lookup(f"G{row}", "lon"), g.lon2),
              straight_miles=F(f"=ROUND({hav},1)", g.straight_miles),
              path_miles=F(f"=ROUND(SUMIF({seg_legs},A{row},{S.rng('straight_miles')}),2)", g.path_miles),
              route_miles=F(f"=ROUND(SUMIF({seg_legs},A{row},{S.rng('route_miles')}),1)", g.route_miles),
              gain_ft=F(f"=SUMIF({seg_legs},A{row},{S.rng('gain_ft')})", g.gain_ft),
              loss_ft=F(f"=SUMIF({seg_legs},A{row},{S.rng('loss_ft')})", g.loss_ft),
              hours=F(hours, g.hours),
              cum_miles=F(f"=ROUND(SUM($N$2:N{row}),1)", g.cum_miles),
              cum_hours=F(f"=ROUND(SUM($Q$2:Q{row}),2)", g.cum_hours),
              cum_walk_miles=F(f'=ROUND(SUMIF($E$2:E{row},"Walking",$N$2:N{row}),1)', g.cum_walk_miles),
              cum_boat_miles=F(f'=ROUND(SUMIF($E$2:E{row},"Boat",$N$2:N{row}),1)', g.cum_boat_miles))

    for row, s in enumerate(stop.itertuples(), start=2):
        T.add(stop_id=s.id, seq=s.seq, place_id=s.place_id, phase=s.phase_id,
              culture=F(lookup(f"C{row}", "culture"), s.culture), region=F(lookup(f"C{row}", "region"), s.region),
              matthew=s.matthew, mark=s.mark, luke=s.luke, john=s.john,
              gospel_count=F(f"=SUM(G{row}:J{row})", s.gospel_count))

    for f in festival.itertuples():
        V.add(id=f.id, name=f.name, went=f.went, stop_id=f.stop_id or "", year=f.year)

    for row, c in enumerate(cal.itertuples(), start=2):
        hav = HAVERSINE.format(r=cell["earth_radius_mi"], lat1=f"F{row}", lon1=f"G{row}", lat2=f"H{row}",
                               lon2=f"I{row}")
        C.add(id=c.id, from_place=c.from_place_id, to_place=c.to_place_id, road=c.road, stadia=c.stadia,
              lat1=F(lookup(f"B{row}", "lat"), c.lat1), lon1=F(lookup(f"B{row}", "lon"), c.lon1),
              lat2=F(lookup(f"C{row}", "lat"), c.lat2), lon2=F(lookup(f"C{row}", "lon"), c.lon2),
              straight_miles=F(f"=ROUND({hav},2)", c.straight_miles), factor=F(wind(f"D{row}"), c.factor),
              model_miles=F(f"=ROUND(J{row}*K{row},2)", c.model_miles),
              attested_miles=F(f"=ROUND(E{row}*{cell['stadion_mi']},2)", c.attested_miles),
              diff_pct=F(f"=ROUND((L{row}-M{row})/M{row}*100,1)", c.diff_pct))

    mode, route, hrs = L.rng("mode"), L.rng("route_miles"), L.rng("hours")
    at = {key: f"B{row}" for row, key in enumerate(totals, start=2)}  # where each total lives
    formula = {
        "walk_miles": f'=ROUND(SUMIF({mode},"Walking",{route}),1)',
        "boat_miles": f'=ROUND(SUMIF({mode},"Boat",{route}),1)',
        "total_miles": f"=ROUND({at['walk_miles']}+{at['boat_miles']},1)",
        "walk_hours": f'=ROUND(SUMIF({mode},"Walking",{hrs}),2)',
        "boat_hours": f'=ROUND(SUMIF({mode},"Boat",{hrs}),2)',
        "total_hours": f"=ROUND({at['walk_hours']}+{at['boat_hours']},2)",
        "travel_days": f"=ROUND({at['total_hours']}/{cell['day_hours']},1)",
        "festival_trips": f"=COUNTIF({V.rng('went')},1)",
        "festivals_named": f"=COUNTA({V.rng('id')})",
        "stops": f"=COUNTA({T.rng('stop_id')})",
        "legs": f"=COUNTA({L.rng('leg_id')})",
        "walk_legs": f'=COUNTIF({mode},"Walking")',
        "boat_legs": f'=COUNTIF({mode},"Boat")',
        "places_visited": f"=SUM({P.rng('visited')})",
        "gain_ft": f"=SUM({L.rng('gain_ft')})",
        "loss_ft": f"=SUM({L.rng('loss_ft')})",
        "straight_miles": f"=ROUND(SUM({L.rng('straight_miles')}),1)",
    }
    for culture in CULTURES:
        formula[f"{culture.lower()}_stops"] = f'=COUNTIF({T.rng("culture")},"{culture}")'
        formula[f"{culture.lower()}_pct"] = f"=ROUND({at[culture.lower() + '_stops']}/{at['stops']}*100,1)"
    for g in GOSPELS:
        formula[f"{g}_stops"] = f"=SUM({T.rng(g)})"
        formula[f"only_{g}"] = f"=COUNTIFS({T.rng(g)},1,{T.rng('gospel_count')},1)"
    for word, n in (("one_gospel", 1), ("two_gospels", 2), ("three_gospels", 3), ("all_four", 4)):
        formula[word] = f"=COUNTIF({T.rng('gospel_count')},{n})"
    for a, b in PAIRS:
        formula[f"{a}_{b}"] = f"=COUNTIFS({T.rng(a)},1,{T.rng(b)},1)"
    for key, expected in totals.items():
        K.add(key=key, value=F(formula[key], expected))

    phase_col = L.rng("phase")
    for row, p in enumerate(d["phases"].itertuples(), start=2):
        H.add(phase=p.phase,
              walk_miles=F(f'=ROUND(SUMIFS({route},{phase_col},A{row},{mode},"Walking"),1)', p.walk_miles),
              boat_miles=F(f'=ROUND(SUMIFS({route},{phase_col},A{row},{mode},"Boat"),1)', p.boat_miles),
              miles=F(f"=ROUND(B{row}+C{row},1)", p.miles),
              walk_hours=F(f'=ROUND(SUMIFS({hrs},{phase_col},A{row},{mode},"Walking"),2)', p.walk_hours),
              boat_hours=F(f'=ROUND(SUMIFS({hrs},{phase_col},A{row},{mode},"Boat"),2)', p.boat_hours),
              hours=F(f"=ROUND(E{row}+F{row},2)", p.hours),
              stops=F(f"=COUNTIF({T.rng('phase')},A{row})", p.stops),
              legs=F(f"=COUNTIF({phase_col},A{row})", p.legs))

    sheets = [A, P, S, L, T, V, K, H, C]
    names = {a["id"]: f"Assumptions!B{row}" for row, a in enumerate(ASSUMPTIONS, start=2)}
    names.update({key: f"Totals!{ref}" for key, ref in at.items()})
    return dict(
        sheets={s.name: s.grid() for s in sheets},
        checks=[check for s in sheets for check in s.checks()],
        names=names,
        columns={s.name: {key: s.col(key) for key in s.columns} for s in sheets},
        labels=LABELS,
    )


def run_hyperformula(book, sweeps):
    BUILD.mkdir(exist_ok=True)
    (BUILD / "workbook.json").write_text(json.dumps(dict(sheets=book["sheets"], sweeps=sweeps)))
    done = subprocess.run(["node", "verify_hf.mjs", "build/workbook.json", "build/hf_values.json"], cwd=ROOT,
                          capture_output=True, text=True)
    if done.returncode:
        sys.exit(f"HyperFormula run failed:\n{done.stdout}{done.stderr}")
    return json.loads((BUILD / "hf_values.json").read_text())


def cell_value(grid, address: str):
    column = "".join(ch for ch in address if ch.isalpha())
    index = 0
    for ch in column:
        index = index * 26 + ord(ch) - 64
    row = int(address[len(column):])
    line = grid[row - 1] if row - 1 < len(grid) else []
    return line[index - 1] if index - 1 < len(line) else None


def same(a, b) -> bool:
    numeric = (int, float)
    if isinstance(a, numeric) and isinstance(b, numeric) and not isinstance(a, bool) and not isinstance(b, bool):
        return float(a) == float(b)
    return a == b


# --- Step 4: assemble, validate, verify, write ---------------------------------

def inside(lat: float, lon: float, ring: list) -> bool:
    """Ray casting: does the point fall inside the ring of (lat, lon) corners?"""
    hit = False
    for (a_lat, a_lon), (b_lat, b_lon) in zip(ring, ring[1:] + ring[:1]):
        if (a_lat > lat) != (b_lat > lat) and lon < a_lon + (lat - a_lat) * (b_lon - a_lon) / (b_lat - a_lat):
            hit = not hit
    return hit


def tribe_of(lat: float, lon: float):
    """The tribal share a site lies in, or None. A hole (Simeon inside Judah) belongs to the tribe that fills it."""
    for t in TERRITORIES:
        if t["kind"] == "Tribe" and any(inside(lat, lon, r) for r in t["rings"]) and \
                not any(inside(lat, lon, r) for r in t["holes"]):
            return t["id"]
    return None


def assemble(stops, legs, d, book):
    seg, leg, cal = d["seg"], d["leg"], d["cal"]
    visited = d["place"]["visited"]
    places = [dict(p, visited=bool(visited[p["id"]]), tribe_id=tribe_of(p["lat"], p["lon"])) for p in PLACES]
    out_legs = []
    seg_rows = {key: row for row, key in enumerate(zip(seg["leg_id"], seg["seq"]), start=2)}
    for row, (raw, g) in enumerate(zip(legs, leg.itertuples()), start=2):
        segments = [dict(seq=int(s.seq), from_place_id=s.from_place_id, to_place_id=s.to_place_id, road=s.road,
                         straight_miles=s.straight_miles, factor=s.factor, route_miles=s.route_miles,
                         gain_ft=int(s.gain_ft), loss_ft=int(s.loss_ft), row=seg_rows[(s.leg_id, s.seq)])
                    for s in seg[seg["leg_id"] == raw["id"]].itertuples()]
        out_legs.append(dict(
            id=raw["id"], seq=raw["seq"], phase_id=raw["phase_id"], from_stop_id=raw["from_stop_id"],
            to_stop_id=raw["to_stop_id"], mode=raw["mode"], basis=raw["basis"], note=raw["note"], segments=segments,
            straight_miles=g.straight_miles, path_miles=g.path_miles, route_miles=g.route_miles,
            gain_ft=int(g.gain_ft), loss_ft=int(g.loss_ft), hours=g.hours, cum_miles=g.cum_miles,
            cum_hours=g.cum_hours, cum_walk_miles=g.cum_walk_miles, cum_boat_miles=g.cum_boat_miles, row=row))
    festivals = [dict(f, stop_id=next((s["id"] for s in stops if s["festival_id"] == f["id"]), None))
                 for f in FESTIVALS]
    differences = [dict(x, stop_ids=[s["id"] for s in stops if x["id"] in s["difference_ids"]])
                   for x in DIFFERENCES]
    assumptions = [dict(a, cell=book["names"][a["id"]]) for a in ASSUMPTIONS]
    calibration = [dict(raw, attested_miles=c.attested_miles, model_miles=c.model_miles, diff_pct=c.diff_pct,
                        row=row) for row, (raw, c) in enumerate(zip(CALIBRATION, cal.itertuples()), start=2)]
    return dict(phases=PHASES, places=places, stops=stops, legs=out_legs, festivals=festivals,
                differences=differences, assumptions=assumptions, citations=CITATIONS, calibration=calibration,
                method=METHOD, territories=TERRITORIES)


def count_references(dataset: schema.Dataset) -> int:
    """Every Scripture reference in the file, parsed and checked against the verse tables."""
    count = 0

    def walk(node):
        nonlocal count
        if isinstance(node, str):
            count += schema.check_inline_references(node)
        elif isinstance(node, BaseModel):
            walk(list(node.__dict__.values()))
        elif isinstance(node, dict):
            walk(list(node.values()))
        elif isinstance(node, (list, tuple)):
            for item in node:
                walk(item)

    walk(dataset)
    for stop in dataset.stops:
        count += sum(schema.check_reference(text) for event in stop.events for text in event.refs.values())
        count += sum(schema.check_reference(text) for text in stop.also)
    count += sum(schema.check_reference(text) for f in dataset.festivals for text in f.refs)
    count += sum(schema.check_reference(text) for x in dataset.differences for text in x.passages.values())
    return count


def prose(data: dict):
    """Every string a reader will see, with its path. Titles of cited works are another author's words."""
    def walk(node, path):
        if isinstance(node, str):
            yield path, node
        elif isinstance(node, dict):
            for key, item in node.items():
                yield from walk(item, f"{path}.{key}")
        elif isinstance(node, list):
            for index, item in enumerate(node):
                yield from walk(item, f"{path}[{index}]")

    for section in ("phases", "places", "stops", "legs", "festivals", "differences", "assumptions", "calibration",
                    "method", "kpis", "territories"):
        yield from walk(data[section], section)
    for citation in data["citations"]:
        yield f"citations.{citation['id']}.supports", citation["supports"]


def cited_ids(data: dict) -> set[str]:
    used = {row["source"] for row in data["calibration"]} | {ENGINE_CITATION}
    for section in ("places", "stops", "festivals", "differences", "assumptions", "territories"):
        for row in data[section]:
            used.update(row.get("sources", []))
    return used


def dump(data: dict) -> str:
    """One record per line: small file, readable diffs."""
    parts = []
    for key, item in data.items():
        if isinstance(item, list):
            body = ",\n".join("  " + json.dumps(row, ensure_ascii=False) for row in item)
            parts.append(f'"{key}": [\n{body}\n]')
        elif isinstance(item, dict) and key in ("workbook", "sensitivity"):
            body = ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in item.items())
            parts.append(f'"{key}": {{\n{body}\n}}')
        else:
            parts.append(f'"{key}": {json.dumps(item, ensure_ascii=False)}')
    return "{\n" + ",\n".join(parts) + "\n}\n"


def main() -> int:
    value = {a["id"]: a["value"] for a in ASSUMPTIONS}
    stops, legs, links = expand()
    d = compute(stops, legs, links, value)
    book = workbook(d, value)

    def grid(a):  # the slider's own steps, as the decimals the browser will hand back
        steps = round((a["maximum"] - a["minimum"]) / a["step"])
        return [round(a["minimum"] + a["step"] * i, 2) for i in range(steps + 1)]

    by_id = {a["id"]: a for a in ASSUMPTIONS}
    sensitivity = {key: sweep(d["leg"], value, key, grid(by_id[key])) for key in ("walk_mph", "boat_mph")}
    read = dict(leg_hours=f"Legs!{book['columns']['Legs']['hours']}2:{book['columns']['Legs']['hours']}{len(legs) + 1}",
                **{key: book["names"][key] for key in ("walk_hours", "boat_hours", "total_hours", "travel_days")})
    hf = run_hyperformula(book, [dict(cell=book["names"][key], values=s["values"], read=read)
                                 for key, s in sensitivity.items()])

    # Parity: every formula cell, then every point of both sweeps.
    mismatches = []
    for sheet, address, expected in book["checks"]:
        actual = cell_value(hf["values"][sheet], address)
        if not same(actual, expected):
            mismatches.append(dict(cell=f"{sheet}!{address}", pandas=expected, hyperformula=actual))
    sweep_points, sweep_mismatches = 0, []
    for (key, mine), theirs in zip(sensitivity.items(), hf["sweeps"]):
        for index, v in enumerate(mine["values"]):
            for field in ("walk_hours", "boat_hours", "total_hours", "travel_days", "leg_hours"):
                a, b = mine[field][index], theirs["results"][index][field]
                pairs = list(zip(a, b)) if isinstance(a, list) else [(a, b)]
                sweep_points += len(pairs)
                if isinstance(a, list) and len(a) != len(b) or any(not same(x, y) for x, y in pairs):
                    sweep_mismatches.append(dict(assumption=key, value=v, field=field))

    data = assemble(stops, legs, d, book)
    schema_errors, reference_report, references_checked = [], dict(checked=0, broken=[]), 0
    try:
        dataset = schema.Dataset(**data)
        reference_report = dataset.reference_report()
        references_checked = count_references(dataset)
    except ValidationError as error:
        schema_errors = [f"{'.'.join(map(str, e['loc']))}: {e['msg']}" for e in error.errors()]

    t = d["totals"]
    leg, phases = d["leg"], d["phases"]
    data["kpis"] = [dict(id=key, label=label, unit=unit, decimals=decimals, value=t[key], cell=book["names"][key],
                         assumptions=basis, blurb=blurb) for key, label, unit, decimals, basis, blurb in KPIS]
    data["totals"] = t
    data["by_phase"] = phases.to_dict("records")
    data["sensitivity"] = sensitivity
    data["workbook"] = book

    voice_hits = [f"{path} | {problem}" for path, text in prose(data) for problem in lint(text)]
    orphans = sorted({c["id"] for c in CITATIONS} - cited_ids(data))
    uphill = leg[(leg["mode"] == "Walking") & (leg["gain_ft"] > 0)]
    flat_hours = rounded(uphill["route_miles"] / value["walk_mph"], 2)
    enforced = d["cal"][d["cal"]["enforced"]]
    off = enforced[enforced["diff_pct"].abs() > enforced["tolerance_pct"]]
    trips_by_stops = len({s["festival_id"] for s in stops if s["festival_id"]}
                         & {f["id"] for f in FESTIVALS if f["went_to_jerusalem"]})

    assertions = []

    def check(id, description, expected, actual):
        assertions.append(dict(id=id, description=description, expected=expected, actual=actual,
                               passed=expected == actual))

    check("schema", "Pydantic validation errors", 0, len(schema_errors))
    check("references", "Broken references between records", 0, len(reference_report["broken"]))
    check("parity_cells", "Formula cells where Pandas and HyperFormula differ", 0, len(mismatches))
    check("parity_sweeps", "Sensitivity points where Pandas and HyperFormula differ", 0, len(sweep_mismatches))
    check("calibration", "Ancient distances outside tolerance", 0, len(off))
    check("total_miles", "Walking miles plus boat miles equals total miles",
          xl_round(t["walk_miles"] + t["boat_miles"], 1), t["total_miles"])
    check("cumulative_miles", "The last running total equals total miles", t["total_miles"],
          float(leg["cum_miles"].iloc[-1]))
    check("cumulative_hours", "The last running total equals total hours", t["total_hours"],
          float(leg["cum_hours"].iloc[-1]))
    check("phase_miles", "Phase miles add up to total miles", t["total_miles"],
          xl_round(float(phases["miles"].sum()), 1))
    check("phase_hours", "Phase hours add up to total hours", t["total_hours"],
          xl_round(float(phases["hours"].sum()), 2))
    check("phase_stops", "Phase stops add up to all stops", t["stops"], int(phases["stops"].sum()))
    check("legs", "One leg for every stop reached on foot or by boat",
          sum(1 for s in stops if s["arrival"] == "leg"), t["legs"])
    check("modes", "Walking legs plus boat legs equals all legs", t["legs"], t["walk_legs"] + t["boat_legs"])
    check("grade", "Uphill walking legs whose hours exceed the flat-ground figure", len(uphill),
          int((uphill["hours"] > flat_hours).sum()))
    check("coverage", "Stops recorded by no Gospel", 0, int((d["stop"]["gospel_count"] == 0).sum()))
    check("culture", "Culture counts add up to all stops", t["stops"],
          sum(t[f"{c.lower()}_stops"] for c in CULTURES))
    check("festival_trips", "Festival trips counted two ways", t["festival_trips"], trips_by_stops)
    check("citations", "Citations that nothing cites", 0, len(orphans))
    check("voice", "Prose that breaks the voice rules", 0, len(voice_hits))

    source_files = sorted([*ROOT.glob("source/*.py"), ROOT / "schema.py", ROOT / "build_data.py",
                           ROOT / "verify_hf.mjs", ROOT / "voice.py"])
    digest = hashlib.sha256(b"".join(path.read_bytes() for path in source_files)).hexdigest()
    passed = all(a["passed"] for a in assertions)
    meta = dict(title="The Ministry Journeys of Jesus", subtitle="Across the four Gospels", version="1.0.0",
                source_sha256=digest, stops=t["stops"], legs=t["legs"], places=t["places_visited"],
                engine=f"HyperFormula {hf['version']}", engine_citation=ENGINE_CITATION,
                license_note="HyperFormula is used under GPL-3.0.", scripture_references=references_checked,
                parity_cells=len(book["checks"]), sweep_points=sweep_points, assertions=len(assertions))
    report = dict(
        summary=dict(passed=passed, assertions=len(assertions), failed=sum(not a["passed"] for a in assertions),
                     statement="0 schema errors, 0 broken references, exact parity between Pandas and "
                               "HyperFormula" if passed else "The build did not verify."),
        schema=dict(errors=schema_errors,
                    records={key: len(data[key]) for key in ("phases", "places", "stops", "legs", "festivals",
                                                             "differences", "assumptions", "citations",
                                                             "calibration", "method", "territories")},
                    segments=len(d["seg"])),
        references=reference_report,
        scripture=dict(references_checked=references_checked,
                       note="Each is parsed and checked against the chapter and verse counts of its book."),
        parity=dict(cells_compared=len(book["checks"]), mismatches=mismatches,
                    sweep_points_compared=sweep_points, sweep_mismatches=sweep_mismatches,
                    rule="Exact equality of IEEE-754 doubles. No tolerance."),
        calibration=[dict(id=c.id, label=c.label, stadia=c.stadia, attested_miles=c.attested_miles,
                          model_miles=c.model_miles, diff_pct=c.diff_pct, enforced=bool(c.enforced),
                          tolerance_pct=c.tolerance_pct) for c in d["cal"].itertuples()],
        voice=voice_hits, orphan_citations=orphans, assertions=assertions,
        totals={key: t[key] for key in ("walk_miles", "boat_miles", "total_miles", "walk_hours", "boat_hours",
                                        "total_hours", "travel_days", "festival_trips", "stops", "legs")},
        inputs=dict(source_sha256=digest, files=[str(path.relative_to(ROOT)) for path in source_files]),
        engines=dict(python=platform.python_version(), pandas=pd.__version__, numpy=np.__version__,
                     pydantic=pydantic.VERSION, hyperformula=hf["version"], node=hf["node"]),
    )
    (ROOT / "ministry_data.json").write_text(dump(dict(meta=meta, **data)), encoding="utf-8")
    (ROOT / "verification_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n",
                                                   encoding="utf-8")

    print(f"{t['stops']} stops, {t['legs']} legs, {len(d['seg'])} links, {t['places_visited']} places")
    print(f"walked {t['walk_miles']} mi, sailed {t['boat_miles']} mi, {t['total_hours']} h in motion, "
          f"{t['festival_trips']} festival trips")
    print(f"schema errors {len(schema_errors)} | broken references {len(reference_report['broken'])} of "
          f"{reference_report['checked']} | Scripture references checked {references_checked}")
    print(f"parity: {len(book['checks'])} cells, {len(mismatches)} mismatches | sweeps: {sweep_points} points, "
          f"{len(sweep_mismatches)} mismatches")
    for a in assertions:
        if not a["passed"]:
            print(f"FAILED {a['id']}: {a['description']} (expected {a['expected']}, got {a['actual']})")
    for line in [*schema_errors[:20], *reference_report["broken"][:20], *voice_hits[:20], *orphans,
                 *(json.dumps(m) for m in mismatches[:10]), *(json.dumps(m) for m in sweep_mismatches[:10])]:
        print("  ", line)
    print("VERIFIED" if passed else "NOT VERIFIED", f"({len(assertions)} assertions)")
    return 0 if passed else 1


if __name__ == "__main__":
    assert xl_round(2.5, 0) == 3 and xl_round(-2.5, 0) == -3 and xl_round(1.005, 2) == 1.0
    assert xl_round(0.125, 2) == 0.13 and xl_round(17.449999999999996, 1) == 17.4
    assert letters(0) == "A" and letters(25) == "Z" and letters(26) == "AA"
    assert inside(1, 1, [[0, 0], [0, 2], [2, 2], [2, 0]]) and not inside(3, 1, [[0, 0], [0, 2], [2, 2], [2, 0]])
    assert tribe_of(31.245, 34.84) == "simeon" and tribe_of(32.7019, 35.2972) == "zebulun"  # Beersheba, Nazareth
    sys.exit(main())
