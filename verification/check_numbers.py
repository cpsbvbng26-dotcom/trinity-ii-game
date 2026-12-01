#!/usr/bin/env python3
"""Every number printed in the paper and in the READMEs, against the outputs of the scripts.

The outputs are read from expected/ (run_scripts.py keeps them equal to what the scripts print) and the
certificates from scripts/certs.json. A number in the text that has no line here is not checked, so a new
number comes with a new line (rule 5).

CITED lists the numbers that the paper quotes from the earlier preprint (Figshare
10.6084/m9.figshare.35050300). They were compared on 2026-12-01 with that preprint's source
(golden-window-resolution, paper/golden-window-resolution.tex) and with its outputs
expected/trinity/run_p23_scan.out and run_diff_check.out; here only their wording is pinned.

  python3 verification/check_numbers.py           # the check
  python3 verification/check_numbers.py --break   # changes numbers in the text and in the outputs in memory; each must fail
"""
import json
import os
import re
import sys
from fractions import Fraction

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))

CITED = [
    "proved the equality $\\E=\\Pt$ only at nine rational values of $\\delta$",
    "\\cite[Rem.~8.5]{GW} had numerics at two values",
    "29 at $0.71$--$0.75$, 47 at $0.8$, 83 at $0.9$ in \\cite{GW}",
    "九つの有理数の δ でだけ証明しました",
    "前の稿は二つの値の数値だけだった",
    "at nine rational values of δ only",
    "the earlier preprint had numerics at two values only",
]


