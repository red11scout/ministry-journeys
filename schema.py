"""Pydantic v2 schema for the ministry journeys dataset.

Every model forbids unknown fields and empty strings. Scripture references are
parsed and checked against the real chapter and verse counts of each book, so a
verse that does not exist cannot enter the dataset. `Dataset` enforces
referential integrity across every id in the file.

Run `uv run schema.py` for the self-check.
"""

from __future__ import annotations

import re
from typing import Annotated, Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator, model_validator

# --- Geography: a bounding box for the Levant -------------------------------
LAT_MIN, LAT_MAX = 29.5, 35.5
LON_MIN, LON_MAX = 34.0, 37.0
ELEV_MIN_FT, ELEV_MAX_FT = -1400, 9300  # Dead Sea shore to the summit of Hermon

# --- Scripture: verses per chapter (standard English versification) ----------
VERSES: dict[str, list[int]] = {
    "Matthew": [25, 23, 17, 25, 48, 34, 29, 34, 38, 42, 30, 50, 58, 36, 39, 28, 27, 35, 30, 34, 46, 46, 39, 51, 46, 75, 66, 20],
    "Mark": [45, 28, 35, 41, 43, 56, 37, 38, 50, 52, 33, 44, 37, 72, 47, 20],
    "Luke": [80, 52, 38, 44, 39, 49, 50, 56, 62, 42, 54, 59, 35, 35, 32, 31, 37, 43, 48, 47, 38, 71, 56, 53],
    "John": [51, 25, 36, 54, 47, 71, 53, 59, 41, 42, 57, 50, 38, 31, 27, 33, 26, 40, 42, 31, 25],
    "Acts": [26, 47, 26, 37, 42, 15, 60, 40, 43, 48, 30, 25, 52, 28, 41, 40, 34, 28, 41, 38, 40, 30, 35, 27, 27, 32, 44, 31],
}
# Chapters cited outside the Gospels and Acts. Add a chapter here before citing it.
OTHER: dict[str, dict[int, int]] = {
    "Exodus": {12: 51},
    "Leviticus": {23: 44},
    "Numbers": {32: 42, 34: 29},
    "Deuteronomy": {16: 22},
    "Joshua": {3: 17, 13: 33, 15: 63, 16: 10, 17: 18, 18: 28, 19: 51, 21: 45},
    "Judges": {18: 31},
    "1 Kings": {16: 34, 17: 24},
    "2 Kings": {4: 44, 17: 41},
    "Zechariah": {9: 17, 14: 21},
    "1 Corinthians": {5: 13},
}
GOSPELS = ("matthew", "mark", "luke", "john")
BOOK_OF = {"matthew": "Matthew", "mark": "Mark", "luke": "Luke", "john": "John"}

_BOOKS = "|".join([*VERSES, *OTHER])
_PART = re.compile(rf"^(?:(?P<book>{_BOOKS})\s+)?(?P<body>\d+:\d+.*)$")
_INLINE = re.compile(rf"\b(?P<book>{_BOOKS}) (?P<body>\d+:\d+(?:-\d+(?::\d+)?)?(?:, \d+(?:-\d+)?)*)")


def _verse_exists(book: str, chapter: int, verse: int, text: str) -> None:
    if book in OTHER:
        last = OTHER[book].get(chapter)
        if last is None:
            raise ValueError(f"{text!r}: {book} {chapter} is not in the table of cited chapters")
    else:
        chapters = VERSES[book]
        if not 1 <= chapter <= len(chapters):
            raise ValueError(f"{text!r}: {book} has no chapter {chapter}")
        last = chapters[chapter - 1]
    if not 1 <= verse <= last:
        raise ValueError(f"{text!r}: {book} {chapter} has no verse {verse}")


def _chapter_verse(token: str, chapter: Optional[int], text: str) -> tuple[int, int]:
    token = token.strip()
    if ":" in token:
        c, v = token.split(":", 1)
    elif chapter is not None:
        c, v = str(chapter), token
    else:
        raise ValueError(f"{text!r}: verse without a chapter")
    if not (c.isdigit() and v.isdigit()):
        raise ValueError(f"{text!r}: unreadable piece {token!r}")
    return int(c), int(v)


