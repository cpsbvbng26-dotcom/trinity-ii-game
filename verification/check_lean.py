#!/usr/bin/env python3
"""lean/ の Lean のソースに、sorry・admit・独自の axiom の宣言が無いことを確かめる。

    python3 verification/check_lean.py          # 確かめる
    python3 verification/check_lean.py --break  # 壊した写しで、どれも捕まることを確かめる

注釈（-- と /- -/）は取り除いてから数える。注釈の中で言及するのはかまわない。
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEAN = os.path.join(ROOT, "lean")
BAD = re.compile(r"\b(?:sorry|admit)\b|^\s*(?:(?:private|protected|noncomputable)\s+)*axiom\b", re.M)


def code(text):
    out, i, depth = [], 0, 0
    while i < len(text):
        two = text[i:i + 2]
        if depth == 0 and two == "--":
            j = text.find("\n", i); i = len(text) if j < 0 else j; continue
        if two == "/-": depth += 1; i += 2; continue
        if depth and two == "-/": depth -= 1; i += 2; continue
        if not depth: out.append(text[i])
        i += 1
    return "".join(out)


def sources():
    out = {}
    for dp, dns, fns in os.walk(LEAN):
        dns[:] = [d for d in dns if d != ".lake"]
        for f in fns:
            if f.endswith(".lean"):
                p = os.path.join(dp, f)
                out[os.path.relpath(p, ROOT)] = open(p, encoding="utf-8").read()
    return out


def problems(srcs):
    return ["%s: %s" % (n, m.group(0).strip()) for n, t in sorted(srcs.items()) for m in BAD.finditer(code(t))]


def main():
    srcs = sources()
    if not srcs:
        print("lean/ に .lean のファイルがありません"); return 1
    if "--break" in sys.argv:
        first = sorted(srcs)[0]
        ways = [("sorry を一つ足す", "\ntheorem broken_a : True := by sorry\n"),
                ("admit を一つ足す", "\ntheorem broken_b : True := by admit\n"),
                ("axiom を一つ足す", "\naxiom broken_c : False\n"),
                ("private axiom を一つ足す", "\nprivate axiom broken_d : False\n")]
        missed = [label for label, extra in ways if not problems(dict(srcs, **{first: srcs[first] + extra}))]
        safe = problems(dict(srcs, **{first: srcs[first] + "\n-- sorry in a comment\n/- admit, axiom -/\n"}))
        print("壊し方 %d 通り、捕まらなかったもの %d 通り。注釈の中の言及は %s" % (len(ways), len(missed), "通した" if not safe else "誤って止めた"))
        return 1 if missed or safe else 0
    bad = problems(srcs)
    for b in bad: print("FAIL", b)
    print("lean/ の .lean %d 本、sorry・admit・独自の axiom の宣言 %d 件" % (len(srcs), len(bad)))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
