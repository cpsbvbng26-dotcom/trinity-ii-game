#!/usr/bin/env python3
"""Text checks for every file in this repository, and for the text of the PDF.

1. No institutional affiliation, no self-assigned title, none of the items excluded by the owner's
   rules (the same terms as golden-window-resolution; they are assembled from parts, so this file
   does not contain them).
2. CITATION.cff has no affiliation field, does not list Claude or Anthropic as an author, and names no
   DOI for this paper: the paper has none (rule 1).
3. Every DOI written anywhere in the repository is one of the DOIS below: the owner's works, whose
   numbers the owner gave, and the works in the bibliography, each checked against OpenAlex on
   2026-12-01. A new DOI fails until it is added here with where it was checked.
4. The paper names Takuya Nemoto as its only author, keeps the disclosure of the use of a language
   model with the sentence "Claude is not an author.", the licence section, the statement that it is
   a draft that is not peer reviewed and not deposited, and the statement that the novelty judgement
   is provisional. Both READMEs say the same in their own language.

  python3 verification/check_text.py           # the check
  python3 verification/check_text.py --break   # injects each variant in memory; every one must fail
"""
import os
import re
import subprocess
import sys
import unicodedata

def u(*cps):
    return "".join(chr(c) for c in cps)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKIP_DIRS = {".git", "__pycache__"}
TEXT_EXT = {".md", ".tex", ".py", ".yml", ".yaml", ".cff", ".txt", ".json", ".log", ".out", ""}

Z = "z" + "en"
UNI = "univ"
DAI = (u(0x5927, 0x5b66))          # the two characters for "university"
KATA = (u(0x30bc, 0x30f3))          # katakana reading of the first part

PATTERNS = [
    (re.compile(Z + r"[\s\-_." + u(0x30fb) + "]*(" + DAI + "|" + UNI + ")"), "affiliation (university name)"),
    (re.compile(KATA + r"[\s" + u(0x30fb) + "]*" + DAI), "affiliation (university name, katakana)"),
    (re.compile(Z + r"\s*\.\s*ac\s*\.\s*jp"), "affiliation (university domain)"),
    (re.compile((u(0x72ec, 0x7acb, 0x7814, 0x7a76, 0x8005))), "self-assigned title"),
    (re.compile("independent" + r"\s+" + "researcher"), "self-assigned title"),
    (re.compile("consult" + ("ant|" + u(0x30b3, 0x30f3, 0x30b5, 0x30eb, 0x30bf, 0x30f3, 0x30c8))), "excluded title (rule 10)"),
    (re.compile((u(0x30e9, 0x30a4, 0x30d6, 0x914d, 0x4fe1) + "|live") + r"[\s-]*" + "stream"), "excluded activity (rule 10)"),
    (re.compile("sea" + ("land|" + u(0x30b7, 0x30fc, 0x30e9, 0x30f3, 0x30c9))), "excluded title (rule 10, the principality)"),
]


def norm(text):
    return unicodedata.normalize("NFKC", text).casefold()


def scan_text(name, text):
    hits = []
    t = norm(text)
    for pat, what in PATTERNS:
        for m in pat.finditer(t):
            line = t.count("\n", 0, m.start()) + 1
            hits.append(f"{name}:{line}: {what}")
    return hits


def files():
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns if d not in SKIP_DIRS]
        for fn in fns:
            yield os.path.join(dp, fn)


def pdf_text(path):
    try:
        import pypdf
    except ImportError:
        return None
    r = pypdf.PdfReader(path)
    meta = " ".join(str(v) for v in (r.metadata or {}).values())
    return meta + "\n" + "\n".join(p.extract_text() or "" for p in r.pages)