def check_reference(text: str, expect_book: Optional[str] = None) -> int:
    """Validate 'Book C:V-V, V; C:V-C:V'. Returns the number of verse spans checked."""
    book: Optional[str] = None
    spans = 0
    for raw in text.split(";"):
        match = _PART.match(raw.strip())
        if not match:
            raise ValueError(f"unreadable Scripture reference: {text!r}")
        book = match["book"] or book
        if book is None:
            raise ValueError(f"{text!r}: reference does not name a book")
        if expect_book and book != expect_book:
            raise ValueError(f"{text!r}: expected a reference in {expect_book}")
        chapter: Optional[int] = None
        for piece in match["body"].split(","):
            start, _, end = piece.partition("-")
            c1, v1 = _chapter_verse(start, chapter, text)
            c2, v2 = _chapter_verse(end, c1, text) if end else (c1, v1)
            _verse_exists(book, c1, v1, text)
            _verse_exists(book, c2, v2, text)
            if (c2, v2) < (c1, v1):
                raise ValueError(f"{text!r}: range runs backward")
            chapter = c2
            spans += 1
    return spans


def check_inline_references(prose: str) -> int:
    """Validate every 'Book C:V' mention inside a sentence. Returns how many were found."""
    found = 0
    for match in _INLINE.finditer(prose):
        check_reference(f"{match['book']} {match['body']}")
        found += 1
    return found


# --- Shared field types ------------------------------------------------------
Id = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]*$")]
Prose = Annotated[str, Field(min_length=12)]
NonNeg = Annotated[float, Field(ge=0)]
Culture = Literal["Jewish", "Gentile", "Samaritan", "Mixed"]
Mode = Literal["Walking", "Boat"]
Road = Literal["lake", "valley", "hill", "steep"]
Region = Literal["Galilee", "Samaria", "Judea", "Perea", "Decapolis", "Phoenicia", "Philip's Tetrarchy"]
Season = Literal["Spring", "Summer", "Autumn", "Winter"]
Site = Literal["Certain", "Probable", "Traditional", "Uncertain"]
Basis = Literal["Text", "Inferred", "Stand-in"]
Festival = Literal["Passover", "Tabernacles", "Dedication", "Unnamed feast"]


class Model(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, str_min_length=1)

    @model_validator(mode="after")
    def _inline_references_exist(self):
        for value in self.__dict__.values():
            if isinstance(value, str):
                check_inline_references(value)
        return self


class SourceCitation(Model):
    id: Id
    kind: Literal["Ancient", "Geography", "Archaeology", "Commentary", "Chronology", "Method"]
    author: str
    title: str
    year: str
    locator: Optional[str] = None
    supports: Prose


class CalculationAssumption(Model):
    id: Id
    label: str
    value: float
    unit: str
    minimum: Optional[float] = None
    maximum: Optional[float] = None
    step: Optional[float] = None
    basis: Prose
    sources: list[Id] = Field(min_length=1)
    cell: str = Field(pattern=r"^[A-Za-z]+![A-Z]+\d+$")

    @model_validator(mode="after")
    def _range_holds_value(self):
        if (self.minimum is None) != (self.maximum is None):
            raise ValueError(f"{self.id}: give both ends of the range or neither")
        if self.minimum is not None and not self.minimum <= self.value <= self.maximum:
            raise ValueError(f"{self.id}: value {self.value} is outside {self.minimum} to {self.maximum}")
        return self


class Phase(Model):
    id: Id
    seq: int = Field(ge=1)
    name: str
    short: str
    span: str
    summary: Prose