def read(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as fh:
        return fh.read()


def load():
    out = {f[:-4]: read(os.path.join("expected", f)) for f in os.listdir(os.path.join(ROOT, "expected")) if f.endswith(".out")}
    texts = {"paper": " ".join(read("paper/trinity-ii-game.tex").split()), "ja": read("README.md"), "en": read("README.en.md")}
    certs = json.loads(read("scripts/certs.json"))
    return texts, out, certs


def facts(out, certs):
    """Numbers computed from the outputs and the certificates."""
    import sympy as sp
    from p23_facets import P23
    d = sp.symbols("d", positive=True)
    f = {}
    m = re.search(r"(\d+) labelled vertices; (\d+) facets", out["sym"])
    f["vertices"], f["facets"] = int(m.group(1)), int(m.group(2))
    f["vertices_half"] = len(P23(Fraction(1, 2)))
    new = re.search(r"new facets \[([\d, ]*)\]", out["make_tables"]).group(1)
    f["new_facets"] = len([x for x in new.split(",") if x.strip()])
    f["certs"] = sum(len(v) for v in certs.values())
    f["cert_keys"] = len(certs)
    zero = one = other = 0
    other_ok = True
    for v in certs.values():
        for c in v:
            rs = sp.cancel(sp.sympify(c["rowsum"], locals={"d": d}))
            if rs == 0:
                zero += 1
            elif rs == 1:
                one += 1
            else:
                other += 1
                num = sp.Poly(sp.numer(sp.together(rs)), d)
                roots_inside = [r for r in num.real_roots() if sp.Rational(1, 2) < r < 1]
                mid = rs.subs(d, sp.Rational(3, 4))
                other_ok &= rs.subs(d, sp.Rational(1, 2)) == 0 and not roots_inside and 0 < mid < 1 and \
                    not [r for r in sp.Poly(sp.numer(sp.together(1 - rs)), d).real_roots() if sp.Rational(1, 2) < r < 1]
    f["only_known"], f["sum_one"], f["sum_other"], f["sum_other_ok"] = zero, one, other, other_ok
    f["fail_short"] = re.search(r"\[1/2, sqrt\(2\)/2\]: (\d+) certificates, failing: (\d+)", out["verify_certs"]).groups()
    f["fail_long"] = re.search(r"\[1/2, 1\): (\d+) certificates, failing: (\d+)", out["verify_certs_half_open"]).groups()
    gen = re.findall(r"^(\w+) \[\('(\w+)', ([\d.]+), ([\d.]+)\)\]$", out["gen"], re.M)
    f["gen_rows"] = len(gen)
    f["gen_D_short"] = sum(1 for lab, _, lo, hi in gen if lab.startswith("D") and hi == "0.707107")
    f["gen_rest_full"] = sum(1 for lab, _, lo, hi in gen if not lab.startswith("D") and hi == "1.0")
    poly = re.search(r"vol P23\(delta\) = \((.*)\)/8", out["volume"]).group(1)
    f["poly"] = poly
    P = sp.sympify(poly, locals={"d": d}) / 2  # 4 * vol = poly / 2
    f["poly_half"], f["poly_one"] = P.subs(d, sp.Rational(1, 2)), P.subs(d, 1)
    rows = re.findall(r"^([\d.]+) (\S+) (\S+)$", out["volume"], re.M)
    f["volume_rows"] = len(rows)
    f["volume_rows_agree"] = all(abs(float(a) - float(b)) < 1e-9 for _, a, b in rows)
    j = re.findall(r"delta ([\d.]+) iterations \d+ directions (\d+): .* min (\S+) max (\S+)", out.get("jyc_check", ""))
    f["jyc"] = {float(a): (int(n), float(lo), float(hi)) for a, n, lo, hi in j}
    f["bp23"] = {float(a): int(n) for a, n in re.findall(r"^delta ([\d.]+) \|P23\| 23 vol \S+ \|B\(P23\)\| (\d+)", out["bp23"], re.M)}
    return f


def problems(texts, f):
    P, JA, EN = texts["paper"], texts["ja"], texts["en"]
    errs = []

    def need(ok, what):
        if not ok:
            errs.append(what)

    words = {12: "twelve", 23: "23", 24: "24", 90: "Ninety", 96: "96"}
    need(f["vertices"] == 23 and "convex hull $\\Pt$ of 23 explicit points" in P and "There are 23 distinct points" in P
         and "has 23 extreme points" in P and "Let $\\delta\\in[\\frac12,1)$ and let $x$ be one of the 23 points" in P
         and "23 点の凸包" in JA and "23 points" in EN, "23 vertices: paper or READMEs differ from sym.out")
    need(f["vertices_half"] == 14 and "and 14 at $\\delta=\\frac12$" in P and "($14$ at $\\delta=\\frac12$)" in P,
         "14 vertices at delta = 1/2")
    need("(3, 6, 6 and 6 in the four families)" in P, "the family sizes 3, 6, 6, 6")
    need(f["facets"] == 24 and "with the 24 pairs" in P and "the 24 inequalities of Lemma" in P and "24-inequality system" in P
         and "P23(δ) の面は 24 枚あります" in JA and "P23(δ) has 24 facets" in EN, "24 facets")
    need(f["new_facets"] == 12 and "Twelve of the inequalities" in P and "Call the other twelve" in P
         and "残りの 12 枚が新しい面です" in JA and "The other twelve are the new facets" in EN, "12 new facets")
    need(f["certs"] == 96 and f["cert_keys"] == 12 * 8 and "96 linear-programming dual certificates" in P
         and "reads the 96 certificates" in P and "The 96 certificates of Lemma" in P
         and "証明書は 96 個です" in JA and "96 in all" in EN, "96 certificates")
    need(f["only_known"] == 90 and "Ninety of the certificates use only the twelve known facets" in P
         and "96 個のうち 90 個は" in JA and "Of the 96, 90 use only" in EN, "90 certificates use only the known facets")
    need(f["sum_one"] == 3 and "three have the sum equal to~1" in P, "3 certificates with sum 1")
    need(f["sum_other"] == 3 and f["sum_other_ok"]
         and "three have a sum that is $0$ at $\\delta=\\frac12$ and lies in $(0,1)$ on $(\\frac12,1)$" in P,
         "3 certificates with a sum 0 at 1/2 and in (0,1) on (1/2,1)")
    need(f["fail_short"] == ("96", "0") and f["fail_long"] == ("96", "0"), "verify_certs: not 96 certificates with 0 failing")
    need(f["gen_rows"] == 23 and f["gen_D_short"] == 6 and f["gen_rest_full"] == 17
         and "exactly $[\\frac12,1/\\sqrt2]$ for the family $D$" in P and "D の族の 6 点だけ" in JA
         and "Only the 6 points of family D" in EN and "none of the six points $D_{ijk}$" in P, "generation: the 6 points of D")
    need(f["poly"] == "8*d**5 - 24*d**4 + 29*d**3 - 25*d**2 + 19*d - 3"
         and P.count("\\frac12(8\\d^5-24\\d^4+29\\d^3-25\\d^2+19\\d-3)") == 1
         and "\\tfrac12\\bigl(8\\delta^5-24\\delta^4+29\\delta^3-25\\delta^2+19\\delta-3\\bigr)" in P
         and "½(8δ⁵ − 24δ⁴ + 29δ³ − 25δ² + 19δ − 3)" in JA and "½(8δ⁵ − 24δ⁴ + 29δ³ − 25δ² + 19δ − 3)" in EN,
         "the volume polynomial")
    need(str(f["poly_half"]) == "21/16" and "equals $\\frac{21}{16}$ at $\\delta=\\frac12$" in P, "the volume at 1/2 is 21/16")
    need(f["poly_one"] == 2 and "tends to~2" in P, "the volume tends to 2")
    need(f["volume_rows_agree"] and f["volume_rows"] == 5 and "checked against a floating-point convex hull at five values" in P,
         "the volume against a floating-point hull at five values")
    j = f["jyc"]
    first, last = (0.52, 0.55, 0.62, 0.69, 0.7071), (0.72, 0.75, 0.8)
    need(set(j) == set(first + last), f"jyc_check: the deltas are {sorted(j)}")
    if set(j) == set(first + last):
        need(all(n == 64 for n, _, _ in j.values()) and f["facets"] + 40 == 64
             and "with 64 directions (the facet normals of $\\Pt$ and 40 random ones)" in P, "jyc: 64 directions")
        need(all(max(abs(lo), abs(hi)) <= 2e-10 for d, (n, lo, hi) in j.items() if d in first)
             and "to within $2\\times10^{-10}$ at $\\delta=0.52,0.55,0.62,0.69,0.7071$" in P, "jyc: within 2e-10 below 1/sqrt2")
        need(all(hi <= 3e-11 for d, (n, lo, hi) in j.items() if d in last)
             and "it never exceeds it by more than $3\\times10^{-11}$" in P, "jyc: never above by more than 3e-11")
        lows = sorted(-lo for d, (n, lo, hi) in j.items() if d in last)
        need(f"{lows[0]:.1e}" == "1.4e-03" and f"{lows[-1]:.1e}" == "8.4e-03"
             and "falls below it by $1.4\\times10^{-3}$ to $8.4\\times10^{-3}$ in some directions" in P,
             "jyc: below by 1.4e-3 to 8.4e-3")
    need(all(f["bp23"].get(x) == 35 for x in (0.71, 0.72, 0.75)) and "$B(\\Pt)$ has 35 vertices at $\\delta=0.71$--$0.75$" in P,
         "bp23: 35 vertices at 0.71-0.75")
    need("$|A|=8$ profiles" in P and "within the bound $3|A|$" in P and 23 <= 3 * 8, "23 extreme points within 3|A|")
    for c in CITED:
        need(" ".join(c.split()) in P or c in JA or c in EN, f"cited wording changed: {c}")
    return errs


def break_test():
    texts, out, certs = load()
    f = facts(out, certs)
    if problems(texts, f):
        print("break test: the unbroken state already fails")
        return 1
    bad = 0
    cases = [
        ("paper: Ninety -> Ninety-one", "paper", "Ninety of the certificates", "Ninety-one of the certificates"),
        ("paper: 24 pairs -> 25 pairs", "paper", "with the 24 pairs", "with the 25 pairs"),
        ("paper: a coefficient of the volume", "paper", "29\\d^3", "28\\d^3"),
        ("paper: 21/16 -> 21/15", "paper", "\\frac{21}{16}", "\\frac{21}{15}"),
        ("paper: 64 directions -> 60", "paper", "with 64 directions", "with 60 directions"),
        ("paper: 35 vertices -> 36", "paper", "has 35 vertices", "has 36 vertices"),
        ("paper: 2e-10 -> 2e-12", "paper", "$2\\times10^{-10}$", "$2\\times10^{-12}$"),
        ("paper: cited 83 -> 84", "paper", "83 at $0.9$", "84 at $0.9$"),
        ("README.md: 90 -> 91", "ja", "96 個のうち 90 個は", "96 個のうち 91 個は"),
        ("README.en.md: 24 facets -> 23", "en", "P23(δ) has 24 facets", "P23(δ) has 23 facets"),
        ("README.en.md: 6 points of D -> 5", "en", "Only the 6 points", "Only the 5 points"),
    ]
    for what, key, old, new in cases:
        t2 = dict(texts)
        assert old in t2[key], what
        t2[key] = t2[key].replace(old, new, 1)
        caught = bool(problems(t2, f))
        print(f"  {'caught' if caught else 'MISSED'}: {what}")
        bad += not caught
    out_cases = [
        ("verify_certs: one failing", "verify_certs", "failing: 0", "failing: 1"),
        ("gen: a D point generated up to 1", "gen", "D012 [('CDD', 0.5, 0.707107)]", "D012 [('CDD', 0.5, 1.0)]"),
        ("jyc: a value above 2e-10 below 1/sqrt2", "jyc_check", "max 1.29e-10", "max 3.29e-10"),
        ("jyc: a value 4e-11 above P23 at 0.8", "jyc_check", "max 2.07e-11", "max 4.07e-11"),
        ("sym: 25 facets", "sym", "; 24 facets", "; 25 facets"),
    ]
    for what, key, old, new in out_cases:
        o2 = dict(out)
        assert old in o2[key], what
        o2[key] = o2[key].replace(old, new, 1)
        try:
            caught = bool(problems(texts, facts(o2, certs)))
        except (AttributeError, ValueError):
            caught = True
        print(f"  {'caught' if caught else 'MISSED'}: {what}")
        bad += not caught
    c2 = json.loads(json.dumps(certs))
    k = next(iter(c2))
    c2[k] = c2[k] + c2[k]
    caught = bool(problems(texts, facts(out, c2)))
    print(f"  {'caught' if caught else 'MISSED'}: certs.json: a duplicated certificate")
    bad += not caught
    print("break test: " + ("every change made the check fail, as it should" if not bad else f"{bad} problems"))
    return 1 if bad else 0


def main(argv):
    if "--break" in argv:
        return break_test()
    texts, out, certs = load()
    errs = problems(texts, facts(out, certs))
    print(f"numbers: {len(errs)} problems")
    for e in errs:
        print("  " + e)
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
