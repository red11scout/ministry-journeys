"""A second reader for the dataset. Advisory only.

Claude reads ministry_data.json in batches and lists what looks wrong: a verse that does not
narrate its event, a culture tag, a scholar credited with a view he does not hold, a work that
cannot be found. It writes qa/ai_audit.json. It changes nothing, and no number in the dataset
comes from it: build_data.py computes the numbers and HyperFormula checks them.

Run:  uv run --env-file .env audit_ai.py              every batch
      uv run --env-file .env audit_ai.py citations    batches whose name holds the word
      uv run audit_ai.py --dry-run                    list the batches, call nothing

Needs ANTHROPIC_API_KEY in the environment. A person reads the findings and decides.
"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Literal

import anthropic
from pydantic import BaseModel, Field

ROOT = Path(__file__).parent
MODEL = "claude-opus-5-5"
EFFORT = "high"  # judgment work. Effort is the cost lever; thinking stays on.
PRICE = {"input": 4.00, "output": 20.00}  # USD per million tokens, Claude Opus 5.5

# No cache_control: the shared prefix is a few hundred tokens, under the least a cache entry needs.
SYSTEM = """You are reviewing a dataset for a public teaching page: the ministry journeys of Jesus across the four Gospels, stop by stop, with Scripture references, first-century geography and cited sources. Churches and classrooms will use the page, so a wrong verse number or a scholar credited with a view he does not hold will mislead readers who trust it. Your review is advisory. A person reads your findings and decides what to change.

What the dataset assumes, so you can judge it on its own terms:
- The verse numbering of standard English Bibles and the Protestant canon. Quotations follow the Berean Standard Bible.
- A conservative evangelical harmony. The feasts in John carry the chronology: Passover (John 2:13), an unnamed feast (5:1), Passover (6:4), Booths (7:2), Dedication (10:22) and the last Passover (11:55). Years run 1 to 4 from the first Passover season. Year 0 is the months before it. They are positions in the story, not calendar dates.
- Where harmonies honestly differ, the dataset picks one order and says so in a note. A choice like that is not an error. A choice that contradicts the passage it cites is an error, and so is a note that hides a real disagreement.
- Distances and hours are computed elsewhere by formula. They are not yours to check.

Report every issue you find, including minor ones and ones you are unsure of. Mark severity and confidence honestly. A later pass filters on them, so a doubtful finding left out is information lost. Say nothing about a record that is sound.

