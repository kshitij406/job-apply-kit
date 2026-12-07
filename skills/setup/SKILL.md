---
name: setup
description: Set up a job-apply-kit workspace in the current folder. Imports the user's CV into a facts file, fills the answer bank, picks a permission tier and installs what that tier needs. Use when the user says "set up job-apply-kit", "/job-apply-kit:setup", or when another kit skill finds no jobkit.toml.
---

# Set up a job-apply-kit workspace

`KIT` = the plugin root: two folders above this skill's base directory (it contains `scripts/` and `templates/`). The workspace is the current working directory.

## 1. Create the workspace
If `jobkit.toml` already exists, say so and only fill the gaps below. Otherwise:
```
cp "$KIT/templates/jobkit.toml" ./jobkit.toml
mkdir -p profile private applications records
cp -n "$KIT"/templates/profile/* profile/
cp -n "$KIT/templates/gitignore.txt" .gitignore
python3 "$KIT/scripts/tracker.py" init
```

## 2. Build the facts file from the user's CV
Ask for their current CV (PDF, DOCX or pasted text) and anything else true about them (LinkedIn export, transcript, project READMEs). Read them yourself and fill `profile/facts.md`:
- Copy facts literally. Keep their numbers exactly; do not round up or add any.
- Write one fact per bullet, so later CVs can pick bullets one at a time.
- Note what they have NOT done where it matters (e.g. "used Docker only in one tutorial").
- Then fill `profile/cv_base.json`: name, contact lines, `file_prefix` (e.g. `Jane_Doe`) and education.

Then ask, in ONE batched message, every question the answer bank needs that the CV doesn't answer: right to work, sponsorship now or later, grade, graduation date, availability, relocation, licence, disability and diversity preference, notice period. Save the answers in `profile/answer-bank.md`. Also ask: "Is there anything you never want mentioned?" and record it under "Things never to mention".

Show them `profile/cv-rules.md` and ask if they want to change any rule (tone, page count, what to emphasise).

## 3. Choose permissions
Explain the tiers in plain words, then set `[tier]`, `[features]` and `[mail]` in `jobkit.toml` to match their choice:
- **1 Research**: Claude finds roles, writes tailored CVs and letters, and keeps the tracker. The user applies by hand. No browser, no email. Safest; start here.
- **2 Assist**: Claude also reads and labels job emails and fills application forms in a separate Chrome. The user checks each form and presses Submit.
- **3 Autopilot**: Claude also presses Submit, can create portal accounts, and can send email applications. Only for users who have reviewed several tier 2 runs and trust the output.

Also ask: which sites to block (default: LinkedIn, since automating it breaks its terms), their country, the role types and fields they want, start date, and how many applications a day (default 10, max 20). Write these into `[sites]`, `[search]` and `[limits]`.

## 4. Install what the tier needs
- All tiers: `python3 -m venv ~/.jobkit-venv && ~/.jobkit-venv/bin/pip install -q reportlab`
- Tier 2+: Node.js and Chrome, then `cd "$KIT/scripts/browser" && npm install`, then `bash "$KIT/scripts/browser/start-chrome.sh"`. Tell the user to sign in, in that Chrome window, to their mail (if mail is on) and any job portals they already use. That browser has its own profile, separate from their normal one.
- Tier 3 with `create_accounts`: create `private/accounts.md` (a table of portal, login email, password). Tell them it is gitignored and stays on their machine.

## 5. Check and finish
Run `bash "$KIT/scripts/doctor.sh" .` and fix anything missing. Then build one test CV so they can see the format: write `applications/Test/job.json` with a profile and two experience entries taken from facts.md, run
`~/.jobkit-venv/bin/python "$KIT/scripts/cv/build.py" profile/cv_base.json applications/Test/job.json applications/Test`
and ask them to open the PDF. End with the commands they can use next:
`/job-apply-kit:find-roles`, `/job-apply-kit:tailor-cv`, `/job-apply-kit:fill-apply`, `/job-apply-kit:sort-email`, `/job-apply-kit:track`, `/job-apply-kit:daily-run [N]`.
