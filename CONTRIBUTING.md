# Contributing

Thanks for helping! The most useful thing you can send is a chat where the coach got something wrong.

## Ways to help

- **Report a problem.** Say which AI you used, what it said and what it should have said. Please take your own goals, amounts and names out first.
- **Try it on another AI.** Tell us what worked and what didn't on ChatGPT, Gemini, Copilot or anything else.
- **Fix a step that changed.** App menus move. Link the app's own page that shows the new one.

## Ground rules

- **For everybody.** No country, religion, job or family is assumed, and nobody's real goals go into examples or tests. Use made-up people.
- **Free stays enough.** Nothing in the skill may need a paid plan of Trello or an AI.
- **Ask before writing** in someone's account, and never ask for a password or a code.
- **Six areas, one page.** New features shouldn't make the conversation longer.
- **Plain words.** Short sentences, no jargon.

## Making a change

1. Open an issue that says what should change and why, unless it's a typo.
2. Edit the files in `skills/new-year-resolution/`. That folder is the source of the long prompt and the ZIPs.
3. Changed how the coach asks or writes? Check `prompts/short-prompt.txt` too, and copy it into the README.
4. Build and test:

   ```bash
   python3 -m pip install openpyxl python-docx
   python3 tools/build.py
   python3 -m unittest discover -s tests
   ```

5. Add a line to `CHANGELOG.md`, and open a pull request that closes the issue.

[tests/README.md](tests/README.md) says how to try the skill on the made-up people.
