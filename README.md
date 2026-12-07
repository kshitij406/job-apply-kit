# job-apply-kit

Claude Code skills for a job or placement search. Claude finds roles, writes a tailored CV and cover letter for each one from facts you supply, fills in application forms, sorts the replies in your inbox and keeps a tracker. You choose how much of that it may do.

| Skill | What it does |
|---|---|
| `/job-apply-kit:setup` | Creates your workspace, turns your CV into a facts file, asks your standard answers, sets permissions |
| `/job-apply-kit:find-roles [N]` | Finds roles that match your search, skips duplicates and blocked sites, saves the job descriptions |
| `/job-apply-kit:tailor-cv <Key>` | Fit check, then a 2-page CV, a cover letter and interview prep notes |
| `/job-apply-kit:fill-apply <Keys>` | Fills application forms in a separate Chrome; submits only if you allow it |
| `/job-apply-kit:sort-email` | Sorts job emails into Confirmations / Action Required / Rejections, with deadlines |
| `/job-apply-kit:track` | The tracker: add, update, check for duplicates, print |
| `/job-apply-kit:daily-run [N]` | Runs all of the enabled steps in order |

## Install

In Claude Code:

```
/plugin marketplace add kshitij406/job-apply-kit
/plugin install job-apply-kit@job-apply-kit
```

Then make a folder for your job search, open Claude Code there, and run `/job-apply-kit:setup`.

Requirements: Python 3.11+ (setup installs `reportlab` into `~/.jobkit-venv`). For tier 2 and up you also need Node.js 18+ and Google Chrome or Chromium. `bash <kit>/scripts/doctor.sh` checks all of this.

## Permissions

Everything is controlled by `jobkit.toml` in your workspace. A feature runs only if it is switched on **and** your tier allows it. Every skill checks this first (`scripts/check_config.py`).

| Tier | Claude may | You do |
|---|---|---|
| **1 Research** (default) | find roles, write CVs and letters, keep the tracker | apply by hand |
| **2 Assist** | also read and label job emails, and fill forms in a separate Chrome | check each form and press Submit |
| **3 Autopilot** | also press Submit, create portal accounts, send email applications | review the session log |

Also in `jobkit.toml`:
- `[mail] access = none | read | label | send`, and `method = browser | connector`
- `[sites] blocked` (default `linkedin.com`) and `allowed_only`
- `[limits]`: applications a day, and the most applications per employer
- `[models]`: which cheaper model sub-agents use (Haiku for searching, Sonnet for forms) to keep token use down
- `[browser] max_tabs`: keeps a laptop from running out of memory

Start on tier 1, move to tier 2 once the CVs look right, and only use tier 3 after watching a few tier 2 runs.

## How it keeps you honest

- `profile/facts.md` is the only source. Claude must not add skills, numbers or results that aren't in it. When a form asks something it can't answer, it leaves it blank and asks you.
- `profile/answer-bank.md` holds fixed answers (right to work, sponsorship, grades), so every application says the same thing.
- Claude never takes assessments, coding tests or video interviews for you.
- CAPTCHAs and 2FA always come back to you.

## Your data stays local

Your workspace (facts, CVs, tracker, records, `private/accounts.md`) is on your machine. The `.gitignore` that setup writes keeps it out of git. The automation Chrome uses its own profile (`~/.jobkit-chrome`), separate from your normal browser. This repo contains no personal data, only templates.

## Layout

```
.claude-plugin/        plugin + marketplace manifests
skills/<name>/SKILL.md the seven skills (fill-apply also has FILL_BRIEF.md for its sub-agents)
scripts/check_config.py   effective permissions from jobkit.toml
scripts/tracker.py        tracker.md editor (stdlib only)
scripts/cv/build.py       JSON -> CV + cover letter PDFs, auto-trimmed to the page limit
scripts/browser/          start-chrome.sh, pw.cjs (Playwright over CDP), example script
scripts/doctor.sh         dependency check
templates/                what setup copies into your workspace
examples/                 a sample job.json
```

## Be careful

Automating job sites may break their terms of service (LinkedIn's in particular, which is why it's blocked by default). Applications go out in your name: read what Claude wrote, especially on tier 3. You are responsible for what gets submitted.

## License

MIT
