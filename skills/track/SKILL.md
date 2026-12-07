---
name: track
description: Show and update the job application tracker (tracker.md) - add applications, change stages, check for duplicates, count per employer, and export a printable page. Use for "update my tracker", "what's my application status", "did I already apply to X", "/job-apply-kit:track".
---

# Application tracker

`KIT` = two folders above this skill's base directory. Work in the current folder (the workspace). Stop if `features.track` is false in `python3 "$KIT/scripts/check_config.py"`.

The tracker is one Markdown table in `tracker.md`, changed only through `$KIT/scripts/tracker.py` so its format stays valid. Commands (run `python3 "$KIT/scripts/tracker.py" -h` for details):

| Want | Command |
|---|---|
| Add a new application | `tracker.py add "Company" "Role" --url URL [--stage S] [--note TEXT]` |
| Change a stage or note | `tracker.py set "Company" "role words" --stage "Interview" --append "1st round 12 Dec"` |
| Already applied? | `tracker.py has "Company" ["role words"]` (exit code 0 = yes) |
| Applications per employer | `tracker.py employers` |
| Overview | `tracker.py summary`, `tracker.py list --stage Applied` |
| Printable page | `tracker.py html records/tracker.html` (open it, then print to PDF) |

Stages: Interview, Assessment to do, Assessment done, Applied, Drafted (not submitted), No reply, Rejected, Offer, Withdrawn.

When the user describes updates in their own words ("Acme rejected me, Beta sent a HackerRank due Friday"), make each change with `set`, write deadlines as real dates in the note, and then show `summary`.
If applications have had no reply for over 6 weeks, suggest moving them to "No reply". Don't move them without asking.
