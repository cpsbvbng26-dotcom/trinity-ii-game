#!/usr/bin/env python3
"""Copies and metadata that must stay fixed.

1. SECURITY.md, .github/ISSUE_TEMPLATE/error-report.yml, .github/workflows/empty-issue.yml and the two files
   of the checked intake (.github/checked-intake/verify.js, .github/workflows/checked-intake.yml) are
   byte-identical copies of the canonical files in cpsbvbng26-dotcom. Their SHA-256 at the time of copying
   (2026-12-01, cpsbvbng26-dotcom main) is recorded here. When the canonical files change, the copies and
   these hashes change together. .github/checked-intake/config.json is this repository's own.
2. scripts/p23.py and scripts/p23_facets.py are unchanged copies of golden-window-resolution
   scripts/trinity/ (MIT); their SHA-256 is recorded here.
3. The title is the same string in CITATION.cff, both READMEs, the pdftitle of the LaTeX source and the
   metadata of the PDF; the \\title of the source has the same words.
4. The page count that both READMEs state is the page count of the PDF.

  python3 verification/check_copies.py             # the check
  python3 verification/check_copies.py --break     # changes copies, titles and the page count in memory; each must fail
  python3 verification/check_copies.py --rebuild   # also typesets the source twice in a temporary directory (pdflatex)
                                                   # and requires the same page count and title as the PDF here
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COPIES = {
    "SECURITY.md": "973a9630e16e0e5f91efa9ebb870ed3bfb51cd4a2e53693c94e68e321187785d",
    ".github/ISSUE_TEMPLATE/error-report.yml": "a2ea5cb043c2784103437f1a7a4bb54911313af48d08b7a20987102bc9410dd3",
    ".github/workflows/empty-issue.yml": "8a5ce275946c4e9258d2775be2cccd0ee39d8c54bf16baf97885a1aef4d3b072",
    ".github/checked-intake/verify.js": "640a886749427c3a92ddde825ad93b9f616541b14c47ca1f49a3adcf3cb1ab8c",
    ".github/workflows/checked-intake.yml": "66a93337e8a56c3ab35a4045764fe54350b165ba97c0139ce5d9ed6b9f669a5d",
    "scripts/p23.py": "48c6382459164e870eca78a11773016512ad5f3bd799efa23b4b050578612476",
    "scripts/p23_facets.py": "8d8e9c9cdc75a6ad25a6be5633a68ce19db81b551416014e8747cc5dfd268e61",
}
TITLE = ("Equilibrium payoffs of the three-player game in Trinity-Infinity Series II: "
         "the exact set for 1/2 ≤ δ ≤ 1/√2 and a sharp threshold")
TEX = "paper/trinity-ii-game.tex"
PDF = "paper/trinity-ii-game.pdf"
PAGES = {"README.md": r"紙面は (\d+) 頁です。", "README.en.md": r"The paper has (\d+) pages\."}


def sha(rel):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return None
    with open(p, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def copy_problems(hashes, want):
    errs = []
    for rel, w in want.items():
        got = hashes.get(rel)
        if got is None:
            errs.append(f"{rel}: missing")
        elif got != w:
            errs.append(f"{rel}: differs from the recorded copy (sha256 {got})")
    return errs


def pdf_info(path):
    import pypdf
    r = pypdf.PdfReader(path)
    return str((r.metadata or {}).get("/Title", "")), len(r.pages)


def title_problems(texts, pdf_title):
    errs = []
    for rel in ("CITATION.cff", "README.md", "README.en.md"):
        if TITLE not in texts[rel]:
            errs.append(f"{rel}: the title is missing or changed")
    tex = texts[TEX]
    if "pdftitle={" + TITLE + "}" not in tex:
        errs.append(f"{TEX}: pdftitle is not the title")
    m = re.search(r"\\title\{(.*?)\}\n\\author", tex, re.S)
    words = " ".join((m.group(1) if m else "").replace("~", " ").replace("\\\\", " ").split())
    for part in ("Equilibrium payoffs of the three-player game in Trinity-Infinity Series II:",
                 "the exact set for", "and a sharp threshold"):
        if part not in words:
            errs.append(f"{TEX}: \\title lacks '{part}'")
    if pdf_title != TITLE:
        errs.append(f"{PDF}: metadata title is not the title ({pdf_title!r})")
    return errs


def page_problems(texts, pages):
    errs = []
    for rel, pat in PAGES.items():
        m = re.search(pat, texts[rel])
        if not m or int(m.group(1)) != pages:
            errs.append(f"{rel}: the stated page count is not that of {PDF} ({pages})")
    return errs


def rebuild():
    tmp = tempfile.mkdtemp()
    try:
        for f in os.listdir(os.path.join(ROOT, "paper")):
            if f.endswith(".tex"):
                shutil.copy(os.path.join(ROOT, "paper", f), tmp)
        for _ in range(2):
            r = subprocess.run(["pdflatex", "-interaction=nonstopmode", "-halt-on-error", os.path.basename(TEX)],
                               cwd=tmp, capture_output=True, text=True)
            if r.returncode != 0:
                return [f"pdflatex failed: {r.stdout[-400:]}"]
        t1, p1 = pdf_info(os.path.join(tmp, os.path.basename(PDF)))
        t0, p0 = pdf_info(os.path.join(ROOT, PDF))
        errs = []
        if (t1, p1) != (t0, p0):
            errs.append(f"rebuilt PDF has title/pages {(t1, p1)}, the PDF here {(t0, p0)}")
        print(f"rebuilt the paper: {p1} pages, title as recorded: {t1 == TITLE}")
        return errs
    finally:
        shutil.rmtree(tmp)


WANT = COPIES


def state():
    texts = {rel: read(rel) for rel in ("CITATION.cff", "README.md", "README.en.md", TEX)}
    title, pages = pdf_info(os.path.join(ROOT, PDF))
    hashes = {rel: sha(rel) for rel in WANT}
    return texts, title, pages, hashes


def check(texts, title, pages, hashes):
    return copy_problems(hashes, WANT) + title_problems(texts, title) + page_problems(texts, pages)


def break_test():
    texts, title, pages, hashes = state()
    if check(texts, title, pages, hashes):
        print("break test: the unbroken state already fails")
        return 1
    bad = 0
    cases = [
        ("a changed copy of the error report form", (texts, title, pages, dict(hashes, **{".github/ISSUE_TEMPLATE/error-report.yml": "0" * 64}))),
        ("a missing checked-intake workflow", (texts, title, pages, dict(hashes, **{".github/workflows/checked-intake.yml": None}))),
        ("a changed copy of p23.py", (texts, title, pages, dict(hashes, **{"scripts/p23.py": "1" * 64}))),
        ("the title in CITATION.cff", (dict(texts, **{"CITATION.cff": texts["CITATION.cff"].replace("a sharp threshold", "a threshold")}), title, pages, hashes)),
        ("the title in README.en.md", (dict(texts, **{"README.en.md": texts["README.en.md"].replace("Series II: the exact", "Series II: an exact")}), title, pages, hashes)),
        ("the pdftitle in the source", (dict(texts, **{TEX: texts[TEX].replace("pdftitle={Equilibrium", "pdftitle={On equilibrium")}), title, pages, hashes)),
        ("the \\title in the source", (dict(texts, **{TEX: texts[TEX].replace("and a sharp threshold}", "and a threshold}")}), title, pages, hashes)),
        ("the title in the PDF", (texts, title.replace("sharp", "clear"), pages, hashes)),
        ("the page count", (texts, title, pages + 1, hashes)),
    ]
    for what, args in cases:
        caught = bool(check(*args))
        print(f"  {'caught' if caught else 'MISSED'}: {what}")
        bad += not caught
    print("break test: " + ("every change made the check fail, as it should" if not bad else f"{bad} problems"))
    return 1 if bad else 0


def main(argv):
    if "--break" in argv:
        return break_test()
    try:
        errs = check(*state())
    except ImportError:
        print("pypdf is not installed")
        return 1
    if "--rebuild" in argv:
        errs += rebuild()
    print(f"copies and metadata: {len(errs)} problems")
    for e in errs:
        print("  " + e)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
