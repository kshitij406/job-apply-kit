---
name: fill-apply
description: Fill job application forms in the automation Chrome using the user's facts and answer bank, and submit them only if the config allows. Also sends email applications when enabled. Use for "apply to <Key>", "fill these applications", "/job-apply-kit:fill-apply <Keys>", or as a step of daily-run.
---

# Fill (and maybe submit) applications

`KIT` = two folders above this skill's base directory. Work in the current folder (the workspace). Arguments: shortlist Keys. Each needs `applications/<Key>/` holding a built CV, plus the apply URL from the shortlist.

## 0. Permissions (always first)
Run `python3 "$KIT/scripts/check_config.py"` and note the result:
- `fill_forms` off: stop. The user applies by hand with the PDFs in `applications/<Key>/`.
- `submit` off: agents fill every page, stop on the final review page, and report "READY FOR YOU". The tab stays open for the user to check and submit.
- `submit` on: agents submit and check that the confirmation appears.
- `create_accounts` off: if a portal needs a new account, the agent stops that job ("needs account"). It may still sign in where the automation Chrome already has a session.
- Never open a domain in `sites.blocked`.

Before each job: `python3 "$KIT/scripts/tracker.py" has "<Company>" "<role words>"`. If it's already tracked (or the employer is at `limits.max_per_employer`), skip it.

## 1. Browser
`curl -s localhost:<cdp_port>/json/version`. If nothing answers, run `bash "$KIT/scripts/browser/start-chrome.sh"`. All agents share this one Chrome.

## 2. Run fill agents
1. Copy `FILL_BRIEF.md` (next to this file) into the session scratchpad and fill in its `{{placeholders}}`: today's date, the absolute workspace path, KIT, cdp_port, submit on or off, create_accounts on or off, and the scratchpad path.
2. Start sub-agents on `models.fill`, in the background, at most `models.parallel_agents` at once, with 1 to 3 jobs each:
   "Follow <scratchpad>/FILL_BRIEF.md exactly. Jobs: <Key> | <Company> | <Role> | <URL>; ..."
3. Wait for their notifications; don't read their transcripts. When one finishes, start the next jobs.
4. If an agent is stuck on a step you can do (e.g. reading a verification code in the mail tab, when mail.access allows it), do it in that agent's tab, then resume the agent with SendMessage.
5. CAPTCHA, SMS or 2FA: leave it to the user. The job is "blocked", and its tab stays open.

## 3. Email applications (only if `email_apply` is on)
Some employers take applications by email. Use only an address the employer itself publishes for applications. Write a short, plain email (3 to 5 sentences, following cv-rules.md) with the tailored CV attached, and the letter if asked for. Send it from `mail.address` using `mail.method`. Log each one in `records/Outreach_<date>.md` (to, subject, body, attachments, source of the address).

## 4. Record
For each job: if SUBMITTED, run `tracker.py add "<Company>" "<Role>" --url <url>`. If READY FOR YOU, use `--stage "Drafted (not submitted)"`. The agents' notes on what they entered go in `records/Filled_<date>.md`. Give the user one table: Key | Result | What they need to do.
