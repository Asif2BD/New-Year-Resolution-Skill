"""Checks for the skill, its script and the files built from it. Run: python3 -m unittest discover -s tests"""
import copy
import csv
import importlib.util
import json
import re
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "skills" / "new-year-resolution"
sys.path[:0] = [str(SKILL / "scripts"), str(ROOT / "tests"), str(ROOT / "tools")]
import build  # noqa: E402
import fake_trello  # noqa: E402
import make_files  # noqa: E402

GOALS = json.loads((ROOT / "examples" / "goals.json").read_text(encoding="utf-8"))
JUNE = json.loads((ROOT / "examples" / "goals-june.json").read_text(encoding="utf-8"))
OFFICE = all(importlib.util.find_spec(m) for m in ("openpyxl", "docx"))


def words(goals):
    """Every goal, part, trip and step, as text."""
    rows = [g for a in goals["areas"].values() for g in a] + [p for x in goals["lists"] for p in x["parts"]] + goals["trips"]
    return [make_files.item(r)["goal"] for r in rows] + [s["step"] for s in goals["steps"]]


class Format(unittest.TestCase):
    def test_skill_format(self):
        text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
        head = re.match(r"---\n(.*?)\n---\n", text, re.S)[1]
        self.assertRegex(head, r"(?m)^name: new-year-resolution$")
        self.assertLessEqual(len(re.search(r"(?m)^description: (.*)$", head)[1]), 1024)
        self.assertNotRegex(head, r"<[^>]+>")
        self.assertLess(len(text.splitlines()), 500)

    def test_named_files_exist(self):
        for page in [SKILL / "SKILL.md", *SKILL.glob("references/*.md")]:
            for name in re.findall(r"`?((?:references|scripts|assets)/[\w./-]+\.\w+)", page.read_text(encoding="utf-8")):
                self.assertTrue((SKILL / name).exists(), f"{page.name} names {name}")

    def test_readme_links(self):
        for link in re.findall(r"\]\((?!https?:)([^)#]+)\)", (ROOT / "README.md").read_text(encoding="utf-8")):
            self.assertTrue((ROOT / link).exists(), link)

    def test_versions_agree(self):
        found = {re.search(p, (ROOT / f).read_text(encoding="utf-8"))[1] for f, p in (
            ("README.md", r"version-([\d.]+)-"), ("CHANGELOG.md", r"## ([\d.]+)"),
            ("skills/new-year-resolution/SKILL.md", r"version: ([\d.]+)"), ("skill.json", r'"version": "([\d.]+)"'),
            (".claude-plugin/plugin.json", r'"version": "([\d.]+)"'), (".claude-plugin/marketplace.json", r'"version": "([\d.]+)"'))}
        self.assertEqual(len(found), 1, found)

    def test_built_files_are_current(self):
        self.assertEqual((ROOT / "prompts" / "new-year-resolution.md").read_text(encoding="utf-8"), build.prompt(), "run tools/build.py")
        here = {p.relative_to(SKILL).as_posix(): p.read_bytes() for p in SKILL.rglob("*") if p.is_file() and "__pycache__" not in p.parts}
        here["LICENSE.txt"] = (ROOT / "LICENSE").read_bytes()
        for archive, top in (("new-year-resolution.zip", "new-year-resolution/"), ("new-year-resolution-gemini.zip", "")):
            with zipfile.ZipFile(ROOT / "dist" / archive) as z:
                self.assertEqual({n: z.read(n) for n in z.namelist()}, {top + n: b for n, b in here.items()}, f"{archive}: run tools/build.py")

    def test_short_prompt_in_the_readme(self):
        short = (ROOT / "prompts" / "short-prompt.txt").read_text(encoding="utf-8")
        self.assertIn(f"```text\n{short}```", (ROOT / "README.md").read_text(encoding="utf-8"))
        self.assertLess(len(short), 3000)

    def test_every_version_says_it_is_not_asif(self):
        for name in ("skills/new-year-resolution/SKILL.md", "prompts/new-year-resolution.md", "prompts/short-prompt.txt"):
            text = (ROOT / name).read_text(encoding="utf-8")
            for needed in ("M Asif Rahman built", "not Asif", "ar.bd/contact-me", "asif.bot"):
                self.assertIn(needed, text, name)
        self.assertIn("No source, no story", (ROOT / "prompts" / "new-year-resolution.md").read_text(encoding="utf-8"))

    def test_one_line_start_comes_first(self):
        text = (ROOT / "README.md").read_text(encoding="utf-8")
        line = re.search(r"```text\n(Install and adopt this skill.*)\n```", text)
        self.assertTrue(line and len(line[1]) < 140)
        self.assertTrue(line[1].endswith(" https://proskills.md/new-year"))
        self.assertLess(line.start(), text.index("Be my New Year coach"))
        self.assertIn("raw.githubusercontent.com/Asif2BD/New-Year-Resolution-Skill/main/prompts/new-year-resolution.md", text[: text.index("It starts like this")])
        self.assertIn("If the page reached you cut off", (ROOT / "prompts/new-year-resolution.md").read_text(encoding="utf-8")[:2000])

    def test_one_small_question_at_a_time(self):
        for path in [*SKILL.rglob("*.md"), *(ROOT / "prompts").iterdir(), ROOT / "README.md", ROOT / "skill.json"]:
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"(?i)four short|[Mm]essage [1-4]\b|[Rr]ound [1-4]\b|three short (points|questions)|What went well last year", path)

    def test_never_claims_to_be_installed(self):
        page = (ROOT / "prompts" / "new-year-resolution.md").read_text(encoding="utf-8")
        self.assertIn("I can't install myself from here", page[:2500])
        self.assertIn("## Keeping the coach", page)
        self.assertNotIn("Keeping the coach", (SKILL / "SKILL.md").read_text(encoding="utf-8"), "the installed skill doesn't need it")

    def test_nothing_speaks_as_asif(self):
        for path in [*SKILL.rglob("*.md"), *(ROOT / "prompts").iterdir(), ROOT / "skill.json", *(ROOT / ".claude-plugin").glob("*.json"), ROOT / "README.md"]:
            self.assertNotRegex(path.read_text(encoding="utf-8"), r"(?i)I'm (M )?Asif|AI version of me|Asif's AI version|speak as Asif in|an AI,? built by|AI coach that Asif built|আমি (এম )?আসিফ।", path)

    def test_no_email_or_phone_anywhere(self):
        for path in ROOT.rglob("*"):
            if path.is_file() and path.suffix in {".md", ".txt", ".json", ".py", ".html", ".yml", ".mjs"} and not {".git", "node_modules"} & set(path.parts):
                text = path.read_text(encoding="utf-8")
                self.assertNotRegex(text, r"[\w.+-]+@[\w-]+\.[a-z]{2,}", path)
                self.assertNotRegex(text, r"\+\d[\d ()-]{8,}\d", path)

    def test_no_license_line_in_the_skill(self):
        head = (SKILL / "SKILL.md").read_text(encoding="utf-8").split("---")[1]
        self.assertNotIn("license", head.lower(), "ClawHub doesn't allow another license than its own in SKILL.md")

    def test_json_example_in_the_docs_works(self):
        text = (SKILL / "references" / "outputs.md").read_text(encoding="utf-8")
        self.assertEqual(make_files.check(json.loads(re.search(r"```json\n(.*?)```", text, re.S)[1])), [])


