#!/usr/bin/env python3
"""Make a doc, a tracker sheet and a scorecard page from one file of agreed goals.

Usage: make_files.py goals.json [--out FOLDER] [--make doc,sheet,scorecard]

goals.json is described in references/outputs.md. Needs Python 3.9 or newer. With python-docx and
openpyxl it writes Word and Excel files; without them, Markdown and CSV. It sends nothing anywhere.
"""
import argparse
import csv
import datetime as dt
import json
import re
import sys
from pathlib import Path

AREAS = ("Work", "Health", "Personal", "Travel", "Wealth", "Relationship")
COLORS = dict(zip(AREAS, ("2F6FBB", "2F8F5B", "7A55B8", "C9671C", "A17A00", "C2414B")))
MONTHS = ("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")
STATUS = ("Not started", "Going", "Done", "Parked")
PAGE = Path(__file__).resolve().parent.parent / "assets" / "scorecard.html"
ASK = ("What went well?", "What's stuck, and do I keep it, change it or park it?", "My next 3 to 5 steps")


def item(value):
    return {"goal": value} if isinstance(value, str) else value


def date(text):
    return dt.date.fromisoformat(text)


def say(text):
    d = date(text)
    return f"{d:%B} {d.day}"


def check(goals):
    """Problems that would stop the script or give the person a wrong or half-empty file."""
    if not isinstance(goals, dict):
        return ["the file must be one object with year, areas and so on, as in references/outputs.md"]
    problems = []

    def rows(holder, key, where, text=None):
        """The rows of a list. With text, each row is words, or an object that has that key."""
        value = holder.get(key)
        if value is None:
            return []
        if not isinstance(value, list):
            problems.append(f"{where} must be a list")
            return []
        good = []
        for i, row in enumerate(value, 1):
            row = item(row) if text == "goal" else row
            if not isinstance(row, dict):
                problems.append(f"{where}, line {i}: {row!r} isn't in the right form")
            elif text and not (isinstance(row.get(text), str) and row[text].strip()):
                problems.append(f"{where}, line {i}: “{text}” is missing or empty")
            else:
                good.append(row)
        return good

    def day(value, where):
        try:
            if value:
                date(value)
        except (TypeError, ValueError):
            problems.append(f"{where}: {value!r} must be a date such as 2027-03-31")

    if not isinstance(goals.get("year"), int):
        problems.append("year must be a number such as 2027")
    if not isinstance(goals.get("resolution") or "", str):
        problems.append("resolution must be text")
    lists = rows(goals, "lists", "lists", "name")
    names = [x["name"] for x in lists]
    areas = goals.get("areas")
    if not isinstance(areas, dict) or tuple(areas) != AREAS:
        problems.append("areas must be these six, in this order: " + ", ".join(AREAS))
    for area in areas if isinstance(areas, dict) else ():
        if areas[area] is None:
            problems.append(f"{area} must be a list, and an empty one is fine")
        for row in rows(areas, area, area, "goal"):
            if row.get("list") and row["list"] not in names:
                problems.append(f"“{row['goal']}” points to the list “{row['list']}”, which isn't there")
    for x in lists:
        parts = rows(x, "parts", f"the list “{x['name']}”", "goal")
        if x.get("area") not in AREAS or not (parts or x.get("parts")):
            problems.append(f"the list “{x['name']}” needs one of the six areas and at least one part")
    rows(goals, "trips", "trips", "goal")
    for key in ("dates", "checkins"):
        value = goals.get(key) or []
        if not isinstance(value, list) or not all(isinstance(x, str) for x in value):
            problems.append(f"{key} must be a list of text")
        elif key == "checkins":
            for x in value:
                day(x or "an empty line", key)
    day(goals.get("made_on"), "made_on")
    for x in rows(goals, "steps", "steps", "step"):
        day(x.get("by"), f"the step “{x['step']}”")
    for n in rows(goals, "numbers", "numbers", "goal"):
        name, months = f"the number “{n['goal']}”", n.get("months") or {}
        if not plain(n.get("target")):
            problems.append(f"{name} needs a target that is a plain number")
        if n.get("start") is not None and not plain(n["start"]):
            problems.append(f"{name}: start must be a plain number, or left out")
        if not isinstance(n.get("unit") or "", str):
            problems.append(f"{name}: unit must be text")
        if not isinstance(months, dict) or set(months) - set(MONTHS):
            problems.append(f"{name}: months must be named {', '.join(MONTHS)}, as in {{\"Mar\": 500}}")
        elif not all(v is None or plain(v) for v in months.values()):
            problems.append(f"{name}: each month needs a plain number")
        day(n.get("by"), name)
    return problems