# DOI -> where the number comes from.
DOIS = {
    "10.6084/m9.figshare.35050300": "owner (2026-11-18)",
    "10.5281/zenodo.22058624": "owner (trinity-infinity README)",
    "10.5281/zenodo.22058777": "owner (trinity-infinity README)",
    "10.5281/zenodo.22058964": "owner (trinity-infinity README)",
    "10.2307/2938299": "OpenAlex, 2026-12-01", "10.2307/1911077": "OpenAlex, 2026-12-01",
    "10.2307/1911307": "OpenAlex, 2026-12-01", "10.2307/2296617": "OpenAlex, 2026-12-01",
    "10.1016/0899-8256(91)90035-d": "OpenAlex, 2026-12-01", "10.1006/game.1994.1012": "OpenAlex, 2026-12-01",
    "10.1111/1468-0262.00445": "OpenAlex, 2026-12-01", "10.3982/te1302": "OpenAlex, 2026-12-01",
    "10.1007/s10614-011-9308-5": "OpenAlex, 2026-12-01", "10.1142/s0218348x14500169": "OpenAlex, 2026-12-01",
    "10.1016/j.dam.2019.01.026": "OpenAlex, 2026-12-01", "10.3390/g9030047": "OpenAlex, 2026-12-01",
    "10.3390/g8040047": "OpenAlex, 2026-12-01", "10.1007/s00182-009-0219-9": "OpenAlex, 2026-12-01",
    "10.1016/0022-0531(91)90163-x": "OpenAlex, 2026-12-01", "10.1006/game.2001.0901": "OpenAlex, 2026-12-01",
}
DOI_RE = re.compile(r"10\.\d{4,9}/[^\s\"'`<>{}|,;]+")


def doi_problems(name, text):
    out = []
    for m in DOI_RE.finditer(text):
        doi = m.group(0).rstrip(".)]").lower()
        if doi.count("(") > doi.count(")"):
            doi += ")"
        if doi not in DOIS:
            out.append(f"{name}: DOI {doi} is not one received or checked (rule 1)")
    return out


def citation_problems(t):
    out = []
    if re.search(r"^\s*affiliation\s*:", t, re.M):
        out.append("CITATION.cff: has an affiliation field")
    authors = t.split("authors:", 1)[1].split("\n\S", 1)[0] if "authors:" in t else ""
    if "claude" in authors.lower() or "anthropic" in authors.lower():
        out.append("CITATION.cff: Claude or Anthropic listed among the authors")
    head = t.split("references:", 1)[0]
    if re.search(r"^(identifiers|doi)\s*:", head, re.M):
        out.append("CITATION.cff: names a DOI or identifier for this paper, which has none")
    if "Claude は著者ではありません。" not in t:
        out.append("CITATION.cff: the disclosure sentence is missing")
    return out


PAPER = "paper/trinity-ii-game.tex"
PAPER_NEEDLES = (r"\section*{Disclosure of the use of a language model}", "Claude Code (Anthropic)",
                 "Claude is not an author.", r"\section*{Licence}", "(CC BY 4.0)", "MIT licence",
                 "Not peer reviewed.", "Not deposited on any preprint server or DOI service, and without a DOI.",
                 "The novelty statements in Table~\\ref{tab:status} are therefore provisional.")
README_NEEDLES = {
    "README.md": ("これは草稿です。", "査読を受けていません。", "プレプリントの場にも、DOI を付ける場にも置いていません。",
                  "この稿には DOI がありません。", "### 新しさの判定は、暫定です", "Claude は著者ではありません。",
                  "Trinity-Infinity Series II そのものには、数学として新しいものはありません。"),
    "README.en.md": ("This is a draft.", "It has not been peer reviewed.",
                     "It has not been deposited on any preprint server or with any service that assigns DOIs.",
                     "It has no DOI.", "### The novelty judgement is provisional", "Claude is not an author.",
                     "Trinity-Infinity Series II itself contains no new mathematics."),
}


def paper_problems(t):
    out = []
    authors = re.findall(r"\\author\{([^}]*)\}", t)
    if authors != ["Takuya Nemoto"]:
        out.append(f"{PAPER}: the author line is not exactly Takuya Nemoto ({authors})")
    flat = " ".join(t.split())
    for needle in PAPER_NEEDLES:
        if needle not in flat:
            out.append(f"{PAPER}: missing '{needle}'")
    return out


