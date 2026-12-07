#!/usr/bin/env python3
"""Build a tailored CV (max N pages) and an optional one-page cover letter from JSON.

Usage:
  python3 build.py <cv_base.json> <job.json> <out_dir> [--max-pages 2]

cv_base.json holds what every CV shares (name, contact, education, default skills).
job.json holds the tailored parts; any key in it overrides the base:
  {
    "key": "Acme_SWE",
    "profile": "Two or three sentences ...",
    "experience": [{"title": "<b>Intern</b>, Acme", "date": "Jun 2026 to Sep 2026",
                    "sub": "London, UK", "bullets": ["...", "..."]}],
    "projects":   [{"title": "<b>Project</b>", "date": "2026", "bullets": ["..."]}],
    "skills":     [["Programming", "Python, Java, SQL"]],
    "letter": {"to": ["Recruitment Team", "Acme", "London"], "re": "Software Placement (Ref 123)",
               "body": ["para 1", "para 2", "para 3"]}      # omit "letter" for no cover letter
  }
Text may use <b> and <i>. If the CV runs over the page limit, the builder drops the last
projects (keeping 2), then the last bullets of each job (keeping 2), and reports what it cut.
"""
import copy
import datetime
import glob
import json
import re
import sys
from pathlib import Path

try:
    from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_RIGHT
    from reportlab.lib.fonts import addMapping
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, KeepTogether, PageTemplate,
                                    Paragraph, Spacer, Table, TableStyle)
    from reportlab.platypus.flowables import HRFlowable
except ImportError:
    sys.exit("reportlab is missing: python3 -m venv ~/.jobkit-venv && ~/.jobkit-venv/bin/pip install reportlab")


def pick_font():
    """Use a clean sans font if one is installed, else ReportLab's built-in Helvetica."""
    families = [("Carlito", "Carlito-{}.ttf"), ("LiberationSans", "LiberationSans-{}.ttf"),
                ("DejaVuSans", "DejaVuSans{}.ttf"), ("Arial", "arial{}.ttf")]
    styles = {"Carlito": ["Regular", "Bold", "Italic", "BoldItalic"],
              "LiberationSans": ["Regular", "Bold", "Italic", "BoldItalic"],
              "DejaVuSans": ["", "-Bold", "-Oblique", "-BoldOblique"],
              "Arial": ["", "bd", "i", "bi"]}
    roots = ["/usr/share/fonts", "/usr/local/share/fonts", str(Path.home() / ".local/share/fonts"),
             "/Library/Fonts", "/System/Library/Fonts", str(Path.home() / "Library/Fonts"), "C:/Windows/Fonts"]
    for fam, pattern in families:
        found = []
        for s in styles[fam]:
            hits = [h for r in roots for h in glob.glob(f"{r}/**/{pattern.format(s)}", recursive=True)]
            if not hits:
                break
            found.append(hits[0])
        if len(found) == 4:
            names = [fam, fam + "-Bold", fam + "-Italic", fam + "-BoldItalic"]
            for n, f in zip(names, found):
                pdfmetrics.registerFont(TTFont(n, f))
            for (b, i), n in zip([(0, 0), (1, 0), (0, 1), (1, 1)], names):
                addMapping(fam, b, i, n)
            return names
    return ["Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Helvetica-BoldOblique"]


REG, BOLD, ITALIC, _ = pick_font()
M = 60
W = A4[0] - 2 * M
BODY = ParagraphStyle("b", fontName=REG, fontSize=11, leading=15.8)
JUST = ParagraphStyle("j", parent=BODY, alignment=TA_JUSTIFY)
RIGHT = ParagraphStyle("r", parent=BODY, alignment=TA_RIGHT)
CENTER = ParagraphStyle("c", parent=BODY, alignment=TA_CENTER, leading=17.8)
NAME = ParagraphStyle("n", parent=BODY, fontName=BOLD, fontSize=16, leading=20, alignment=TA_CENTER)
HEAD = ParagraphStyle("h", parent=BODY, fontName=BOLD)
BUL = ParagraphStyle("bu", parent=BODY, leftIndent=17, bulletIndent=2, spaceAfter=1.5)
ITAL = ParagraphStyle("i", parent=BODY, fontName=ITALIC)
ITALR = ParagraphStyle("ir", parent=RIGHT, fontName=ITALIC)
NOPAD = [(k, (0, 0), (-1, -1), 0) for k in ("LEFTPADDING", "RIGHTPADDING", "TOPPADDING", "BOTTOMPADDING")]


def esc(s):
    """Escape bare & (keep entities); <b>/<i> markup passes through."""
    return re.sub(r"&(?!#?\w+;)", "&amp;", s or "")


def P(text, style=BODY):
    return Paragraph(esc(text), style)


def row(left, right, lstyle=BODY, rstyle=RIGHT, indent=0):
    t = Table([[P(left, lstyle), P(right, rstyle)]], colWidths=[W * 0.72 - indent, W * 0.28])
    t.setStyle(TableStyle(NOPAD + [("VALIGN", (0, 0), (-1, -1), "TOP")]))
    if indent:
        t = Table([["", t]], colWidths=[indent, W - indent])
        t.setStyle(TableStyle(NOPAD))
    return t


def section(title):
    return [CondPageBreak(60), Spacer(1, 12), Paragraph(esc(title.upper()), HEAD),
            HRFlowable(width="100%", thickness=0.8, color="black", spaceBefore=1, spaceAfter=6)]