For each finding give the record as it is labelled, the field, what the dataset says (a short quote), what is wrong, and the correction with chapter and verse or a named source. Keep each of those to one or two sentences."""

LENS = {
    "stops": "Check each stop against the passages it cites. Does each passage narrate the event named, in that Gospel, at those verses? Do the events happen at this place and in this order? Is a parallel in another Gospel missing, or cited where that Gospel has no such passage? Do the coverage flags match the references? Does the summary add a detail the passages do not give? Are the season and the time marker supported? Is the harmony note fair to each Gospel? Is every feast trip to Jerusalem flagged as one?",
    "references": "This is the full list of events with their references. For every reference, recall what the passage says and judge whether it narrates the event at the verses given. Verse boundaries matter. Report a range that starts or ends in the wrong place, a wrong chapter, a passage that belongs to another event, and a missing parallel. Work through every row.",
    "places": "Check each place: the first-century name and the modern identification, the region, the coordinates (report one more than about 0.03 degrees from the accepted site), the elevation in feet (report one off by more than about 250 ft), the culture tag for the first century (Jewish, Gentile, Samaritan or Mixed), the historical sentence that supports the tag, and whether the cited works fit the claim. 'Probable' and 'Traditional' in the site field mark doubt the dataset already admits.",
    "differences": "Check each difference between the Gospels. Does the observation state accurately what each Gospel says? Is the resolution one the named scholars make in the works cited? Is the other view stated fairly? Is anything credited to a scholar who does not hold it?",
    "method": "Check the feasts (references, season, whether he went up to Jerusalem, the account of scholarly views), the method notes, the travel assumptions (is each stated basis true to its source?) and the distances quoted from ancient writers (does the source give that figure at that place?).",
    "citations": "Check each cited work. Does it exist with this author, title and year? Is the locator plausible for the work (book and section for an ancient one)? Does the work support the claim in 'supports'? Report any work you cannot recognise as real, any wrong year or title, and any claim the work does not make.",
}


class Finding(BaseModel):
    record: str = Field(description="The record as labelled in the batch: 'stop 12', 'place capernaum', 'citation carson_john'.")
    field: str = Field(description="The field or reference at fault.")
    severity: Literal["error", "doubtful", "minor"]
    confidence: Literal["high", "medium", "low"]
    says: str = Field(description="What the dataset says, quoted briefly.")
    problem: str
    correction: str


class Review(BaseModel):
    findings: list[Finding]


def batches(d: dict):
    """(name, lens, records) for each request."""
    place = {p["id"]: p for p in d["places"]}
    leg_to = {l["to_stop_id"]: l for l in d["legs"]}
    work = {c["id"]: c for c in d["citations"]}
    cited = lambda ids: [f"{work[i]['author']}, {work[i]['title']} ({work[i]['year']})" + (f", {work[i]['locator']}" if work[i].get("locator") else "") for i in ids]

    def stop(s):
        p, l = place[s["place_id"]], leg_to.get(s["id"])
        return {"record": f"stop {s['seq']}", "title": s["title"], "place": p["name"], "region": p["region"], "year": s["year"], "season": s["season"], "when": s["when"], "why": s["why"],
                "summary": s["summary"], "harmony_note": s["harmony_note"], "events": s["events"], "coverage": s["coverage"], "feast": s["festival_id"],
                "road_here": l and {"mode": l["mode"], "basis": l["basis"], "note": l["note"]}}

    for ph in d["phases"]:
        yield f"stops, {ph['name']}", "stops", {"phase": {k: ph[k] for k in ("name", "span", "summary")}, "stops": [stop(s) for s in d["stops"] if s["phase_id"] == ph["id"]]}
    rows = [{"record": f"stop {s['seq']}", "place": place[s["place_id"]]["name"], "event": e["title"], **e["refs"]} for s in d["stops"] for e in s["events"]]
    half = len(rows) // 2
    yield "references, first half", "references", rows[:half]
    yield "references, second half", "references", rows[half:]
    yield "places", "places", [{"record": f"place {p['id']}", **{k: p[k] for k in ("name", "modern", "region", "lat", "lon", "elevation_ft", "culture", "culture_note", "site", "site_note")}, "sources": cited(p["sources"])} for p in d["places"]]
    yield "differences", "differences", [{"record": f"difference {x['id']}", **{k: x.get(k) for k in ("title", "kind", "passages", "observation", "resolution", "other_views")}, "sources": cited(x["sources"])} for x in d["differences"]]
    yield "feasts, method and assumptions", "method", {
        "feasts": [{"record": f"feast {f['id']}", **{k: f[k] for k in ("name", "year", "season", "went_to_jerusalem", "refs", "summary", "significance")}, "sources": cited(f["sources"])} for f in d["festivals"]],
        "method": [{"record": f"method {m['id']}", "title": m["title"], "text": m["text"]} for m in d["method"]],
        "assumptions": [{"record": f"assumption {a['id']}", **{k: a[k] for k in ("label", "value", "unit", "basis")}, "sources": cited(a["sources"])} for a in d["assumptions"]],
        "distances": [{"record": f"distance {c['id']}", **{k: c[k] for k in ("label", "stadia", "quote")}, "source": cited([c["source"]])} for c in d["calibration"]],
    }
    yield "citations", "citations", [{"record": f"citation {c['id']}", **{k: c.get(k) for k in ("kind", "author", "title", "year", "locator", "supports")}} for c in d["citations"]]


def review(client: anthropic.Anthropic, name: str, lens: str, records) -> dict:
    out = {"batch": name, "lens": lens}
    try:
        # Streamed, so a long answer cannot time out. Fallbacks on: if a safety classifier declines
        # the request, the API runs it again on the model Anthropic recommends for that case.
        with client.beta.messages.stream(
            model=MODEL,
            max_tokens=64000,
            betas=["server-side-fallback-2026-07-01"],
            fallbacks="default",
            output_config={"effort": EFFORT},
            system=SYSTEM,
            messages=[{"role": "user", "content": f"Batch: {name}\n\n{LENS[lens]}\n\n<records>\n{json.dumps(records, ensure_ascii=False, indent=1)}\n</records>"}],
            output_format=Review,
        ) as stream:
            message = stream.get_final_message()
    except anthropic.APIStatusError as e:  # the SDK has already retried what can be retried
        return out | {"error": f"{e.status_code} {type(e).__name__}: {e.message}"}
    except anthropic.APIConnectionError as e:
        return out | {"error": f"network: {e}"}
    out |= {"served_by": message.model, "stop_reason": message.stop_reason, "request_id": message._request_id,
            "input_tokens": message.usage.input_tokens, "output_tokens": message.usage.output_tokens}
    if message.stop_reason == "refusal":
        return out | {"error": f"declined: {message.stop_details.category if message.stop_details else 'no category'}"}
    if message.stop_reason != "end_turn" or message.parsed_output is None:
        return out | {"error": f"no complete answer ({message.stop_reason})"}
    return out | {"findings": [f.model_dump() for f in message.parsed_output.findings]}


def main() -> int:
    data = json.loads((ROOT / "ministry_data.json").read_text())
    words = [a.lower() for a in sys.argv[1:] if not a.startswith("--")]
    todo = [b for b in batches(data) if not words or any(w in b[0].lower() for w in words)]
    if "--dry-run" in sys.argv:
        for name, lens, records in todo:
            print(f"{name:42} {lens:12} {len(json.dumps(records, ensure_ascii=False)):>7,} characters")
        return 0
    client = anthropic.Anthropic(max_retries=4)  # reads ANTHROPIC_API_KEY
    with ThreadPoolExecutor(max_workers=4) as pool:
        done = list(pool.map(lambda b: review(client, *b), todo))
    tokens = {k: sum(x.get(k + "_tokens", 0) for x in done) for k in PRICE}
    report = {"advisory": True, "model": MODEL, "effort": EFFORT, "source_sha256": data["meta"]["source_sha256"], "batches": done, "tokens": tokens,
              "cost_usd": round(sum(tokens[k] * PRICE[k] for k in PRICE) / 1e6, 2)}  # at the first-choice model's price
    (ROOT / "qa").mkdir(exist_ok=True)
    (ROOT / "qa" / "ai_audit.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n")
    for x in done:
        print(f"{x['batch']:42} {x.get('error') or str(len(x['findings'])) + ' findings'}")
    print(f"{tokens['input']:,} tokens in, {tokens['output']:,} out, about ${report['cost_usd']}")
    return 1 if any("error" in x for x in done) else 0


if __name__ == "__main__":
    sys.exit(main())