class Place(Model):
    id: Id
    name: str
    modern: str
    region: Region
    lat: float = Field(ge=LAT_MIN, le=LAT_MAX)
    lon: float = Field(ge=LON_MIN, le=LON_MAX)
    elevation_ft: int = Field(ge=ELEV_MIN_FT, le=ELEV_MAX_FT)
    culture: Culture
    culture_note: Prose
    site: Site
    site_note: Optional[Prose] = None
    visited: bool
    tribe_id: Optional[Id] = None  # the tribal share of Joshua 13 to 19 the site lies in, filled in by the build
    sources: list[Id] = Field(min_length=1)


class StopEvent(Model):
    title: str
    kind: Literal["Teaching", "Miracle", "Encounter", "Event"]
    refs: dict[Literal["matthew", "mark", "luke", "john"], str] = Field(min_length=1)

    @field_validator("refs")
    @classmethod
    def _references_exist(cls, refs: dict[str, str]) -> dict[str, str]:
        for gospel, text in refs.items():
            check_reference(text, expect_book=BOOK_OF[gospel])
        return refs


class Coverage(Model):
    matthew: bool
    mark: bool
    luke: bool
    john: bool


class MinistryStop(Model):
    id: Id
    seq: int = Field(ge=1)
    place_id: Id
    phase_id: Id
    title: str
    year: int = Field(ge=0, le=4)
    season: Season
    when: str
    arrival: Literal["start", "leg", "appearance"]
    why: Prose
    summary: Prose
    events: list[StopEvent] = Field(min_length=1)
    coverage: Coverage
    harmony_note: Prose
    festival_id: Optional[Id] = None
    difference_ids: list[Id] = []
    also: list[str] = []  # supporting passages outside the four Gospels
    sources: list[Id] = []

    @field_validator("also")
    @classmethod
    def _supporting_references_exist(cls, also: list[str]) -> list[str]:
        for text in also:
            check_reference(text)
        return also

    @model_validator(mode="after")
    def _coverage_matches_events(self):
        for gospel in GOSPELS:
            cited = any(gospel in event.refs for event in self.events)
            if cited != getattr(self.coverage, gospel):
                raise ValueError(f"{self.id}: coverage flag for {gospel} disagrees with the cited events")
        return self


class Segment(Model):
    seq: int = Field(ge=1)
    from_place_id: Id
    to_place_id: Id
    road: Road
    straight_miles: NonNeg
    factor: float = Field(ge=1)
    route_miles: NonNeg
    gain_ft: int = Field(ge=0)
    loss_ft: int = Field(ge=0)
    row: int = Field(ge=2)


class TravelLeg(Model):
    id: Id
    seq: int = Field(ge=1)
    phase_id: Id
    from_stop_id: Id
    to_stop_id: Id
    mode: Mode
    basis: Basis
    note: Prose
    segments: list[Segment] = Field(min_length=1)
    straight_miles: NonNeg
    path_miles: NonNeg
    route_miles: NonNeg
    gain_ft: int = Field(ge=0)
    loss_ft: int = Field(ge=0)
    hours: NonNeg
    cum_miles: NonNeg
    cum_hours: NonNeg
    cum_walk_miles: NonNeg
    cum_boat_miles: NonNeg
    row: int = Field(ge=2)

    @model_validator(mode="after")
    def _mode_matches_ground(self):
        on_water = [segment.road == "lake" for segment in self.segments]
        if self.mode == "Boat" and not all(on_water):
            raise ValueError(f"{self.id}: a boat leg must cross water on every segment")
        if self.mode == "Walking" and any(on_water):
            raise ValueError(f"{self.id}: a walking leg cannot cross the lake")
        if self.route_miles + 0.05 < self.straight_miles:
            raise ValueError(f"{self.id}: a route cannot be shorter than the straight line")
        return self