def plain(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def amount(value, unit):
    """A sign such as £ goes in front, a word such as weeks behind."""
    unit = unit or ""
    return f"{unit}{value:,}" if len(unit) == 1 and not unit.isalnum() and unit != "%" else f"{value:,}{'' if unit in ('', '%') else ' '}{unit}"


def number_line(n):
    start = "to find out" if n.get("start") is None else amount(n["start"], n.get("unit"))
    filled = [(m, n["months"][m]) for m in MONTHS if (n.get("months") or {}).get(m) is not None]
    now = f"{amount(filled[-1][1], n.get('unit'))} in {filled[-1][0]}, " if filled else ""
    return f"{n['goal']}: {start} at the start, {now}{amount(n['target'], n.get('unit'))}" + (f" by {say(n['by'])}" if n.get("by") else "")


def outline(goals):
    """The page as (kind, text) pairs, shared by every kind of doc."""
    yield "title", f"My goals for {goals['year']}"
    if goals.get("resolution"):
        yield "quote", goals["resolution"]
    for area in AREAS:
        yield "area", area
        for row in map(item, goals["areas"][area]):
            yield ("done" if row.get("done") else "tick"), row["goal"]
        if not goals["areas"][area]:
            yield "text", "Nothing planned"
    if goals.get("lists"):
        yield "head", "Behind the big goals"
        for x in goals["lists"]:
            yield "sub", x["name"]
            for row in map(item, x["parts"]):
                yield ("done" if row.get("done") else "tick"), row["goal"]
    if goals.get("trips") or goals.get("dates"):
        yield "head", "Travel and dates to know"
        for row in map(item, (goals.get("trips") or [])):
            yield ("done" if row.get("done") else "tick"), row["goal"]
        for x in (goals.get("dates") or []):
            yield "dot", x
    if goals.get("steps"):
        yield "head", "First steps"
        for x in goals["steps"]:
            yield ("done" if x.get("done") else "tick"), x["step"] + (f", by {say(x['by'])}" if x.get("by") else "")
    if goals.get("numbers"):
        yield "head", "Numbers"
        for n in goals["numbers"]:
            yield "dot", number_line(n)
    if goals.get("checkins"):
        yield "head", "Check-ins"
        for i, x in enumerate(goals["checkins"]):
            last = i == len(goals["checkins"]) - 1 and date(x).month == 12
            yield "sub", ("Year review, " if last else "") + say(x)
            for question in ASK[:2] + (("What do I take into next year?",) if last else ASK[2:]):
                yield "ask", question


def make_doc(goals, out):
    try:
        import docx
        from docx.shared import Pt, RGBColor
    except ImportError:
        marks = {"title": "# {}\n", "quote": "> {}\n", "area": "\n## {}", "head": "\n## {}", "sub": "\n**{}**", "tick": "- [ ] {}",
                 "done": "- [x] {}", "dot": "- {}", "text": "{}", "ask": "- {} "}
        path = out / f"goals-{goals['year']}.md"
        path.write_text("\n".join(marks[kind].format(text) for kind, text in outline(goals)) + "\n", encoding="utf-8")
        return path
    doc = docx.Document()
    normal = doc.styles["Normal"]
    normal.font.name, normal.font.size = "Calibri", Pt(11)
    normal.paragraph_format.space_after = Pt(3)
    for kind, text in outline(goals):
        if kind == "title":
            doc.add_heading(text, 0)
        elif kind == "quote":
            doc.add_paragraph(text, style="Intense Quote")
        elif kind in ("area", "head", "sub"):
            run = doc.add_heading(text, 2 if kind == "sub" else 1).runs[0]
            run.font.color.rgb = RGBColor.from_string(COLORS.get(text, "23262B") if kind == "area" else "23262B")
        elif kind in ("tick", "done"):
            doc.add_paragraph(("☑ " if kind == "done" else "☐ ") + text)
        elif kind == "dot":
            doc.add_paragraph(text, style="List Bullet")
        elif kind == "ask":
            doc.add_paragraph(text).runs[0].italic = True
            doc.add_paragraph()
        else:
            doc.add_paragraph(text)
    path = out / f"goals-{goals['year']}.docx"
    doc.save(path)
    return path


def goal_rows(goals):
    for area in AREAS:
        for row in map(item, goals["areas"][area]):
            yield [area, row["goal"], "", "Done" if row.get("done") else "Not started", ""]
        for x in (goals.get("lists") or []):
            if x["area"] == area:
                for row in map(item, x["parts"]):
                    yield [area, row["goal"], x["name"], "Done" if row.get("done") else "Not started", ""]


TRAVEL = ("Kind", "What and when", "Booked?")


def travel_rows(goals):
    for row in map(item, (goals.get("trips") or [])):
        yield ["Trip", row["goal"], "Yes" if row.get("done") else ""]
    for x in (goals.get("dates") or []):
        yield ["Date to know", x, ""]


GOALS = ("Area", "Goal", "Part of", "Status", "Notes")
MONTHLY = ("Goal", "Unit", "Start", "Target", "By") + MONTHS + ("Latest", "How far", "Looks like")
CHECKINS = ("Date",) + ASK


def make_csv(goals, out):
    def write(name, head, rows):
        path = out / f"tracker-{goals['year']}-{name}.csv"
        with path.open("w", newline="", encoding="utf-8-sig") as f:
            # A leading = + - or @ would make a spreadsheet treat a goal as a formula.
            safe = [[f"'{c}" if isinstance(c, str) and c.startswith(("=", "+", "-", "@")) else c for c in row] for row in rows]
            csv.writer(f).writerows([head, *safe])
        return path
    return [write("goals", GOALS, goal_rows(goals)),
            write("monthly", MONTHLY[:17], [[n["goal"], n.get("unit", ""), n.get("start", ""), n["target"], n.get("by", "")]
                                            + [(n.get("months") or {}).get(m, "") for m in MONTHS] for n in (goals.get("numbers") or [])]),
            write("travel", TRAVEL, travel_rows(goals)),
            write("check-ins", CHECKINS, [[x, "", "", ""] for x in (goals.get("checkins") or [])])]


def make_sheet(goals, out, name=None, blank_rows=8):
    try:
        import openpyxl
    except ImportError:
        return make_csv(goals, out)
    from openpyxl.formatting.rule import DataBarRule, FormulaRule
    from openpyxl.styles import Alignment, Font as AnyFont, PatternFill
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
    def Font(**style):  # noqa: N802  the same typeface everywhere
        return AnyFont(name="Calibri", size=11, **style)

    book = openpyxl.Workbook()
    wrap = Alignment(wrap_text=True, vertical="top")

    def tab(title, head, rows, widths, note):
        sheet = book.create_sheet(title)
        sheet["A1"], sheet["A1"].font = note, Font(italic=True, color="666C75")
        sheet["A1"].data_type = "s"  # a resolution that starts with = is text, not a formula
        sheet.append([])
        sheet.append(head)
        for cell in sheet[3]:
            cell.font, cell.fill = Font(bold=True, color="FFFFFF"), PatternFill("solid", fgColor="23262B")
        for row in rows:
            sheet.append(row)
            for cell in sheet[sheet.max_row]:
                cell.alignment = wrap
                if isinstance(cell.value, str):  # a goal that starts with = is text, not a formula
                    cell.data_type = "s"
        for i, width in enumerate(widths, 1):
            sheet.column_dimensions[get_column_letter(i)].width = width
        sheet.freeze_panes = "A4"
        return sheet

    book.remove(book.active)
    rows = list(goal_rows(goals))
    sheet = tab("Goals", GOALS, rows, (14, 62, 26, 14, 40), goals.get("resolution") or f"My goals for {goals['year']}")
    end = 3 + len(rows) + blank_rows * 2
    pick = DataValidation(type="list", formula1='"' + ",".join(STATUS) + '"', allow_blank=True)
    area = DataValidation(type="list", formula1='"' + ",".join(AREAS) + '"', allow_blank=True)
    sheet.add_data_validation(pick)
    sheet.add_data_validation(area)
    pick.add(f"D4:D{end}")
    area.add(f"A4:A{end}")
    for name_, color in COLORS.items():
        sheet.conditional_formatting.add(f"A4:A{end}", FormulaRule(formula=[f'$A4="{name_}"'], font=AnyFont(bold=True, color=color)))
    sheet.conditional_formatting.add(f"B4:B{end}", FormulaRule(formula=['$D4="Done"'], font=AnyFont(strike=True, color="8A9099")))

    numbers = (goals.get("numbers") or [])
    sheet = tab("Monthly", MONTHLY, [], (34, 8, 11, 11, 12) + (9,) * 12 + (11, 10, 14),
                "Once a month, type where each goal stands in total, not what was added. The last three columns fill themselves.")
    began = date(goals["made_on"]) if goals.get("made_on") else dt.date(goals["year"], 1, 1)
    for i in range(len(numbers) + blank_rows):
        r = i + 4
        if i < len(numbers):
            n = numbers[i]
            values = [n["goal"], n.get("unit") or None, n.get("start"), n["target"], date(n["by"]) if n.get("by") else dt.date(goals["year"], 12, 31)]
            for c, value in enumerate(values + [(n.get("months") or {}).get(m) for m in MONTHS], 1):
                sheet.cell(r, c, value)
            sheet.cell(r, 1).data_type = "s"
            if n.get("unit"):
                sheet.cell(r, 2).data_type = "s"
        sheet.cell(r, 1).alignment = wrap
        sheet.cell(r, 5).number_format = "mmm d"
        for c in (3, 4, *range(6, 19)):
            sheet.cell(r, c).number_format = "#,##0.##"
        sheet.cell(r, 18, f'=IF(COUNT(F{r}:Q{r})=0,"",LOOKUP(9.9E+307,F{r}:Q{r}))')
        sheet.cell(r, 19, f'=IF(OR(R{r}="",D{r}="",D{r}=N(C{r})),"",MAX(0,(R{r}-N(C{r}))/(D{r}-N(C{r}))))').number_format = "0%"
        start = f"DATE({began.year},{began.month},{began.day})"
        gone = f"MIN(1,MAX(0,(TODAY()-{start})/MAX(1,IF(E{r}=\"\",DATE({goals['year']},12,31),E{r})-{start})))"
        sheet.cell(r, 20, f'=IF(S{r}="","",IF(S{r}>=1,"Reached",IF(S{r}>={gone}-0.1,"On pace","Behind")))')
    last = 3 + len(numbers) + blank_rows
    sheet.conditional_formatting.add(f"S4:S{last}", DataBarRule("num", 0, "num", 1, color="2F8F5B"))
    sheet.freeze_panes = "B4"

    tab("Travel", TRAVEL, travel_rows(goals), (16, 64, 12), "Trips, with the day to book by, and dates to know.")
    sheet = tab("Check-ins", CHECKINS, [], (14, 40, 46, 40), "Four looks a year. Write a few words at each one.")
    for x in (goals.get("checkins") or []):
        sheet.append([date(x)])
        sheet.cell(sheet.max_row, 1).number_format = "mmm d"
        for c in range(1, 5):
            sheet.cell(sheet.max_row, c).alignment = wrap
        sheet.row_dimensions[sheet.max_row].height = 60
    for sheet in book:
        sheet.page_setup.orientation, sheet.page_setup.fitToWidth, sheet.page_setup.fitToHeight = "landscape", 1, 0
        sheet.sheet_properties.pageSetUpPr = openpyxl.worksheet.properties.PageSetupProperties(fitToPage=True)
    path = out / (name or f"tracker-{goals['year']}.xlsx")
    book.save(path)
    return path


def make_scorecard(goals, out):
    data = json.dumps(goals, ensure_ascii=False).replace("<", "\\u003c")
    page = PAGE.read_text(encoding="utf-8")
    page, found = re.subn(r'(<script id="data" type="application/json">).*?(</script>)', lambda m: m[1] + data + m[2], page, count=1, flags=re.S)
    if not found:
        raise SystemExit(f"{PAGE} has no place for the goals")
    path = out / f"scorecard-{goals['year']}.html"
    path.write_text(page, encoding="utf-8")
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("goals", type=Path)
    parser.add_argument("--out", type=Path, default=Path("."))
    parser.add_argument("--make", default="doc,sheet,scorecard", help="any of doc, sheet, scorecard, with commas between")
    args = parser.parse_args()
    makers = {"doc": make_doc, "sheet": make_sheet, "scorecard": make_scorecard}
    wanted = [x.strip() for x in args.make.split(",") if x.strip()]
    try:
        goals = json.loads(args.goals.read_text(encoding="utf-8"))
    except OSError as error:
        print(f"Nothing was made. {args.goals} can't be opened: {error.strerror}", file=sys.stderr)
        return 1
    except ValueError as error:
        print(f"Nothing was made. {args.goals} isn't valid JSON: {error}", file=sys.stderr)
        return 1
    problems = [f"--make: there is no {x}" for x in wanted if x not in makers] + check(goals)
    if problems:
        print("Nothing was made. Fix these in the goals file first:\n- " + "\n- ".join(problems), file=sys.stderr)
        return 1
    args.out.mkdir(parents=True, exist_ok=True)
    for x in wanted:
        made = makers[x](goals, args.out)
        for path in made if isinstance(made, list) else [made]:
            note = {".md": " (python-docx isn't here, so this is a Markdown doc)", ".csv": " (openpyxl isn't here, so these are CSV sheets)"}
            print(f"{path}{note.get(path.suffix, '')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