def entry(e):
    head = [row(e.get("title", ""), e.get("date", ""))]
    if e.get("sub") or e.get("sub_right"):
        head.append(row(e.get("sub", ""), e.get("sub_right", ""), ITAL, ITALR))
    for left, right in e.get("rows", []):
        head.append(row(left, right, indent=10))
    bullets = [Paragraph(esc(b), BUL, bulletText="•") for b in e.get("bullets", [])]
    return [KeepTogether(head + bullets[:2])] + bullets[2:] + [Spacer(1, 7)]


def footer_for(name):
    def footer(c, doc):
        c.saveState()
        c.setFont(REG, 10)
        c.drawRightString(A4[0] - M, 30, f"{name} | Page {doc.page}")
        c.restoreState()
    return footer


TITLES = {"profile": "Profile", "education": "Education", "experience": "Experience",
          "projects": "Projects and Awards", "skills": "Skills"}


def build_cv(path, d):
    doc = BaseDocTemplate(str(path), pagesize=A4, leftMargin=M, rightMargin=M, topMargin=52, bottomMargin=50,
                          title=f"{d['name']} CV", author=d["name"])
    doc.addPageTemplates([PageTemplate(frames=[Frame(M, 50, W, A4[1] - 102, 0, 0, 0, 0)],
                                       onPage=footer_for(d["name"]))])
    s = [P(d["name"], NAME)] + [P(line, CENTER) for line in d.get("contact", [])]
    titles = {**TITLES, **d.get("section_titles", {})}
    for sec in d.get("sections", list(TITLES)):
        if not d.get(sec):
            continue
        s += section(titles.get(sec, sec))
        if sec == "profile":
            s.append(P(d["profile"]))
        elif sec == "skills":
            t = Table([[P(k), P(v)] for k, v in d["skills"]], colWidths=[85, W - 85])
            t.setStyle(TableStyle(NOPAD + [("BOTTOMPADDING", (0, 0), (-1, -1), 2), ("VALIGN", (0, 0), (-1, -1), "TOP")]))
            s.append(t)
        else:
            for e in d[sec]:
                s += entry(e)
    doc.build(s)
    return doc.page


def build_letter(path, d):
    L = d["letter"]
    doc = BaseDocTemplate(str(path), pagesize=A4, leftMargin=M, rightMargin=M, topMargin=52, bottomMargin=40,
                          title=f"{d['name']} Cover Letter", author=d["name"])
    doc.addPageTemplates([PageTemplate(frames=[Frame(M, 40, W, A4[1] - 92, 0, 0, 0, 0)])])
    nm = ParagraphStyle("ln", parent=BODY, fontName=BOLD, fontSize=14, leading=18)
    today = datetime.date.today()
    s = [P(d["name"], nm), P(d.get("letter_contact", " | ".join(d.get("contact", [])))), Spacer(1, 10),
         P(L.get("date", f"{today.day} {today:%B %Y}")), Spacer(1, 10)]
    s += [P(line) for line in L.get("to", [])]
    s += [Spacer(1, 10), P(f"<b>Re: {L['re']}</b>"), Spacer(1, 8), P(L.get("greeting", "Dear Hiring Manager,")), Spacer(1, 6)]
    for para in L["body"]:
        s += [P(para, JUST), Spacer(1, 7)]
    s += [P(L.get("signoff", "Yours sincerely,")), Spacer(1, 22), P(d["name"])]
    doc.build(s)
    return doc.page


def trims(d):
    """Cuts to try, least valuable first. Each returns a description, or None if nothing to cut."""
    def drop_project():
        if len(d.get("projects", [])) > 2:
            return "project: " + re.sub(r"<[^>]+>", "", d["projects"].pop()["title"])
    def drop_bullet(i):
        exp = d.get("experience", [])
        if len(exp) > i and len(exp[i].get("bullets", [])) > 2:
            exp[i]["bullets"].pop()
            return f"last bullet of experience #{i + 1}"
    while True:
        cut = drop_project()
        if not cut:
            for i in reversed(range(len(d.get("experience", [])))):
                cut = drop_bullet(i)
                if cut:
                    break
        yield cut


def main():
    args = sys.argv[1:]
    max_pages = 2
    if "--max-pages" in args:
        i = args.index("--max-pages")
        max_pages = int(args[i + 1])
        del args[i:i + 2]
    if len(args) != 3:
        sys.exit(__doc__)
    base, job = (json.loads(Path(p).read_text(encoding="utf-8")) for p in args[:2])
    d = {**base, **job}
    key = d.get("key") or Path(args[1]).stem
    out = Path(args[2])
    out.mkdir(parents=True, exist_ok=True)
    prefix = d.get("file_prefix") or d["name"].replace(" ", "_")
    cv = out / f"{prefix}_CV_{key}.pdf"

    work = copy.deepcopy(d)
    pages, cuts = build_cv(cv, work), []
    for cut in trims(work):
        if pages <= max_pages or not cut:
            break
        cuts.append(cut)
        pages = build_cv(cv, work)
    print(f"CV: {cv} | pages {pages}" + (f" | trimmed: {'; '.join(cuts)}" if cuts else ""))
    if pages > max_pages:
        print(f"WARNING: still {pages} pages; shorten the profile or bullets by hand.")
    if d.get("letter", {}).get("body"):
        cl = out / f"{prefix}_Cover_Letter_{key}.pdf"
        lp = build_letter(cl, d)
        print(f"Letter: {cl} | pages {lp}" + ("  WARNING: over one page" if lp > 1 else ""))


if __name__ == "__main__":
    main()