class FestivalVisit(Model):
    id: Id
    name: Festival
    also_called: str
    year: int = Field(ge=1, le=4)
    season: Season
    month: str
    went_to_jerusalem: bool
    stop_id: Optional[Id] = None
    refs: list[str] = Field(min_length=1)
    summary: Prose
    significance: Prose
    sources: list[Id] = []

    @field_validator("refs")
    @classmethod
    def _references_exist(cls, refs: list[str]) -> list[str]:
        for text in refs:
            check_reference(text)
        return refs

    @model_validator(mode="after")
    def _trip_names_its_stop(self):
        if self.went_to_jerusalem and self.stop_id is None:
            raise ValueError(f"{self.id}: a festival trip needs the stop where he arrived")
        return self


class GospelDifference(Model):
    id: Id
    title: str
    kind: Literal["Chronology", "Arrangement", "Detail"]
    passages: dict[Literal["matthew", "mark", "luke", "john"], str] = Field(min_length=2)
    observation: Prose
    resolution: Prose
    other_views: Optional[Prose] = None
    stop_ids: list[Id] = []
    sources: list[Id] = Field(min_length=1)

    @field_validator("passages")
    @classmethod
    def _references_exist(cls, passages: dict[str, str]) -> dict[str, str]:
        for gospel, text in passages.items():
            check_reference(text, expect_book=BOOK_OF[gospel])
        return passages


class Calibration(Model):
    id: Id
    label: str
    from_place_id: Id
    to_place_id: Id
    road: Road
    stadia: float = Field(gt=0)
    source: Id
    quote: Prose
    attested_miles: NonNeg
    model_miles: NonNeg
    diff_pct: float
    enforced: bool
    tolerance_pct: float = Field(gt=0)
    row: int = Field(ge=2)

    @model_validator(mode="after")
    def _within_tolerance(self):
        if self.enforced and abs(self.diff_pct) > self.tolerance_pct:
            raise ValueError(f"{self.id}: model is {self.diff_pct}% from the ancient figure, past {self.tolerance_pct}%")
        return self


class BorderPoint(Model):
    """A place named in a border list. Some cannot be placed, and carry no position."""
    name: str
    lat: Optional[float] = Field(default=None, ge=29.5, le=35.5)
    lon: Optional[float] = Field(default=None, ge=33.0, le=37.5)
    site: Site
    ref: str
    note: Optional[Prose] = None

    @model_validator(mode="after")
    def _checked(self):
        check_reference(self.ref)
        if (self.lat is None) != (self.lon is None):
            raise ValueError(f"{self.name}: give both coordinates or neither")
        return self


Corner = Annotated[list[float], Field(min_length=2, max_length=2)]


class Territory(Model):
    """The land of Numbers 34, or one tribe's share in Joshua 13 to 19. Borders are approximate."""
    id: Id
    name: str
    kind: Literal["Land", "Tribe"]
    refs: list[str] = Field(min_length=1)
    summary: Prose
    rings: list[Annotated[list[Corner], Field(min_length=3)]] = Field(min_length=1)
    holes: list[Annotated[list[Corner], Field(min_length=3)]] = []
    labels: list[Annotated[list[Corner], Field(min_length=1)]] = []  # one entry per name, each with its spots
    points: list[BorderPoint] = Field(min_length=1)
    later: Optional[BorderPoint] = None
    note: Optional[Prose] = None
    sources: list[Id] = Field(min_length=1)

    @field_validator("refs")
    @classmethod
    def _references_exist(cls, refs: list[str]) -> list[str]:
        for text in refs:
            check_reference(text)
        return refs

    @model_validator(mode="after")
    def _corners_in_range(self):
        for corner in [c for r in [*self.rings, *self.holes, *self.labels] for c in r]:
            if not (29.5 <= corner[0] <= 35.5 and 33.0 <= corner[1] <= 37.5):
                raise ValueError(f"{self.id}: corner {corner} is outside the map")
        return self


class MethodNote(Model):
    id: Id
    title: str
    text: Prose


