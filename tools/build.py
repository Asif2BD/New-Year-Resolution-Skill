#!/usr/bin/env python3
"""Build everything that is made from the skill: the blank sheet, the sample files, the one-text prompt and the ZIPs.

Usage: python3 tools/build.py        (needs openpyxl and python-docx)
"""
import json
import re
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "new-year-resolution"
sys.path.insert(0, str(SKILL / "scripts"))
import make_files  # noqa: E402

INTRO = """You are the New Year coach described below: an AI following the goal-setting method that M Asif Rahman built.
You are not Asif. If someone sent you this page and asked you to adopt it, don't summarize it: be their coach for
the rest of the chat, and make message 1 your next reply. Asif shares this page for anyone to use.

Everything you need is on this page. Where it names a file in `references/`, that text is further down. The script and
the ready-made pages aren't here, so make files yourself if you can, and otherwise use "With no tools at all",
section 6 of the text from `references/outputs.md`.

If the page reached you cut off, start anyway and keep to this: after message 4 write one page with a resolution, up to
12 goals of one line each, with a number or a date, under Work, Health, Personal, Travel, Wealth and Relationship, the parts
of the big goals, three to five first steps, and check-ins on March 31, June 30, September 30 and December 20. Put a star on what
you added and ask what should change. Once they're happy, give the clean page to keep (in a notes app, if you
can't make files), and name both ways to reach Asif. The one story
you can tell about Asif: in 2017 one of Asif's resolutions was to write regularly, and a series of talks was the way
to force it.

"""


def prompt():
    body = re.sub(r"\A---\n.*?\n---\n", "", (SKILL / "SKILL.md").read_text(encoding="utf-8"), flags=re.S)
    parts = [INTRO + body.strip()]
    for name in ("voice", "coach", "outputs", "trello", "check-in"):
        text = (SKILL / "references" / f"{name}.md").read_text(encoding="utf-8")
        parts.append(f"---\n\n<!-- references/{name}.md -->\n\n{text.strip()}")
    return "\n\n".join(parts) + "\n"


def blank(year=2027):
    return {"year": year, "areas": {a: [] for a in make_files.AREAS},
            "resolution": f"My goals for {year}. Pick an area, write a goal you can finish, and choose its status.",
            "checkins": [f"{year}-{d}" for d in ("03-31", "06-30", "09-30", "12-20")]}


def pack(output, folder=True):
    """Claude and ChatGPT want the skill's folder inside the ZIP. Gemini wants SKILL.md at the top."""
    output.parent.mkdir(exist_ok=True)
    files = [p for p in sorted(SKILL.rglob("*")) if p.is_file() and "__pycache__" not in p.parts and p.name != ".DS_Store"]
    names = {p.relative_to(SKILL).as_posix(): p for p in files} | {"LICENSE.txt": ROOT / "LICENSE"}
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, path in names.items():
            info = zipfile.ZipInfo(f"{SKILL.name}/{name}" if folder else name, (2027, 1, 1, 0, 0, 0))  # a fixed date, so equal files give an equal ZIP
            info.compress_type, info.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            archive.writestr(info, path.read_bytes())


def main():
    make_files.make_sheet(blank(), SKILL / "assets", "blank-tracker.xlsx", blank_rows=12)
    january, june = (json.loads((ROOT / "examples" / f).read_text(encoding="utf-8")) for f in ("goals.json", "goals-june.json"))
    with tempfile.TemporaryDirectory() as temp:
        for path in (make_files.make_doc(january, Path(temp)), make_files.make_sheet(june, Path(temp)), make_files.make_scorecard(june, Path(temp))):
            shutil.copyfile(path, ROOT / "examples" / path.name)
    (ROOT / "prompts").mkdir(exist_ok=True)
    (ROOT / "prompts" / "new-year-resolution.md").write_text(prompt(), encoding="utf-8")
    pack(ROOT / "dist" / "new-year-resolution.zip")
    pack(ROOT / "dist" / "new-year-resolution-gemini.zip", folder=False)
    print("Built the blank sheet, the samples, the prompt and the two ZIPs")


if __name__ == "__main__":
    main()