def readme_problems(rel, t):
    return [f"{rel}: missing '{n}'" for n in README_NEEDLES[rel] if n not in t]


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def run():
    hits = []
    pdfs = 0
    for path in files():
        rel = os.path.relpath(path, ROOT)
        ext = os.path.splitext(path)[1].lower()
        if ext == ".pdf":
            t = pdf_text(path)
            if t is None:
                hits.append(f"{rel}: pypdf is not installed, PDF not checked")
                continue
            pdfs += 1
        elif ext in TEXT_EXT:
            try:
                t = open(path, encoding="utf-8").read()
            except UnicodeDecodeError:
                continue
        else:
            continue
        hits += scan_text(rel, t)
        if rel != os.path.join("verification", "check_text.py"):
            # In the PDF a DOI can break at a hyphen at the end of a line; join it again.
            hits += doi_problems(rel, re.sub(r"-[ \t]*\n[ \t]*", "-", t) if ext == ".pdf" else t)
    hits += citation_problems(read("CITATION.cff"))
    hits += paper_problems(read(PAPER))
    for rel in README_NEEDLES:
        hits += readme_problems(rel, read(rel))
    return hits, pdfs


def break_test():
    variants = [
        Z.upper() + DAI, Z.upper() + " University", Z.capitalize() + " university",
        unicodedata.normalize("NFKC", Z.upper()).translate({ord(c): ord(c) + 0xFEE0 for c in "ZEN"}) + DAI,
        Z.upper() + "-Univ.", KATA + DAI, Z + ".ac.jp",
        "Independent " + "Researcher", (u(0x72ec, 0x7acb, 0x7814, 0x7a76, 0x8005)),
    ]
    bad = 0

    def report(what, caught):
        nonlocal bad
        print(f"  {'caught' if caught else 'MISSED'}: {what}")
        bad += not caught

    for v in variants:
        report(repr(v), bool(scan_text("injected", "Affiliation: " + v + "\n")))
    if scan_text("clean", "Takuya Nemoto. No affiliation. citizen, frozen, Zenodo.\n"):
        print("  false positive on clean text")
        bad += 1
    report("an unchecked DOI", bool(doi_problems("injected", "see doi:10.5281/zenodo.99999999.")))
    if doi_problems("clean", "doi:10.6084/m9.figshare.35050300. doi:10.1016/0899-8256(91)90035-d."):
        print("  false positive on known DOIs")
        bad += 1
    cff = read("CITATION.cff")
    if citation_problems(cff):
        print("  CITATION.cff already fails")
        return bad + 1
    for what, t2 in (("an affiliation", cff.replace("    orcid: https://orcid.org/0009-0000-1406-0547\nrepository",
                                                    "    orcid: https://orcid.org/0009-0000-1406-0547\n    affiliation: x\nrepository", 1)),
                     ("Claude as author", cff.replace("authors:\n  - family-names: Nemoto", "authors:\n  - name: Claude\n  - family-names: Nemoto", 1)),
                     ("a DOI for this paper", cff.replace("license:\n", "doi: 10.5281/zenodo.1\nlicense:\n", 1)),
                     ("the disclosure removed", cff.replace("Claude は著者ではありません。", ""))):
        report("CITATION.cff: " + what, bool(citation_problems(t2)))
    t = read(PAPER)
    for old, new, what in (("Claude is not an author.", "", "disclosure sentence removed"),
                           (r"\author{Takuya Nemoto}", r"\author{Takuya Nemoto}\n\author{Claude}", "Claude added as author"),
                           ("(CC BY 4.0)", "(CC BY-NC 4.0)", "licence changed"),
                           ("Not peer reviewed.", "Peer reviewed.", "draft statement changed"),
                           ("are therefore provisional.", "are final.", "provisional novelty removed")):
        report(f"{PAPER}: {what}", bool(paper_problems(t.replace(old, new, 1))))
    for rel, needles in README_NEEDLES.items():
        r = read(rel)
        for n in needles:
            report(f"{rel}: '{n[:30]}' removed", bool(readme_problems(rel, r.replace(n, ""))))
    return bad


def main(argv):
    if "--break" in argv:
        bad = break_test()
        print("break test: " + ("every variant failed the check, as it should" if not bad else f"{bad} problems"))
        return 1 if bad else 0
    hits, pdfs = run()
    print(f"text check: {pdfs} PDF(s) and all text files scanned, {len(hits)} problems")
    for h in hits:
        print("  " + h)
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