class Dataset(Model):
    """The whole file. Its validator is the referential-integrity gate."""

    phases: list[Phase] = Field(min_length=1)
    places: list[Place] = Field(min_length=1)
    stops: list[MinistryStop] = Field(min_length=1)
    legs: list[TravelLeg] = Field(min_length=1)
    festivals: list[FestivalVisit] = Field(min_length=1)
    differences: list[GospelDifference] = Field(min_length=1)
    assumptions: list[CalculationAssumption] = Field(min_length=1)
    citations: list[SourceCitation] = Field(min_length=1)
    calibration: list[Calibration] = []
    method: list[MethodNote] = []
    territories: list[Territory] = []

    def reference_report(self) -> dict:
        """Check every id that points at another record. Returns counts and the broken list."""
        broken: list[str] = []
        checked = 0

        def ids(rows, what):
            seen = [row.id for row in rows]
            duplicates = sorted({i for i in seen if seen.count(i) > 1})
            broken.extend(f"duplicate {what} id {i}" for i in duplicates)
            return set(seen)

        phases, places = ids(self.phases, "phase"), ids(self.places, "place")
        stops, legs = ids(self.stops, "stop"), ids(self.legs, "leg")
        festivals, differences = ids(self.festivals, "festival"), ids(self.differences, "difference")
        citations = ids(self.citations, "citation")
        territories = ids(self.territories, "territory")
        ids(self.assumptions, "assumption")

        def need(owner: str, field: str, value: Optional[str], pool: set[str]):
            nonlocal checked
            if value is None:
                return
            checked += 1
            if value not in pool:
                broken.append(f"{owner}.{field} -> {value!r} not found")

        for place in self.places:
            need(place.id, "tribe_id", place.tribe_id, territories)
            for source in place.sources:
                need(place.id, "sources", source, citations)
        stop_by_id = {stop.id: stop for stop in self.stops}
        for stop in self.stops:
            need(stop.id, "place_id", stop.place_id, places)
            need(stop.id, "phase_id", stop.phase_id, phases)
            need(stop.id, "festival_id", stop.festival_id, festivals)
            for d in stop.difference_ids:
                need(stop.id, "difference_ids", d, differences)
            for source in stop.sources:
                need(stop.id, "sources", source, citations)
        inbound: dict[str, int] = {}
        for leg in self.legs:
            need(leg.id, "from_stop_id", leg.from_stop_id, stops)
            need(leg.id, "to_stop_id", leg.to_stop_id, stops)
            need(leg.id, "phase_id", leg.phase_id, phases)
            inbound[leg.to_stop_id] = inbound.get(leg.to_stop_id, 0) + 1
            for segment in leg.segments:
                need(leg.id, "segment.from_place_id", segment.from_place_id, places)
                need(leg.id, "segment.to_place_id", segment.to_place_id, places)
            origin, target = stop_by_id.get(leg.from_stop_id), stop_by_id.get(leg.to_stop_id)
            if origin and target:
                checked += 3
                if target.seq != origin.seq + 1:
                    broken.append(f"{leg.id}: joins stops that are not consecutive")
                if leg.segments[0].from_place_id != origin.place_id:
                    broken.append(f"{leg.id}: first segment does not start at {origin.place_id}")
                if leg.segments[-1].to_place_id != target.place_id:
                    broken.append(f"{leg.id}: last segment does not end at {target.place_id}")
            for a, b in zip(leg.segments, leg.segments[1:]):
                checked += 1
                if a.to_place_id != b.from_place_id:
                    broken.append(f"{leg.id}: segments {a.seq} and {b.seq} do not connect")
        for stop in self.stops:
            checked += 1
            expected = 1 if stop.arrival == "leg" else 0
            if inbound.get(stop.id, 0) != expected:
                broken.append(f"{stop.id}: arrival is {stop.arrival!r} but {inbound.get(stop.id, 0)} legs arrive")
        for festival in self.festivals:
            need(festival.id, "stop_id", festival.stop_id, stops)
            for source in festival.sources:
                need(festival.id, "sources", source, citations)
        for difference in self.differences:
            for stop_id in difference.stop_ids:
                need(difference.id, "stop_ids", stop_id, stops)
            for source in difference.sources:
                need(difference.id, "sources", source, citations)
        for assumption in self.assumptions:
            for source in assumption.sources:
                need(assumption.id, "sources", source, citations)
        for row in self.calibration:
            need(row.id, "from_place_id", row.from_place_id, places)
            need(row.id, "to_place_id", row.to_place_id, places)
            need(row.id, "source", row.source, citations)
        for territory in self.territories:
            for source in territory.sources:
                need(territory.id, "sources", source, citations)
        checked += len(self.stops)
        for position, stop in enumerate(self.stops, start=1):
            if stop.seq != position:
                broken.append(f"{stop.id}: seq {stop.seq} is out of order")
        return {"checked": checked, "broken": broken}

    @model_validator(mode="after")
    def _references_resolve(self):
        report = self.reference_report()
        if report["broken"]:
            raise ValueError("broken references: " + "; ".join(report["broken"]))
        return self


