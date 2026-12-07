---
name: tailor-cv
description: Write a tailored CV (max 2 pages) and cover letter PDF for a specific job, using only facts from the user's facts file, plus a fit check and interview prep notes. Use for "tailor my CV for <job>", "write a cover letter", "/job-apply-kit:tailor-cv <Key or URL>", or as a step of daily-run.
---

# Tailor a CV and cover letter

`KIT` = two folders above this skill's base directory. Work in the current folder (the workspace). Argument: one or more shortlist Keys, or a job URL or pasted job description. For a URL or paste, make a Key and save the text to `applications/<Key>/jd.txt`.

## 0. Permissions and sources
Run `python3 "$KIT/scripts/check_config.py"`. Stop if `features.tailor_cv` is false.
Read, every time: `profile/facts.md`, `profile/cv-rules.md`, `profile/cv_base.json`, and the job's `jd.txt`.

**The one hard rule: every statement must be traceable to facts.md.** Never add a skill, tool, number, result or responsibility that isn't there, and don't reword a fact into something bigger ("helped with" must not become "led"). If the job needs a fact you don't have, leave it out and list it as a question for the user. When the user answers, add the answer to facts.md.

## 1. Fit check
Follow the "fit check" section of cv-rules.md. Write it at the top of `applications/<Key>/prep.md`. A hard blocker (clearance, nationality, an essential skill missing) means: don't build; report it.

## 2. Write `applications/<Key>/job.json`
See the docstring at the top of `$KIT/scripts/cv/build.py` for the format. It holds:
- `key`, `profile` (2 to 3 sentences, specific to this role, naming the role and employer).
- `experience` and `projects`: pick and order the facts that match this job, 3 to 5 bullets per job. Copy bullet wording from facts.md; trim it, don't embellish it.
- `skills`: the strongest true matches first, at the levels facts.md gives.
- `letter`, only if the application asks for a cover letter or it would clearly help: `to`, `re` (role title and reference number), `body` (paragraphs that follow cv-rules.md). Use real details about the employer taken from the job description or its website, never generic praise.
- Text may use `<b>` and `<i>`. Use plain apostrophes and quotes.

## 3. Build and check
```
~/.jobkit-venv/bin/python "$KIT/scripts/cv/build.py" profile/cv_base.json applications/<Key>/job.json applications/<Key>
```
It prints the page counts and anything it trimmed to fit. If it warns about length, shorten the text yourself and rebuild. If `pdftotext` is installed, read the letter back once to check it flows.

## 4. Prep notes
Add the "interview prep notes" from cv-rules.md to `applications/<Key>/prep.md`.

## Several jobs at once
For more than 3 jobs, give the writing to sub-agents on `models.fill` (one job each, up to `models.parallel_agents` at a time). Pass them this file and the paths. Then check each job.json against facts.md yourself before moving on: this check is what keeps invented claims out.
