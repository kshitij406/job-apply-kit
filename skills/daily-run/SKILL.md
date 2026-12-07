---
name: daily-run
description: The full daily job-application run - sort emails, find roles, tailor CVs, fill or submit applications, record everything, sort emails again - running only the steps the config enables. Use for "/job-apply-kit:daily-run [N]", "do today's applications", "daily job run".
---

# Daily application run

`KIT` = two folders above this skill's base directory. Work in the current folder (the workspace). Argument N = applications to make (default `limits.per_day_default`, never above `limits.per_day_max`).

## Token and machine budget
The main session plans, checks and records; it doesn't do bulk work itself. Searching and email sorting go to sub-agents on `models.search`, form filling to sub-agents on `models.fill`, all in the background. Don't read their transcripts; wait for their notifications. Keep at most `browser.max_tabs` tabs open in total, and use web search and fetch before the browser.

## 0. Plan
1. `python3 "$KIT/scripts/check_config.py"`: the effective features decide which steps below run. Tell the user in one line which steps will run and which are off.
2. Read the newest `records/Session_*.md`, if any, for carry-over items, and run `tracker.py summary`.
3. If the user is away (they said so, or the run was scheduled), don't stop to ask questions. Skip what you can't answer and list it at the end.

## 1. Sort email (if `sort_email`)
Follow the sort-email skill.

## 2. Find roles (if `find_roles`)
Follow the find-roles skill, for about 1.5 × N roles.

## 3. Tailor (if `tailor_cv`)
Follow the tailor-cv skill for the best N roles, plus spares. Skip roles with hard blockers. Check every job.json against facts.md yourself.

## 4. Apply (if `fill_forms`)
Follow the fill-apply skill. When jobs fail, use spares until N are SUBMITTED (or READY FOR YOU, when `submit` is off) or the spares run out. A shorter day is better than breaking a rule.

## 5. Record (if `track`)
Every submitted or drafted application goes in the tracker. Regenerate `records/tracker.html`.

## 6. Sort email again (if `sort_email`)
Only today's mail, so new confirmations are labelled.

## 7. Session log
Write `records/Session_<YYYY-MM-DD>.md`:
- Submitted / ready-for-you list (Company | Role | Link)
- Blocked or skipped, with reasons
- **For the user**: CAPTCHAs, assessments, interviews and replies, with deadlines, soonest first
- Questions you couldn't answer from facts.md (so the user can add the answers)

Close only the tabs you or your agents opened. Finish with a short summary: the counts, then the "For the user" list.
