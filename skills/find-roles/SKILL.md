---
name: find-roles
description: Find open roles that match the user's search settings, skip ones already applied to or blocked, and write a shortlist with saved job descriptions. Use for "find me jobs", "source roles", "/job-apply-kit:find-roles [N]", or as a step of daily-run.
---

# Find roles

`KIT` = two folders above this skill's base directory. Work in the current folder (the workspace). Argument: how many roles to find (default `limits.per_day_default`).

## 0. Permissions and inputs
Run `python3 "$KIT/scripts/check_config.py"`. Stop if `features.find_roles` is false. Read `[search]` from `jobkit.toml` and skim `profile/facts.md`, enough to judge fit.

Build the do-not-apply lists:
- `python3 "$KIT/scripts/tracker.py" employers > /tmp/jobkit_employers.txt`: any employer with `limits.max_per_employer` or more rows is out.
- Read the "Skipped" sections of recent `records/Shortlist_*.md` so roles already ruled out aren't found again.

## 1. Search (cheap model, light on the machine)
Send the search to a sub-agent on `models.search`. Brief it with the `[search]` settings, the do-not-apply lists, and these rules:
- Use web search and page fetches first. Use the automation browser only for pages that won't load without it, and never open more than `browser.max_tabs` tabs.
- **Never open a domain in `sites.blocked`.** If `sites.allowed_only` is set, use only those domains. Check one with `python3 "$KIT/scripts/check_config.py" --site <url>`.
- Prefer the employer's own application page (the ATS link) over job-board copies.
- Skip any role that matches `[search].exclude`, has a closing date that has passed, or is a duplicate of a tracked one.
- Flag rather than skip roles that need something the user might not have (right to work, a specific skill), and say what it is.
- Find about 1.5 times the number asked for, so there are spares.
- New employers first: a short list beats a second application to the same company.

## 2. Output
- `records/Shortlist_<YYYY-MM-DD>.md`: a table with columns Key | Company | Role | Location | Closing date | Apply URL | ATS | Fit note | Flags. Key is `Company_Role` in letters, digits and underscores, e.g. `Acme_SWE`. Below the table, a "Skipped" list with reasons.
- For each role, `applications/<Key>/jd.txt` holds the full job description text, which the CV step needs.

Tell the user how many roles were found and which are flagged. Don't apply here; that's tailor-cv and fill-apply.
