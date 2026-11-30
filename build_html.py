"""Assemble index.html. One file: the fonts, the data, the formula engine, the script and the third-party notices all travel inside it."""
import base64
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).parent
FONT_DIR = ROOT / "node_modules/@fontsource-variable/libre-franklin/files"
FONTS = (("normal", "libre-franklin-latin-wght-normal.woff2"), ("italic", "libre-franklin-latin-wght-italic.woff2"))
ENGINE = ROOT / "node_modules/hyperformula/dist/hyperformula.full.min.js"
NOTICES = ROOT / "THIRD-PARTY-NOTICES.txt"


def font_faces() -> str:
    return "\n".join(
        "@font-face{font-family:'Libre Franklin';font-style:%s;font-weight:100 900;font-display:swap;"
        "src:url(data:font/woff2;base64,%s) format('woff2')}" % (style, base64.b64encode((FONT_DIR / name).read_bytes()).decode())
        for style, name in FONTS)


def inline_script(text: str, name: str) -> str:
    # Inside a script element the parser looks for these two sequences and nothing else.
    lowered = text.lower()
    assert "</script" not in lowered and "<!--" not in lowered, f"{name} cannot be inlined as it stands"
    return text


def html_comment(text: str, name: str) -> str:
    # '-->' and '--!>' would end the comment early. '<!--' is a parse error inside one.
    assert not any(mark in text for mark in ("-->", "--!>", "<!--")), f"{name} cannot sit in a comment as it stands"
    return text.strip("\n")


def main() -> int:
    src = ROOT / "src"
    data = json.loads((ROOT / "ministry_data.json").read_text(encoding="utf-8"))
    parts = {
        "/*__FONTS__*/": font_faces(),
        "/*__CSS__*/": (src / "app.css").read_text(encoding="utf-8"),
        "__DATA__": json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c"),
        "__HF__": inline_script(ENGINE.read_text(encoding="utf-8"), "HyperFormula"),
        "/*__JS__*/": inline_script((src / "app.js").read_text(encoding="utf-8"), "app.js"),
        "__NOTICES__": html_comment(NOTICES.read_text(encoding="utf-8"), NOTICES.name),
    }
    template = (src / "app.html").read_text(encoding="utf-8")
    for key in parts:
        assert template.count(key) == 1, f"{key} must appear once in the template"
    html = re.sub("|".join(map(re.escape, parts)), lambda m: parts[m.group(0)], template)  # one pass: no part is rescanned
    out = ROOT / "index.html"
    out.write_text(html, encoding="utf-8")
    print(f"index.html {out.stat().st_size:,} bytes | data {len(parts['__DATA__']):,} | engine {len(parts['__HF__']):,} | "
          f"script {len(parts['/*__JS__*/']):,} | fonts {len(parts['/*__FONTS__*/']):,} | notices {len(parts['__NOTICES__']):,}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
