#!/usr/bin/env python3
"""Plays a made-up person in a test chat. Prints their next message and keeps the transcript.

Usage: talk.py PERSON.json TRANSCRIPT.md            their opening message
       talk.py PERSON.json TRANSCRIPT.md REPLY.md   sends the assistant's reply, prints the answer

A person has "says", their lines in order, or "answers", what they say when the last question in the reply
mentions something. Each answer is used once. With no match they say "else".
"""
import json
import re
import sys
from pathlib import Path

person = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
log = Path(sys.argv[2])
if len(sys.argv) > 3:
    with log.open("a", encoding="utf-8") as f:
        f.write("\n**Assistant:**\n\n" + Path(sys.argv[3]).read_text(encoding="utf-8").strip() + "\n")
else:
    log.write_text(f"# {person['title']}\n", encoding="utf-8")
turn = log.read_text(encoding="utf-8").count(f"\n**{person['name']}:**\n")
GONE = "(the person has left the chat; stop here)"
if "answers" in person and turn:
    asked = re.findall(r"[^.!?\n]*[^.!\n]*\?", log.read_text(encoding="utf-8").rsplit("**Assistant:**", 1)[1])[-1:]
    used = log.with_suffix(".used.json")
    done = json.loads(used.read_text(encoding="utf-8")) if turn > 1 else []
    hit = next((i for i, (about, _) in enumerate(person["answers"]) if i not in done and asked and re.search(about, asked[0], re.I)), None)
    says = GONE if GONE in done else person["else"] if hit is None else person["answers"][hit][1]
    used.write_text(json.dumps(done + [GONE if says == person.get("last") else hit]), encoding="utf-8")
else:
    says = person["says"][turn] if turn < len(person["says"]) else GONE
with log.open("a", encoding="utf-8") as f:
    f.write(f"\n**{person['name']}:**\n\n{says}\n")
print(says)
