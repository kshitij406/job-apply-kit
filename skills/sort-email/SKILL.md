---
name: sort-email
description: Sort job-application emails into Confirmations, Action Required and Rejections, write a dated report with deadlines, and (if allowed) apply mailbox labels. Use for "sort my job emails", "what do I need to reply to", "/job-apply-kit:sort-email", or as a step of daily-run.
---

# Sort job emails

`KIT` = two folders above this skill's base directory. Work in the current folder (the workspace).

## 0. Permissions (always first)
Run `python3 "$KIT/scripts/check_config.py"`. Stop and tell the user if `features.sort_email` is false, and say which setting would enable it. Obey `mail.access`:
- `read`: read and report only. Do not change the mailbox.
- `label` or `send`: you may also add labels. Even then, **never** archive, delete, mark as spam, reply or forward in this skill.

Use `mail.method`. With `browser`, use the mail web page in the automation Chrome (`node "$KIT/scripts/browser/pw.cjs" <script>`; open your own tab, see the header of pw.cjs). With `connector`, first confirm the connected mailbox is `mail.address`; if it isn't, stop and ask. Do the reading in a sub-agent on `models.search` (cheap model) with a short brief built from this file. The main session only reviews the summary.

## 1. Find the threads
- Since: the date of the newest `records/Email_Sort_*.md`, or the last 60 days if there is none.
- Include mail from applicant tracking systems (Workday, SuccessFactors, SmartRecruiters, Greenhouse, Lever, Ashby, Teamtailor, iCIMS, Oracle, Avature, Eightfold, Pinpoint, HackerRank, Codility, HireVue, Arctic Shores, Tal.net and the like) and from employers' own addresses, plus subject keywords: application, applying, candidate, assessment, interview, unfortunately, next steps, verify.
- Exclude job alerts, newsletters and marketing (job-board digests, "jobs you may like").

## 2. Classify each thread by its LATEST message
- **Confirmations**: application received or under review.
- **Action Required**: online assessment, video interview, interview scheduling, "continue your application", email verification, documents or ID requested, a question that needs a reply. Note the deadline.
- **Rejections**.

## 3. Write `records/Email_Sort_<YYYY-MM-DD>.md`
1. Action Required table sorted by deadline: Company | Role | What to do | Deadline | Received | Link
2. Rejections: Company | Role | Date
3. Confirmations: Company | Role | Date

## 4. Labels (only if mail.access is label or send)
Create labels `Jobs/Confirmations`, `Jobs/Action Required` and `Jobs/Rejections` if they're missing, and label each thread. Move a thread from Action Required to the correct label once its latest state changes.

## 5. What Claude may and may not do about Action Required
- **Never** take online assessments, coding tests, psychometric or game tests, or video interviews for the user. List them with deadlines.
- Tier 3 only (`submit` on): click an email-verification link, or finish a "continue your application" form with fill-apply's rules.
- Anything else: list it for the user.

## 6. Update the tracker
If `features.track` is on, update each matching row, e.g.
`python3 "$KIT/scripts/tracker.py" set "Acme" "software" --stage Rejected --append "rejected 7 Dec"`.
Use stages `Assessment to do`, `Interview`, `Rejected` and `Offer`. Add a row for any application you find that isn't tracked yet. End by telling the user the Action Required items with the nearest deadlines first.
