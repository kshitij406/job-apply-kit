# job-apply-kit

Claude Code skills for a job or placement search. Claude finds roles that match what you want, writes a tailored CV and cover letter for each one using only facts you have given it, fills in the application forms, sorts the replies in your inbox and keeps a tracker of everything.

You decide how much Claude is allowed to do. Start with tier 1, where it only researches and writes and you apply yourself. Move up when you trust the output.

---

## Contents

1. [Quick start](#1-quick-start)
2. [The three tiers](#2-the-three-tiers)
3. [What to have ready before setup](#3-what-to-have-ready-before-setup)
4. [Where everything lives](#4-where-everything-lives)
5. [The skills, one by one](#5-the-skills-one-by-one)
6. [A typical day](#6-a-typical-day)
7. [Settings reference (`jobkit.toml`)](#7-settings-reference-jobkittoml)
8. [Rules Claude follows](#8-rules-claude-follows)
9. [Troubleshooting](#9-troubleshooting)
10. [Privacy and responsibility](#10-privacy-and-responsibility)

---

## 1. Quick start

You need [Claude Code](https://claude.com/claude-code) installed and signed in.

**Step 1: install the plugin** (type these inside Claude Code)
```
/plugin marketplace add kshitij406/job-apply-kit
/plugin install job-apply-kit@job-apply-kit
```

**Step 2: make a folder for your job search and open Claude Code in it**
```bash
mkdir ~/job-search
cd ~/job-search
claude
```
All your personal files will live in this folder (your *workspace*). The plugin itself is installed elsewhere and holds no personal data.

**Step 3: run setup**
```
/job-apply-kit:setup
```
Setup takes about 10–15 minutes. It:
- creates the folders and template files (see [section 4](#4-where-everything-lives))
- reads your CV and turns it into a facts file
- asks you, in one message, the standard questions application forms always ask
- asks which tier you want and what roles you're looking for
- installs what that tier needs
- builds a test CV so you can check the format

**Step 4: use it**
```
/job-apply-kit:find-roles 10          find 10 matching roles
/job-apply-kit:tailor-cv Acme_SWE     CV + letter for one of them
/job-apply-kit:daily-run 10           or do everything enabled in one go
```

---

## 2. The three tiers

The tier is the most important setting. It sets the most Claude may ever do. Individual features can still be switched off inside a tier.

### Tier 1: Research (default, recommended to start)

| Claude does | You do |
|---|---|
| Finds open roles matching your search | Read the shortlist |
| Saves each job description | Open each application yourself |
| Rates the fit and flags blockers | Upload the PDFs Claude made |
| Writes a tailored CV and cover letter (PDF) | Fill in the form and submit |
| Writes interview prep notes | Tell Claude to update the tracker |
| Keeps the tracker | |

- **Claude cannot:** open a browser, touch your email, or submit anything.
- **You need:** Python 3.11+ only.
- **Good for:** everyone at first. Check that the CVs are accurate and sound like you before going further.

### Tier 2: Assist

Everything in tier 1, plus:

| Claude does | You do |
|---|---|
| Reads job emails and sorts them into Confirmations / Action Required / Rejections | Deal with the Action Required list |
| Adds labels in your mailbox (if `mail.access = "label"`) | |
| Opens each application in a separate Chrome window and fills every page | **Check each filled form and press Submit yourself** |
| Uploads your tailored CV and letter | Solve any CAPTCHA |
| Stops on the final review page and tells you it's "READY FOR YOU" | |

- **Claude cannot:** press the final Submit button, create accounts, send emails, archive or delete mail.
- **You need:** Python 3.11+, Node.js 18+, Google Chrome or Chromium. You also sign in to your email and job portals once in the automation Chrome window.
- **Good for:** saving the hours of retyping your details into forms, while you stay the one who sends each application.

### Tier 3: Autopilot

Everything in tier 2, plus (each one has its own switch):

| Feature switch | Claude does |
|---|---|
| `submit` | Presses Submit and checks for the confirmation page or email |
| `create_accounts` | Registers on new job portals and stores the passwords in `private/accounts.md` (on your machine only) |
| `email_apply` | Sends applications by email to addresses employers publish for that purpose (needs `mail.access = "send"`) |

- **Claude still never:** takes online assessments, coding tests, psychometric games or video interviews for you, solves CAPTCHAs or 2FA, or deletes email.
- **You need:** the same as tier 2. Also read the session log after every run.
- **Good for:** people who have watched several tier 2 runs, checked every form, and are happy with what Claude writes in their name.

### How the tier and the switches combine

A feature runs only if it is **on** in `[features]` **and** the tier allows it. If you switch on something your tier doesn't allow, it stays off, and Claude tells you why. To see what is actually allowed right now:
```bash
python3 <kit>/scripts/check_config.py      # or just ask Claude "what am I allowed to do?"
```

| Feature | Tier 1 | Tier 2 | Tier 3 |
|---|:-:|:-:|:-:|
| find_roles, tailor_cv, track | ✓ | ✓ | ✓ |
| sort_email (read / label) | | ✓ | ✓ |
| fill_forms | | ✓ | ✓ |
| submit, create_accounts | | | ✓ |
| email_apply (send) | | | ✓ |
| Highest `mail.access` | none | label | send |

---

## 3. What to have ready before setup

Have these to hand. Setup asks for them, and the better they are, the better every CV will be.

### Every tier

| What | Why | Where it ends up |
|---|---|---|
| **Your current CV** (PDF, Word or pasted text) | The starting point for your facts file | `profile/facts.md`, `profile/cv_base.json` |
| **Anything else true about you**: LinkedIn export, transcript or module marks, project READMEs, awards | More facts for Claude to pick from per job | `profile/facts.md` |
| **Contact details**: name, email, phone, city, LinkedIn, GitHub or portfolio | The CV header and forms | `profile/cv_base.json`, `profile/facts.md` |
| **Education**: university, degree, dates, expected or achieved grade, modules | Education section, form answers | `profile/cv_base.json` |
| **Right to work**: nationality or visa type and expiry, whether you need sponsorship now or later | The most important form question; must never be guessed | `profile/answer-bank.md` |
| **Standard answers**: graduation date, earliest start, relocation, driving licence, notice period, disability and diversity preference | Forms ask these every time | `profile/answer-bank.md` |
| **What you're looking for**: country, role type (placement, internship, graduate, full-time), fields, start date, places | Searching | `jobkit.toml` → `[search]` |
| **Anything never to mention**: old jobs, projects you'd rather not discuss | Kept out of every CV and form | `profile/facts.md` → "Things never to mention" |
| **Honest skill levels**: confident, used-but-not-confident, never used | So Claude never overclaims | `profile/facts.md` → "Skills" |

Tip: write facts **one per line, literally, with real numbers** ("cut report time from 40 min to 5 min"), and note what you *didn't* do. Claude picks individual lines per job and is not allowed to make them sound bigger.

### Tier 2 and 3 as well

| What | Why |
|---|---|
| **Node.js 18+** and **Google Chrome or Chromium** | Form filling runs in a separate Chrome that Claude controls |
| **Email login** (Gmail, Outlook web, etc.) | You sign in once in the automation Chrome so Claude can read job emails there |
| **Logins for job portals you already use** (Workday, Greenhouse, etc.) | Sign in once in the automation Chrome. Claude reuses the session and never sees the password. |
| A decision on **mail access**: `read` (report only) or `label` (also add labels) | Set in `jobkit.toml` → `[mail]` |

### Tier 3 as well

| What | Why |
|---|---|
| Willingness to let Claude **create portal accounts** | Passwords it makes are stored only in `private/accounts.md` on your computer |
| **`mail.access = "send"`** | Needed for email applications |
| Time to **read each session log** | You are still responsible for everything sent in your name |

---

## 4. Where everything lives

There are two separate places: **the kit** (installed by `/plugin install`, the same for everyone, no personal data) and **your workspace** (the folder you made in step 2, all yours).

### Your workspace (e.g. `~/job-search/`)

```
~/job-search/
├── jobkit.toml                ← SETTINGS: tier, switches, mail, blocked sites, limits, search
├── .gitignore                 ← keeps everything personal out of git if you ever use it
├── tracker.md                 ← every application and its stage (one table)
│
├── profile/                   ← WHO YOU ARE (you write and edit these)
│   ├── facts.md               ← everything true about you; the ONLY source Claude may use
│   ├── answer-bank.md         ← fixed answers to standard form questions
│   ├── cv-rules.md            ← your style rules for CVs and cover letters
│   └── cv_base.json           ← name, contact lines, education: shared by every CV
│
├── private/                   ← SECRETS (tier 3 only, never shared)
│   └── accounts.md            ← portal logins Claude created for you
│
├── applications/              ← ONE FOLDER PER JOB (Claude writes these)
│   └── Acme_SWE/
│       ├── jd.txt             ← the job description, saved when the role was found
│       ├── job.json           ← the tailored CV content (which facts, in what order)
│       ├── Your_Name_CV_Acme_SWE.pdf
│       ├── Your_Name_Cover_Letter_Acme_SWE.pdf
│       └── prep.md            ← fit check + interview prep notes
│
└── records/                   ← WHAT HAPPENED (Claude writes these, dated)
    ├── Shortlist_2026-12-07.md    ← roles found, plus skipped ones and why
    ├── Email_Sort_2026-12-07.md   ← Action Required (with deadlines) / Rejections / Confirmations
    ├── Filled_2026-12-07.md       ← every answer entered on each form (useful for interviews)
    ├── Outreach_2026-12-07.md     ← email applications sent (tier 3)
    ├── Session_2026-12-07.md      ← daily summary + what YOU need to do
    └── tracker.html               ← printable tracker (open, print to PDF)
```

**What you edit:** `jobkit.toml` and the files in `profile/`. You can also edit `tracker.md` by hand if you keep its table shape.
**What Claude writes:** `applications/`, `records/`, `tracker.md`, and `private/accounts.md` (tier 3 only).
**What to back up:** the whole workspace folder.
**What never to share or commit:** `profile/`, `private/`, `applications/`, `records/`, `tracker.md`. The `.gitignore` setup creates already excludes them.

### Outside the workspace

| Path | What it is |
|---|---|
| `~/.jobkit-venv/` | Python environment with `reportlab`, used to make the PDFs |
| `~/.jobkit-chrome/` | The automation Chrome's own profile (tier 2+). Separate from your normal browser; your logins to email and portals live here. Delete it to sign out of everything. |
| `~/.claude/plugins/…/job-apply-kit/` | The kit itself (managed by Claude Code) |

### The kit (this repository)

```
job-apply-kit/
├── .claude-plugin/
│   ├── plugin.json             plugin manifest
│   └── marketplace.json        lets /plugin marketplace add find it
├── skills/
│   ├── setup/SKILL.md
│   ├── find-roles/SKILL.md
│   ├── tailor-cv/SKILL.md
│   ├── fill-apply/SKILL.md
│   ├── fill-apply/FILL_BRIEF.md    instructions given to each form-filling sub-agent
│   ├── sort-email/SKILL.md
│   ├── track/SKILL.md
│   └── daily-run/SKILL.md
├── scripts/
│   ├── check_config.py         works out what's allowed from jobkit.toml
│   ├── tracker.py              edits tracker.md (Python standard library only)
│   ├── doctor.sh               checks everything is installed
│   ├── cv/build.py             job.json → CV + cover letter PDFs, trimmed to 2 pages
│   └── browser/
│       ├── start-chrome.sh     starts the automation Chrome (port 9222, own profile)
│       ├── pw.cjs              runs small Playwright scripts against it
│       ├── example-screenshot.js
│       └── package.json        playwright-core (no browser download)
├── templates/                  what setup copies into your workspace
└── examples/job.json           a sample tailored-CV file
```

---

## 5. The skills, one by one

Run them by typing the command in Claude Code inside your workspace, or just ask in plain words ("find me 10 roles", "tailor my CV for the Acme one").

### `/job-apply-kit:setup`
Creates the workspace, builds `facts.md` from your CV, fills the answer bank, sets the tier, installs what's needed and builds a test CV. Safe to run again later: it only fills gaps.

### `/job-apply-kit:find-roles [N]` (tier 1+)
- **Reads:** `[search]`, `[sites]`, `[limits]`, `tracker.md`, earlier shortlists.
- **Writes:** `records/Shortlist_<date>.md` and `applications/<Key>/jd.txt`.
- Searches with web search first and only uses a browser if a page needs one. Never opens blocked sites.
- Skips roles you've already applied to, employers at the per-employer limit, and anything matching `exclude`. Flags anything uncertain (e.g. "may need citizenship").
- Finds about 1.5 × N, so there are spares.

### `/job-apply-kit:tailor-cv <Key>` (tier 1+)
- **Reads:** `profile/*`, the job's `jd.txt`.
- **Writes:** `applications/<Key>/job.json`, the CV and letter PDFs, `prep.md`.
- Does a fit check first (Strong / Reasonable / Long shot, plus blockers), then picks and orders your facts for this job.
- You can also give it a URL or paste a job description instead of a Key.
- If a fact the job needs isn't in `facts.md`, Claude asks rather than writing it. Your answer gets added to `facts.md` for next time.

### `/job-apply-kit:fill-apply <Key> [<Key> …]` (tier 2+)
- **Reads:** `profile/*`, `applications/<Key>/`, the shortlist URL.
- **Writes:** `records/Filled_<date>.md`, tracker rows.
- Starts the automation Chrome if needed, then runs a few form-filling sub-agents in parallel (`models.parallel_agents`).
- They fill every page, upload your PDFs, and fix the junk that CV parsers put into the form.
- Without `submit`: each form stops on the review page marked READY FOR YOU, and its tab stays open for you.
- With `submit` (tier 3): it submits and checks for the confirmation.
- CAPTCHA, SMS codes or 2FA: the job is marked BLOCKED and the tab is left open for you.

### `/job-apply-kit:sort-email` (tier 2+)
- **Reads:** your mailbox (through the automation Chrome, or a mail connector).
- **Writes:** `records/Email_Sort_<date>.md`, labels (if allowed), tracker stage updates.
- Sorts each thread by its latest message into Confirmations, Action Required or Rejections. Lists assessments, interviews and verifications with their deadlines, soonest first.

### `/job-apply-kit:track` (tier 1+)
Ask things like "what's my status?", "did I already apply to Acme?", or "Beta rejected me, Gamma sent a test due Friday". Claude updates `tracker.md` through `scripts/tracker.py`.

Stages: Interview, Assessment to do, Assessment done, Applied, Drafted (not submitted), No reply, Rejected, Offer, Withdrawn.

### `/job-apply-kit:daily-run [N]`
Runs, in order, only the steps your settings allow: sort email → find roles → tailor → fill/submit → record → sort email again → write `records/Session_<date>.md`.

At the end you get the counts and a **"For the user"** list: CAPTCHAs, assessments, interviews and replies, with deadlines.

---

## 6. A typical day

**Tier 1**
1. `/job-apply-kit:daily-run 10`. Claude finds about 15 roles and makes CVs and letters for the best 10.
2. Open `records/Shortlist_<date>.md`. For each role, open the apply link and upload the PDFs from `applications/<Key>/`.
3. Tell Claude which ones you submitted ("I applied to Acme_SWE and Beta_Data") so it updates the tracker.

**Tier 2**
1. Run `bash <kit>/scripts/browser/start-chrome.sh` (or let Claude start it), then `/job-apply-kit:daily-run 10`.
2. Read the Action Required section of `records/Email_Sort_<date>.md`.
3. Go through the open Chrome tabs marked READY FOR YOU: check each page, then press Submit.
4. Tell Claude which you submitted, so the tracker moves them from "Drafted" to "Applied".

**Tier 3**
1. `/job-apply-kit:daily-run 10`. You can leave it running.
2. Read the "For the user" list in `records/Session_<date>.md`: assessments, interviews and blocked forms.
3. Spot-check `records/Filled_<date>.md` to see what was entered in your name.

You can also schedule tier 1 or 3 runs with Claude Code's `/schedule`.

---

## 7. Settings reference (`jobkit.toml`)

```toml
[tier]
level = 1                  # 1 research, 2 assist, 3 autopilot

[features]                 # each also needs the right tier (see section 2)
find_roles = true
tailor_cv = true
track = true
sort_email = false
fill_forms = false
submit = false
create_accounts = false
email_apply = false

[mail]
access  = "none"           # none | read | label | send
method  = "browser"        # browser (mail web page in automation Chrome) | connector (a mail MCP you added)
address = ""               # the mailbox you apply from

[sites]
blocked = ["linkedin.com"] # never opened (subdomains included)
allowed_only = []          # if set, the ONLY sites used for searching

[browser]
cdp_port = 9222            # automation Chrome's debugging port (localhost only)
max_tabs = 10              # total across all agents; lower it on a weak laptop

[limits]
per_day_default = 10
per_day_max = 20
max_per_employer = 2       # lifetime applications to one employer

[models]                   # sub-agents use cheaper models to save usage
search = "haiku"           # searching + email sorting
fill = "sonnet"            # forms and CV writing
parallel_agents = 3        # form fillers at once

[search]                   # plain words; Claude reads them
country = "United Kingdom"
role_types = ["placement / year in industry (44+ weeks)"]
fields = ["software engineering", "data", ...]
start = "summer 2027"
locations = ["anywhere in the UK"]
exclude = ["needs security clearance", ...]
sources = ["company careers pages", "Gradcracker", ...]

[files]                    # where your files are, relative to the workspace
facts = "profile/facts.md"
...
```

After editing, ask Claude "check my config" or run `scripts/check_config.py`. It lists any switch that won't take effect and says why.

---

## 8. Rules Claude follows

Every skill has these rules built in:
- **Only your facts.** Nothing goes on a CV, letter or form unless it's in `profile/facts.md` or `profile/answer-bank.md`. Nothing gets exaggerated ("helped with" never becomes "led").
- **Unknown means blank or ask.** If a required form question can't be answered, Claude uses a neutral true option ("Prefer not to say") if there is one. Otherwise it skips that job and tells you the question.
- **Same answer every time.** Answer-bank answers are used word for word.
- **No duplicates.** Claude checks the tracker before every application, and keeps to the per-employer limit.
- **No tests for you.** Assessments, coding tests, games and video interviews are always yours to do.
- **No deleting.** Email is only read, labelled or (tier 3) sent. Nothing is archived or deleted.
- **Shared-browser rule.** Each sub-agent works only in tabs it opened itself.
- **2 pages maximum.** The PDF builder trims the least important items automatically and reports what it cut.

To change tone or emphasis, edit `profile/cv-rules.md`. To correct a fact, edit `profile/facts.md`. Every later CV uses the change.

---

## 9. Troubleshooting

Run the doctor first. It checks everything:
```bash
bash <kit>/scripts/doctor.sh .
```
(To find `<kit>`, ask Claude "where is job-apply-kit installed?")

| Problem | Fix |
|---|---|
| "No config at jobkit.toml" | You're not in your workspace folder, or haven't run `/job-apply-kit:setup` |
| "reportlab is missing" | `python3 -m venv ~/.jobkit-venv && ~/.jobkit-venv/bin/pip install reportlab` |
| "playwright-core missing" | `cd <kit>/scripts/browser && npm install` |
| "No Chrome on port 9222" | `bash <kit>/scripts/browser/start-chrome.sh` |
| A feature doesn't run | Run `check_config.py`; its `problems` list says which setting blocks it |
| CV over 2 pages | Claude trims automatically; if it still warns, ask it to shorten the profile or bullets |
| CV says something wrong | Fix `profile/facts.md`, then rebuild: "rebuild the CV for Acme_SWE" |
| Laptop slows down | Lower `browser.max_tabs` and `models.parallel_agents` |
| Mail connector reads the wrong account | Use `mail.method = "browser"`, or reconnect the connector to the right account |

---

## 10. Privacy and responsibility

- **Your data stays on your computer.** The workspace is a normal folder; nothing is uploaded except what Claude sends to the job sites you apply to, and the content Claude Code itself processes.
- **Your passwords:** in tiers 1 and 2, Claude never handles them: you sign in yourself in the automation Chrome. In tier 3 with `create_accounts`, new portal passwords go only into `private/accounts.md`.
- **The automation Chrome** listens only on `localhost` and uses its own profile (`~/.jobkit-chrome`).
- **Job sites' terms:** automating some sites (LinkedIn especially) breaks their terms of service, which is why LinkedIn is blocked by default. Check the rules of the sites you use.
- **You are responsible for every application sent in your name.** Read what Claude writes, especially at tier 3.

## License

MIT. See [LICENSE](LICENSE).
