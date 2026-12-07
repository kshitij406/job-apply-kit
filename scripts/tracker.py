#!/usr/bin/env python3
"""Application tracker kept as one Markdown table (tracker.md), readable on GitHub or in any editor.

Usage (run from your workspace folder):
  tracker.py init
  tracker.py add  "Company" "Role" [--stage "Applied"] [--url URL] [--note TEXT] [--date "7 Dec 2026"]
  tracker.py set  "Company" ["role part"] [--stage S] [--note TEXT] [--append TEXT]
  tracker.py has  "Company" ["role part"]        exit 0 and print rows if already applied
  tracker.py employers                            applications per employer, most first
  tracker.py list [--stage S]
  tracker.py summary                              counts per stage
  tracker.py html [out.html]                      printable page (open it and print to PDF)
Options: --file PATH (default tracker.md)
"""
import argparse
import datetime
import html
import re
import sys
from collections import Counter
from pathlib import Path

STAGES = ["Interview", "Assessment to do", "Assessment done", "Applied", "Drafted (not submitted)",
          "No reply", "Rejected", "Offer", "Withdrawn"]
COLS = ["Company", "Role", "Stage", "Applied", "Last update", "Link", "Notes"]
HEAD = "# Applications\n\nKept by job-apply-kit (`scripts/tracker.py`). Edit by hand if you like; keep the table shape.\n\n"


def today():
    d = datetime.date.today()
    return f"{d.day} {d:%b %Y}"


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def load(path):
    if not path.exists():
        return []
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("|") and not line.startswith("|---") and not line.startswith("| Company |"):
            cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            rows.append(dict(zip(COLS, cells + [""] * (len(COLS) - len(cells)))))
    return rows


def save(path, rows):
    order = {s: i for i, s in enumerate(STAGES)}
    rows.sort(key=lambda r: order.get(r["Stage"], len(STAGES)))
    cell = lambda v: (v or "").replace("|", "\\|").replace("\n", " ")
    lines = ["| " + " | ".join(COLS) + " |", "|" + "---|" * len(COLS)]
    lines += ["| " + " | ".join(cell(r[c]) for c in COLS) + " |" for r in rows]
    path.write_text(HEAD + "\n".join(lines) + "\n", encoding="utf-8")


def match(rows, company, role=""):
    c, r = norm(company), norm(role)
    return [x for x in rows if norm(x["Company"]).startswith(c) and r in norm(x["Role"])]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["init", "add", "set", "has", "employers", "list", "summary", "html"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--file", default="tracker.md")
    ap.add_argument("--stage")
    ap.add_argument("--url", default="")
    ap.add_argument("--note")
    ap.add_argument("--append")
    ap.add_argument("--date")
    a = ap.parse_args()
    path = Path(a.file)
    rows = load(path)

    if a.stage and a.stage not in STAGES:
        sys.exit(f"Unknown stage {a.stage!r}. Use one of: {', '.join(STAGES)}")

    if a.cmd == "init":
        if path.exists():
            sys.exit(f"{path} already exists")
        save(path, [])
        print(f"created {path}")
    elif a.cmd == "add":
        if len(a.args) < 2:
            sys.exit("add needs Company and Role")
        if match(rows, a.args[0], a.args[1]):
            sys.exit(f"already tracked: {a.args[0]} / {a.args[1]} (use set)")
        d = a.date or today()
        rows.append(dict(Company=a.args[0], Role=a.args[1], Stage=a.stage or "Applied", Applied=d,
                         **{"Last update": d}, Link=a.url, Notes=a.note or ""))
        save(path, rows)
        print(f"added {a.args[0]} / {a.args[1]} ({a.stage or 'Applied'})")
    elif a.cmd == "set":
        hits = match(rows, *a.args[:2])
        if len(hits) != 1:
            sys.exit(f"{len(hits)} rows match {a.args}; be more specific (add a role part)")
        r = hits[0]
        if a.stage:
            r["Stage"] = a.stage
        if a.note is not None:
            r["Notes"] = a.note
        if a.append:
            r["Notes"] = (r["Notes"] + " " + a.append).strip()
        r["Last update"] = a.date or today()
        save(path, rows)
        print(f"updated {r['Company']} / {r['Role']} -> {r['Stage']}")
    elif a.cmd == "has":
        hits = match(rows, *a.args[:2]) if a.args else []
        for r in hits:
            print(f"{r['Company']} | {r['Role']} | {r['Stage']} | {r['Applied']}")
        sys.exit(0 if hits else 1)
    elif a.cmd == "employers":
        for name, n in Counter(r["Company"] for r in rows).most_common():
            print(f"{n}\t{name}")
    elif a.cmd == "list":
        for r in rows:
            if not a.stage or r["Stage"] == a.stage:
                print(" | ".join(r[c] for c in COLS[:5]))
    elif a.cmd == "summary":
        n = Counter(r["Stage"] for r in rows)
        print(f"Total {len(rows)}: " + ", ".join(f"{s} {n[s]}" for s in STAGES if n[s]))
    elif a.cmd == "html":
        out = Path(a.args[0] if a.args else path.with_suffix(".html"))
        n = Counter(r["Stage"] for r in rows)
        body = []
        for s in STAGES:
            rs = [r for r in rows if r["Stage"] == s]
            if not rs:
                continue
            body.append(f"<h2>{html.escape(s)} ({len(rs)})</h2><table><tr>" +
                        "".join(f"<th>{c}</th>" for c in COLS if c != "Stage") + "</tr>")
            for r in rs:
                cells = []
                for c in COLS:
                    if c == "Stage":
                        continue
                    v = html.escape(r[c])
                    if c == "Link" and r[c].startswith("http"):
                        v = f'<a href="{v}">link</a>'
                    cells.append(f"<td>{v}</td>")
                body.append("<tr>" + "".join(cells) + "</tr>")
            body.append("</table>")
        css = ("body{font:13px system-ui,sans-serif;margin:24px;color:#111}table{border-collapse:collapse;width:100%;"
               "margin-bottom:18px}td,th{border:1px solid #ccc;padding:4px 6px;text-align:left;vertical-align:top}"
               "th{background:#f2f2f2}h2{font-size:15px;margin:18px 0 6px}")
        summary = f"Total {len(rows)} | " + " | ".join(f"{s}: {n[s]}" for s in STAGES if n[s])
        out.write_text(f"<!DOCTYPE html><meta charset='utf-8'><title>Applications</title><style>{css}</style>"
                       f"<h1>Applications</h1><p>{html.escape(summary)}</p>{''.join(body)}", encoding="utf-8")
        print(f"wrote {out}")


if __name__ == "__main__":
    main()