def _self_check() -> None:
    """The validators must refuse bad data. One assert per rule that matters."""

    def refuses(action, needle: str) -> None:
        try:
            action()
        except (ValidationError, ValueError) as error:
            assert needle in str(error), f"wrong refusal: {error}"
        else:
            raise AssertionError(f"accepted bad data, expected {needle!r}")

    assert check_reference("Matthew 5:1-7:29") == 1
    assert check_reference("Matthew 26:1-5, 14-16; Mark 14:1-2") == 3
    assert check_inline_references("He stayed (John 11:54) and left (Luke 17:11-19).") == 2
    refuses(lambda: check_reference("John 22:1"), "no chapter 22")
    refuses(lambda: check_reference("Mark 16:21"), "no verse 21")
    refuses(lambda: check_reference("Luke 9:62-51"), "runs backward")
    refuses(lambda: check_reference("Luke 4:16", expect_book="John"), "expected a reference in John")
    assert check_inline_references("Israel crossed here (Joshua 3:14-17).") == 1
    refuses(lambda: check_reference("Joshua 3:18"), "no verse 18")
    refuses(lambda: check_reference("Joshua 4:1"), "not in the table")

    place = dict(id="x", name="X", modern="X", region="Galilee", lat=32.7, lon=35.3, elevation_ft=100,
                 culture="Jewish", culture_note="A Jewish village in the hills.", site="Certain",
                 visited=True, sources=["c"])
    Place(**place)
    refuses(lambda: Place(**{**place, "lat": 48.85}), "less than or equal to 35.5")
    refuses(lambda: Place(**{**place, "culture": "Roman"}), "Input should be 'Jewish'")
    refuses(lambda: Place(**{**place, "culture_note": "It sits near (John 99:1)."}), "no chapter 99")
    refuses(lambda: StopEvent(title="t", kind="Miracle", refs={}), "at least 1 item")
    refuses(lambda: StopEvent(title="t", kind="Miracle", refs={"john": "John 2:26"}), "no verse 26")
    segment = dict(seq=1, from_place_id="a", to_place_id="b", road="lake", straight_miles=5.0, factor=1.1,
                   route_miles=5.5, gain_ft=0, loss_ft=0, row=2)
    leg = dict(id="l", seq=1, phase_id="p", from_stop_id="s1", to_stop_id="s2", mode="Boat", basis="Text",
               note="Across the lake by boat.", segments=[segment], straight_miles=5.0, path_miles=5.0,
               route_miles=5.5, gain_ft=0, loss_ft=0, hours=1.47, cum_miles=5.5, cum_hours=1.47,
               cum_walk_miles=0, cum_boat_miles=5.5, row=2)
    TravelLeg(**leg)
    refuses(lambda: TravelLeg(**{**leg, "mode": "Walking"}), "cannot cross the lake")
    refuses(lambda: TravelLeg(**{**leg, "route_miles": -1}), "greater than or equal to 0")
    refuses(lambda: TravelLeg(**{**leg, "mode": "Camel"}), "Input should be 'Walking' or 'Boat'")
    print("schema self-check passed")


if __name__ == "__main__":
    _self_check()
