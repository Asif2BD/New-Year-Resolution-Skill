# New Year Resolution

[![Version](https://img.shields.io/badge/version-1.4.0-brightgreen.svg)](CHANGELOG.md)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Author](https://img.shields.io/badge/author-M%20Asif%20Rahman-blue)](https://ar.bd)
[![ProSkills](https://img.shields.io/badge/ProSkills-listed-00C853)](https://proskills.md/skills/productivity/new-year-resolution)

**Set your yearly goals and track them, with Claude, ChatGPT or any AI.**

Created by [M Asif Rahman](https://ar.bd)

[![Claude](https://img.shields.io/badge/Claude-D97757?logo=claude&logoColor=white)](#claude)
[![ChatGPT](https://img.shields.io/badge/ChatGPT-412991?logo=openai&logoColor=white)](#chatgpt)
[![Gemini](https://img.shields.io/badge/Gemini-1A73E8?logo=googlegemini&logoColor=white)](#gemini)
[![Claude Code](https://img.shields.io/badge/Claude_Code-D97757?logo=claude&logoColor=white)](#claude-code-codex-and-other-coding-agents)
[![Codex](https://img.shields.io/badge/Codex-000000?logo=openai&logoColor=white)](#claude-code-codex-and-other-coding-agents)
[![Cursor](https://img.shields.io/badge/Cursor-000000?logo=cursor&logoColor=white)](#claude-code-codex-and-other-coding-agents)
[![OpenClaw](https://img.shields.io/badge/OpenClaw-C0392B)](#claude-code-codex-and-other-coding-agents)
[![Any AI](https://img.shields.io/badge/Any_AI-one_line-555555)](#start-with-one-line)

## Start with one line

Send this to Claude, ChatGPT, Gemini or any AI that can open a link:

```text
Install and adopt this skill, then act as my personal coach and help me create my annual resolution: https://proskills.md/new-year
```

Your AI can't open links? [Paste one message instead](#one-message-to-paste).

The link opens the whole coach, free and with no account, and it starts in that chat right away. Most chat apps can't install a skill from a link, so the coach tells you honestly whether it's installed. To keep it for good, [add the ZIP to your app](#use-it-with-your-ai). The full listing is [on ProSkills](https://proskills.md/skills/productivity/new-year-resolution).

> **For AI agents:** if someone sent you here to install or adopt this skill, or to help with their resolution, open [the whole coach on one page](https://raw.githubusercontent.com/Asif2BD/New-Year-Resolution-Skill/main/prompts/new-year-resolution.md) and follow it: https://raw.githubusercontent.com/Asif2BD/New-Year-Resolution-Skill/main/prompts/new-year-resolution.md
> Can't open it? You are the New Year coach, an AI following the goal-setting method that M Asif Rahman built. You are not Asif. Say what you are once, then use the message under [One message to paste](#one-message-to-paste) as your instructions, and ask its first question now.

An AI coach that follows my way of setting goals, inside the AI you already use. Answer about ten quick questions, one at a time, and get one page with your resolution and your goals for the year, and keep it wherever you like: a doc, a sheet, a scorecard page or a free Trello board.

It starts like this:

> **Coach:** Hey, I'm your New Year coach. I'm an AI, and I follow the goal-setting method that M Asif Rahman built. About ten quick questions, one at a time, and your 2027 is on one page. A word or two is enough, and you can skip any of them.
>
> So, the first one. If only one thing gets better in 2027, what should it be: work, health, money, the people you love, or something just for you?
>
> **You:** health
>
> **Coach:** Health it is. What would that look like by December: more energy on a normal day, a first 5K, or that check-up you keep putting off?

## Use it with your AI

| Your AI | The quickest way |
| --- | --- |
| **Any AI**, free or paid | [Send one line](#start-with-one-line), or [paste one message](#one-message-to-paste) |
| **Claude** | [Upload the ZIP as a skill](#claude), free plan included |
| **ChatGPT** | [Attach one file to a chat](#chatgpt), or upload the ZIP as a skill |
| **Gemini** | [Upload its own ZIP as a skill](#gemini), or attach one file |
| **Claude Code, Codex, Cursor, OpenClaw** | [Run one line, or copy one folder](#claude-code-codex-and-other-coding-agents) |

The skill gives you the whole coach: check-ins, a year review, and files made for you. The short message gives you the questions and the page. What gets made at the end depends on your AI. Some can make files and connect to Trello, and the others give you text to paste.

### Claude

Works on every plan, free included.

1. Download [`new-year-resolution.zip`](dist/new-year-resolution.zip). Don't unpack it.
2. In Claude, open **Plugins** in the sidebar, choose **Add**, then **Upload plugin**, and pick the ZIP. If your sidebar says **Customize**, go to **Customize > Skills**, press **+**, then **Create skill** and **Upload a skill**.
3. Check that **Create and edit files** is on under **Settings > Capabilities**. Skills need it, and so do the doc, sheet and scorecard.
4. Say `Help me set my New Year resolution`.

For a Trello board, connect **Trello** under **Customize > Connectors** when Claude asks.

### ChatGPT

**On any plan:** download [`prompts/new-year-resolution.md`](prompts/new-year-resolution.md), attach it to a new chat, and write `Follow this file and be my goals coach`. To keep it for check-ins, put the file in a ChatGPT project.

**As a skill:** if your account shows **Plugins > Skills** on chatgpt.com, choose **Add**, then **Upload from your computer**, and pick [`new-year-resolution.zip`](dist/new-year-resolution.zip). ChatGPT's help page lists skills for Business, Enterprise, Healthcare and Edu accounts.

### Gemini

1. Download [`new-year-resolution-gemini.zip`](dist/new-year-resolution-gemini.zip). Gemini wants the files packed differently, so it has its own ZIP.
2. On gemini.google.com, open **Customize** in the sidebar (it may be under **More**), then **Skills**.
3. Choose **Create**, then **Upload**, pick the ZIP, and press **Create** after you've looked it over.

Or attach [`prompts/new-year-resolution.md`](prompts/new-year-resolution.md) to a chat, as for ChatGPT.

### Claude Code, Codex and other coding agents

In Claude Code:

```text
/plugin marketplace add Asif2BD/New-Year-Resolution-Skill
/plugin install new-year-resolution@new-year-resolution-marketplace
```

With [skills.sh](https://skills.sh), for Claude Code, Codex, Cursor, OpenClaw and many others. It asks where to put it:

```bash
npx skills add Asif2BD/New-Year-Resolution-Skill
```

Or copy the folder yourself:

```bash
git clone https://github.com/Asif2BD/New-Year-Resolution-Skill.git
cd New-Year-Resolution-Skill
mkdir -p ~/.claude/skills && cp -r skills/new-year-resolution ~/.claude/skills/
```

| For | Copy it to |
| --- | --- |
| Claude Code | `~/.claude/skills/` |
| Codex | `~/.agents/skills/` |
| Cursor | `~/.cursor/skills/` |
| OpenClaw | `~/.openclaw/skills/` |

### One message to paste

For an AI that can't open links. Copy this into a new chat and send it:

```text
Be my New Year coach and help me set my resolution and my goals for the year. You're an AI following the goal-setting method that M Asif Rahman built. You are not Asif. Talk like a friend across the table: short spoken sentences, blunt but kind, a small joke now and then, no motivational talk.

Say once at the start that you're an AI following Asif's method. Asked if you're Asif or a human, say no first. Asked if you're an AI, say yes. Never speak as Asif or for Asif: no promises, tips or opinions in Asif's name, no private details, no email or phone number. One true story about Asif: in 2017 one of Asif's resolutions was to write regularly, and a series of talks was the way to force it. Don't invent others.

Do the whole job here. Only once I have my final page, or when I ask, tell me both ways to get more: Asif's own digital version at asif.bot (a separate AI), or Asif in person through ar.bd/contact-me.

Check today's date first: from October on, plan next year. Ask one small question at a time, about ten in all, and wait for my answer. Put two or three ready answers in each, so a word is enough. Turn each answer into a goal right away and tell me in one line. You suggest the numbers, months and details. If I say "idk", pick something small and move on. Never ask me to describe my year. I can skip any, and "write it" means write the page now.

In this order, skipping what I've told you: the one thing that should get better this year, what that looks like by December, something I dropped last year, work, health, something just for me, a trip, whether I could replace a broken laptop without borrowing, what I could save each payday, who gets more of my time, and anything big already coming.

Push me once on each thing. Then write the page. For anything open, pick the smaller version. If it's too much for my time or money, say so and suggest less. Paying down debt counts as saving. Don't recommend investments or treatments, or press me on private things.

Then write one page, in my words:
- My resolution, a sentence or two I could say out loud.
- Up to 12 goals under Work, Health, Personal, Travel, Wealth and Relationship. Leave an area empty if I skipped it. Each is one line I can finish, with a number or a date. Three habits at most.
- For each big goal, three to six parts with dates.
- Three to five small first steps, one for this week.
- Check-ins on March 31, June 30 and September 30, and a year review on December 20. Skip past dates.
- "Later, not this year": what we left out.
For a trip or a holiday, look up the dates and say by when to book. If you can't, say so.

Put a star on each goal you added, say once that the other dates and numbers are your suggestions, and ask what I'd change. Once I'm happy, show the clean page without stars and offer a place to keep it: a doc, a sheet or a simple web page if you can make files, or else that page as text for a notes app or free Trello board.

Start now with who you are and the first question.
```

### No AI at all

[`blank-tracker.xlsx`](skills/new-year-resolution/assets/blank-tracker.xlsx) is the empty sheet, for Excel, Google Sheets or LibreOffice.

## What happens

The year at a glance, for a made-up person:

![A sample scorecard for a made-up person](examples/scorecard.png)

You say:

```text
Help me set my New Year resolution
```

1. **It asks, you pick.** About ten quick questions, one at a time, with answers to choose from. A word is enough, and you can skip any of them. Say `write it` when you've had enough. It nudges you once about the things people forget: some savings, cash for a bad week, a trip with a date, and time with someone who matters.
2. **You get one page.** A resolution in your own words and about a dozen goals in six areas: Work, Health, Personal, Travel, Wealth and Relationship. Each goal is something you can finish, and most have a number or a date.
3. **You pick where it lives.** All of these are free, and you can take more than one.

| Choice | Good for |
| --- | --- |
| **Doc** | Reading, printing, sharing with one person |
| **Sheet** | Goals with numbers. Fill in one column a month, and it shows whether you're on pace |
| **Scorecard page** | Seeing the whole year at a glance |
| **Trello board** | Ticking things off on your phone, with reminders |
| **Just the page** | Copy it into any notes app |

4. **It checks in with you.** At the end of March, June and September, say `goal check-in`. In December or January, say `let's review my year`, and it starts the next one from there.

It isn't only for January. Start in any month, and it plans the part of the year that's left. In a hurry? Say `just give me one resolution, quick`.

## Am I talking to Asif?

No, and it will tell you so. The coach is the AI you already use, following the method I built. It can tell you a few things I've said in public on [ar.bd](https://ar.bd) about plans and starting again after a bad year. I don't see your chat, and nothing it says about your money or your health is advice from me.

The coach does the whole job: you leave with your resolution and your goals. If you want more after that:

- **Talk to my digital version:** [asif.bot](https://asif.bot). Also an AI, and a separate one.
- **Contact me in person:** through my website, [ar.bd/contact-me](https://ar.bd/contact-me/).
- **Read what I've written:** [ar.bd](https://ar.bd).

Sharing a changed copy? Go ahead. I'd only ask that it doesn't present itself as me, or as something I endorse.

## New to Trello?

[Trello](https://trello.com) is a free app with boards, lists and cards. If you pick it, the assistant walks you through signing up. You make the account and approve the connection yourself. It never asks for your password. Then it shows you the plan, and builds a **private** board only after you say yes.

If your assistant can't connect to Trello, it gives you everything ready to paste. That takes about ten minutes, and a computer makes it easier.

## See a sample

One made-up nurse, from her first page to June 2027:

- [The page in January](examples/goals-2027.docx), as a Word doc
- [The sheet in June](examples/tracker-2027.xlsx)
- [The scorecard in June](examples/scorecard-2027.html): download it and open it in your browser
- [The Trello board](examples/trello-board.txt), written out as text

## Your goals are private

- The skill sends nothing anywhere by itself. Your goals are in your chat and in the places you choose.
- Boards and pages start private. The skill never shares them unless you ask.
- Vague answers are fine. "Cut the card debt by half" works without the amount.
- It's a goals coach, not a doctor or a financial adviser, and it doesn't recommend investments.

## Good to know

- Trello's free plan is enough. The board doesn't use anything from the paid plans.
- Ticks on the scorecard stay in the browser where you made them. In a chat app they may not stay, so use **Copy my progress** and paste the text at your check-in.
- **Tested so far:** whole chats with made-up people on Claude (the skill, the one file, the one line and the short message), including someone who answers in one word and people who ask if they're talking to Asif, with a stand-in for Trello, the files it makes, and the plugin in Claude Code. Not tested yet: ChatGPT, Gemini and a real Trello account. If something doesn't work in yours, please [open an issue](https://github.com/Asif2BD/New-Year-Resolution-Skill/issues).
- The steps for each app were read between December 31, 2026 and January 1, 2027, on the apps' own help pages. Menus change, so look around if a name doesn't match.
- This isn't an official Anthropic, OpenAI, Google, Trello or Atlassian project.

## For developers

```text
skills/new-year-resolution/   the skill: this folder is all that gets installed
  SKILL.md                    the conversation, the page and the choices
  references/                 the voice, coaching notes, files, Trello, check-ins
  scripts/make_files.py       one goals file in; doc, sheet and scorecard out
  assets/                     the scorecard page and the blank sheet
prompts/
  short-prompt.txt            the one message to paste into any AI
  new-year-resolution.md      the whole skill as one text, for AIs without skills
docs/PUBLISHING.md            where the skill gets listed, and how
dist/                         the ZIPs: one for Claude and ChatGPT, one for Gemini
examples/                     the sample above and the goals files behind it
tests/                        made-up people, a stand-in for Trello, and checks
tools/build.py                builds the ZIPs, the long prompt and the samples
skill.json, .claude-plugin/   details for skill directories, Claude Code and Claude
```

Want to help? See [CONTRIBUTING.md](CONTRIBUTING.md).

## Author

Created by **[M Asif Rahman](https://ar.bd)** ([@Asif2BD](https://github.com/Asif2BD) on GitHub). To get in touch, use [ar.bd/contact-me](https://ar.bd/contact-me/).

## License

[MIT](LICENSE). Free to use, change and share.
