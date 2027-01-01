# Where this skill gets listed

Notes for the owner of the repository. Read on each directory's own pages on January 1, 2027, unless a line says otherwise. Rules change, so look again before a release.

| Directory | How it gets in | What the owner does |
| --- | --- | --- |
| [SkillsMP](https://skillsmp.com/about) | By itself: it reads public GitHub repositories that have a `SKILL.md` | Make the repository public. To speed it up, sign in there with GitHub, link the repository and press refresh (once a day). Some guides say that it wants 2 stars first. Its own pages don't. |
| [skills.sh](https://skills.sh/docs/faq) | By itself, after people install with `npx skills add` | Make the repository public, and share the install line |
| Claude Code, as a plugin | By itself: the repository is its own marketplace | Make the repository public |
| [Claude's directory](https://claude.com/docs/plugins/submit) | By submission, with a review | On a paid Claude plan, open the [developer portal](https://claude.ai/directory/manage), choose **Plugin bundle** and accept its terms |
| [ClawHub](https://docs.openclaw.ai/clawhub/publishing) | By a command, with a security scan | Sign in and run the command below. Everything on ClawHub is under [MIT-0](https://docs.openclaw.ai/clawhub/skill-format), so people may use it there without giving credit. Its [acceptable usage page](https://docs.openclaw.ai/clawhub/acceptable-usage) rules out personas that impersonate or mislead, so the coach must stay an AI coach and never speak as its author |
| [ProSkills](https://proskills.md/submit) | By submission, with a test and a score | Done: [the listing](https://proskills.md/skills/productivity/new-year-resolution), and the short address https://proskills.md/new-year, which opens `prompts/new-year-resolution.md`. After a release, update the copy there |
| Claude Marketplaces, Claude Plugin Hub, claude-plugins.dev | By themselves, from public repositories, according to [a guide by others](https://dev.to/brugeman/where-to-publish-your-ai-agent-skills-discovery-hubs-and-directories-5l7) | Nothing |

## What makes it easy to list

- The skill is one folder, `skills/new-year-resolution/`, with the same name inside `SKILL.md`. Every directory above finds it there.
- `SKILL.md` has no license line, because ClawHub doesn't allow a different license in it. The repository's own [LICENSE](../LICENSE) is MIT.
- `.claude-plugin/` makes the repository a Claude Code plugin and its own marketplace.
- `skill.json` has the same details for directories that read it.
- The GitHub description and topics (`agent-skills`, `claude-skills` and so on) help people find it.

## Before every release

```bash
python3 tools/build.py
python3 -m unittest discover -s tests
claude plugin validate . --strict --profile directory
npx skills add . --list
```

Then raise the version in `SKILL.md`, `skill.json`, `plugin.json`, `marketplace.json`, the README badge and the changelog. A test checks that they agree.

## ClawHub

```bash
npm install -g clawhub
clawhub login
clawhub skill publish ./skills/new-year-resolution --name "New Year Resolution" --version 1.3.0 --dry-run
```

Read what it shows, then run the last line again without `--dry-run`.

## After a listing is up

Add its badge to the README and its link to `listings` in `skill.json`. Not before, so that no badge leads nowhere.
