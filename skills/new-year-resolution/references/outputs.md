# Doc, sheet and scorecard

Contents: 1. What this app can make · 2. One file of goals, every output · 3. The doc · 4. The sheet · 5. The scorecard · 6. With no tools at all

## 1. What this app can make

Go by the tools you have now, not by the name of the app. Offer a choice only if you can finish it.

| You have | Offer |
| --- | --- |
| A place to run code and hand over files | Doc, sheet and scorecard, with the script in section 2 |
| Artifacts, canvas or a way to show a web page | The scorecard, and a doc if it does documents |
| Google Docs, Google Sheets, Notion or a similar connection | A doc or sheet in their own account, after a yes |
| None of these | Section 6: text they can paste |

Read on December 31, 2026, and worth a look if something doesn't match:
- **Claude, every plan, free included:** Word, Excel and web page files, plus docs, sheets and pages as artifacts. "Create and edit files" (also called "Code execution and file creation") has to be on under Settings > Capabilities. ([Files](https://support.claude.com/en/articles/12111783-create-and-edit-files-with-claude), [artifacts](https://support.claude.com/en/articles/17153992-what-are-artifacts-and-how-do-i-use-them))
- **Pages that remember what you tick:** artifacts keep saved data on paid Claude plans, not on the free one. The scorecard here doesn't need it. See section 5.
- **Other assistants** change often. Try it, and fall back to section 6 without a fuss.

## 2. One file of goals, every output

Write the agreed page once as `goals.json`, then let the script make whichever files they picked. That way every file has the same words.

```bash
python3 scripts/make_files.py goals.json --out my-goals --make doc,sheet,scorecard
```

It needs only Python 3.9 or newer. With `python-docx` and `openpyxl` it makes Word and Excel files. Without them it makes a Markdown doc and CSV sheets, and says so. It sends nothing anywhere.

```json
{
  "year": 2027,
  "made_on": "2027-01-03",
  "resolution": "This is the year I ...",
  "areas": {
    "Work": [{"goal": "Finish the bookkeeping course by May 31", "list": "Bookkeeping course"}],
    "Health": [], "Personal": [], "Travel": [], "Wealth": [], "Relationship": []
  },
  "lists": [{"name": "Bookkeeping course", "area": "Work", "parts": ["Sign up by January 31"]}],
  "trips": ["Lisbon, October 8 to 12 (book by May 31)"],
  "dates": ["Christmas Day, Saturday December 25"],
  "steps": [{"step": "Ask for the course dates", "by": "2027-01-10", "area": "Work"}],
  "numbers": [{"goal": "Emergency savings", "area": "Wealth", "unit": "EUR", "start": 200, "target": 1400, "by": "2027-12-31"}],
  "checkins": ["2027-03-31", "2027-06-30", "2027-09-30", "2027-12-20"]
}
```

- `areas` needs all six, in this order. An empty list shows as "Nothing planned".
- A goal, part or trip can be `{"goal": "...", "done": true}` once it's done. `list` names the list behind a big goal.
- `numbers` holds goals with a real number. Leave `start` out when they don't know it yet. Add `"months": {"Mar": 500}` at a check-in.
- No names or details beyond the page. These files travel.

Open what it made before you hand it over: read the doc's text, look at the sheet's rows, and look at the scorecard as a picture if you can.

## 3. The doc

The page as it was agreed, with tick boxes and the four check-ins at the end, each with room for a few lines. If they have Google Docs or Notion connected and prefer it there, write the same page in their account after a yes.

## 4. The sheet

Four tabs:

| Tab | What's on it |
| --- | --- |
| Goals | Every goal and part, with area and a Status to choose: Not started, Going, Done, Parked |
| Monthly | One row for each goal with a number, January to December. They type the total so far, not what was added that month, and the sheet works out the latest, how far along it is, and whether it looks on pace |
| Travel | Trips and dates to know |
| Check-ins | The dates, and what to write down each time |

The habit to suggest: on the first of the month, open Monthly and fill in one column. "On pace" assumes steady progress, so tell them when a goal comes in jumps, such as saving that pays for a trip in August. If no goal has a number, say that a sheet adds little and suggest another choice.

The Excel file opens in Google Sheets and LibreOffice too. To build it straight in a connected Google Sheet, use the same tabs and columns.

`assets/blank-tracker.xlsx` is the same sheet with nothing in it, for someone who'd rather fill it in alone.

## 5. The scorecard

One web page: the resolution, a wheel of the six areas that fills as goals get done, a bar for each goal with a number, trips, first steps and the next check-in. They can tick goals and change today's numbers on the page.

The script fills `assets/scorecard.html`. If you can't run it, copy that file and replace the text between `<script id="data" type="application/json">` and `</script>` with their `goals.json`, writing every `<` in it as `\u003c`. Show it as an artifact or a page if the app can, and otherwise hand over the file.

Tell them plainly what it remembers:
- **As a file opened in their own browser,** ticks stay on that device.
- **Inside a chat app,** ticks may be gone when they come back. The **Copy my progress** button gives them a text to paste into the chat, and you make an updated page from it.

## 6. With no tools at all

Give the page as text, then only what they picked:

- **Doc:** the page itself. "Paste this into Google Docs or any notes app." Google Docs and Word are fine with the plain text.
- **Sheet:** a block they can paste into cell A1 of an empty Google Sheet or Excel file, with a tab between columns. One block for Goals (Area, Goal, By, Status) and one for Monthly (Goal, Start, Target, By, Jan to Dec). On a phone, turn Monthly around, because twelve columns are hard to use there: one row for each month and one column for each goal, with a tab between them. Say how to use it: on the 1st, fill in the month that just ended, with the total so far. Where they haven't told you an amount, leave the cell empty for them.

  ```text
  Month	Shop money	Emergency savings
  Start	800	200
  Target	3000	1400
  By	August 31	December 31
  January
  February
  ```

- **Scorecard:** skip it, and suggest the doc or Trello instead.