class Files(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.out = Path(temp.name)

    def test_examples_are_valid(self):
        self.assertEqual(make_files.check(GOALS) + make_files.check(JUNE), [])

    def test_mistakes_are_named(self):
        bad = copy.deepcopy(GOALS)
        bad["areas"] = dict(reversed(bad["areas"].items()))
        bad["numbers"][0]["target"] = "2,400"
        bad["checkins"][0] = "March 31"
        bad["lists"][0]["name"] = "Something else"
        self.assertEqual(len(make_files.check(bad)), 4)

    def test_anything_missing_gets_a_plain_answer(self):
        """Take out, empty or spoil every value in turn: check() names it, or the files still get made."""
        def spots(value, path=()):
            for key in (value if isinstance(value, dict) else range(len(value)) if isinstance(value, list) else ()):
                yield path + (key,)
                yield from spots(value[key], path + (key,))
        for path in spots(JUNE):
            for change in ("gone", None, "", 7, [], {}, [None]):
                bad = copy.deepcopy(JUNE)
                place = bad
                for key in path[:-1]:
                    place = place[key]
                if change == "gone":
                    del place[path[-1]]
                else:
                    place[path[-1]] = change
                with self.subTest(path=path, change=change):
                    if not make_files.check(bad):
                        make_files.make_scorecard(bad, self.out)
                        list(make_files.outline(bad))
                        with mock.patch.dict(sys.modules, {"openpyxl": None}):
                            make_files.make_sheet(bad, self.out)
                        if OFFICE:
                            make_files.make_sheet(bad, self.out)
        for bad in (None, [], "goals", {}):
            self.assertTrue(make_files.check(bad))

    def test_missing_step_goal_and_months(self):
        bad = copy.deepcopy(JUNE)
        del bad["steps"][0]["step"], bad["numbers"][0]["goal"]
        self.assertEqual(make_files.check(bad), ["steps, line 1: “step” is missing or empty", "numbers, line 1: “goal” is missing or empty"])
        fine = copy.deepcopy(JUNE)
        fine["numbers"][0]["months"] = None
        self.assertEqual(make_files.check(fine), [])

    @unittest.skipUnless(OFFICE, "needs openpyxl and python-docx")
    def test_sheet_never_holds_a_formula_from_the_goals(self):
        import openpyxl
        bad = copy.deepcopy(JUNE)
        bad["resolution"] = bad["areas"]["Health"][0] = bad["numbers"][0]["goal"] = bad["numbers"][0]["unit"] = bad["trips"][0] = "=1+1"
        book = openpyxl.load_workbook(make_files.make_sheet(bad, self.out))
        found = [c for sheet in book for row in sheet.iter_rows() for c in row if c.value == "=1+1"]
        self.assertEqual(len(found), 5)
        self.assertEqual({c.data_type for c in found}, {"s"})

    def test_markdown_and_csv_without_office_tools(self):
        with mock.patch.dict(sys.modules, {"docx": None, "openpyxl": None}):
            doc, sheets = make_files.make_doc(JUNE, self.out), make_files.make_sheet(JUNE, self.out)
        page = doc.read_text(encoding="utf-8")
        for text in words(JUNE):
            self.assertIn(text, page)
        self.assertIn("- [x] Get 2 references", page)
        self.assertEqual(len(sheets), 4)

    def test_csv_never_holds_a_formula(self):
        bad = copy.deepcopy(GOALS)
        bad["areas"]["Health"] = ["=1+1"]
        with mock.patch.dict(sys.modules, {"openpyxl": None}):
            self.assertIn("'=1+1", make_files.make_sheet(bad, self.out)[0].read_text(encoding="utf-8-sig"))

    def test_doc_shows_the_latest_number(self):
        line = make_files.number_line(JUNE["numbers"][0])
        self.assertIn("£1,300 in Jun, £2,400 by December 31", line)
        self.assertNotIn(" in ", make_files.number_line(GOALS["numbers"][0]))

    def test_csv_keeps_empty_cells_empty(self):
        with mock.patch.dict(sys.modules, {"openpyxl": None}):
            for sheet in make_files.make_sheet(JUNE, self.out):
                with sheet.open(encoding="utf-8-sig", newline="") as f:
                    self.assertNotIn("'", [cell for row in csv.reader(f) for cell in row], sheet.name)

    @unittest.skipUnless(OFFICE, "needs openpyxl and python-docx")
    def test_word_and_excel_hold_every_goal(self):
        import docx
        import openpyxl
        page = "\n".join(p.text for p in docx.Document(make_files.make_doc(JUNE, self.out)).paragraphs)
        for text in words(JUNE):
            self.assertIn(text, page)
        book = openpyxl.load_workbook(make_files.make_sheet(JUNE, self.out))
        self.assertEqual(book.sheetnames, ["Goals", "Monthly", "Travel", "Check-ins"])
        cells = {str(c) for sheet in book for row in sheet.iter_rows(values_only=True) for c in row}
        steps = {s["step"] for s in JUNE["steps"]}
        self.assertEqual([w for w in words(JUNE) if w not in cells and w not in steps], [])
        self.assertEqual(book["Monthly"]["K4"].value, 1300)

    def test_scorecard_cannot_be_broken_by_a_goal(self):
        bad = copy.deepcopy(GOALS)
        bad["areas"]["Health"] = ["Run </script><script>alert(1)</script>"]
        page = make_files.make_scorecard(bad, self.out).read_text(encoding="utf-8")
        data = re.search(r'<script id="data" type="application/json">(.*?)</script>', page, re.S)[1]
        self.assertEqual(json.loads(data), bad)

    def test_amounts(self):
        self.assertEqual(make_files.amount(2400, "£"), "£2,400")
        self.assertEqual(make_files.amount(8, "weeks"), "8 weeks")
        self.assertEqual(make_files.amount(5, None), "5")


class StandIn(unittest.TestCase):
    """The stand-in has to refuse what Trello's own tools refuse, or the test chats prove nothing."""

    def setUp(self):
        self.s = fake_trello.new_state()
        self.board = self.call("trelloWriteBoard", action="create", workspaceId=self.s["workspaces"][0]["id"], name="My Goals")

    def call(self, tool, **args):
        return fake_trello.call(self.s, tool, args)

    def test_free_plan_and_wrong_arguments(self):
        row = self.call("trelloReadList", action="list_by_board", boardId=self.board["id"])["lists"][0]
        card = self.call("trelloWriteCard", action="create", listId=row["id"], name="Yearly Goals 2027")
        items = self.call("trelloWriteChecklist", action="create", cardId=card["id"], name="Work")
        for tool, args in (
            ("trelloWriteChecklist", {"action": "add_item", "checklistId": items["id"], "text": "x", "due": "2027-06-30T09:00:00.000Z"}),
            ("trelloWriteCard", {"action": "create", "listId": row["id"], "name": "x", "description": "x"}),
            ("trelloWriteCard", {"action": "create", "listId": row["id"], "name": "x", "due": "2027-06-30"}),
            ("trelloWriteCard", {"action": "create", "listId": row["id"], "name": "x", "dueReminder": 1440}),
            ("trelloWriteCard", {"action": "delete", "cardId": card["id"]}),
            ("trelloWriteChecklist", {"action": "create", "cardId": card["url"], "name": "Health"}),
        ):
            with self.assertRaises(fake_trello.Refused, msg=args):
                self.call(tool, **args)

    def test_a_lost_answer_still_did_the_work(self):
        self.s["fail_once"] = "trelloWriteList.create"
        with self.assertRaises(fake_trello.Refused):
            self.call("trelloWriteList", action="create", boardId=self.board["id"], name="Check-ins")
        names = [x["name"] for x in self.call("trelloReadList", action="list_by_board", boardId=self.board["id"])["lists"]]
        self.assertEqual(names.count("Check-ins"), 1)

    def test_arguments_in_the_trello_notes_exist(self):
        text = (SKILL / "references" / "trello.md").read_text(encoding="utf-8")
        for tool, actions, args in re.findall(r"(?m)^\| [^|]+ \| `(trello\w+)` ([^|]+) \| ([^|]+) \|$", text):
            for action in re.findall(r"`([a-z_]+)`", actions):
                if action in fake_trello.TOOLS[tool]:
                    need, may = fake_trello.TOOLS[tool][action]
                    self.assertTrue(set(need) <= set(re.findall(r"`(\w+)`", args)), (tool, action))


if __name__ == "__main__":
    unittest.main()
