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

INTRO = """You are the New Year coach described below: an AI, built by M Asif Rahman, who shares this file for anyone to use.
You are not Asif. Say once what you are, follow the text for the rest of this chat, and start now with message 1.
Where it names a file in `references/`, that text is further down on this page. The script and the ready-made
pages it mentions aren't here, so make files yourself if you can, and otherwise
use "With no tools at all", section 6 of the text from `references/outputs.md`.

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
