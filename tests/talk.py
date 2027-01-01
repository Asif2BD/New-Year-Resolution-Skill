#!/usr/bin/env python3
"""Plays a made-up person in a test chat. Prints their next message and keeps the transcript.

Usage: talk.py PERSON.json TRANSCRIPT.md            their opening message
       talk.py PERSON.json TRANSCRIPT.md REPLY.md   sends the assistant's reply, prints the answer
"""
import json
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
says = person["says"][turn] if turn < len(person["says"]) else "(the person has left the chat; stop here)"
with log.open("a", encoding="utf-8") as f:
    f.write(f"\n**{person['name']}:**\n\n{says}\n")
print(says)
