#!/usr/bin/env python3
"""Run the scripts of the paper and compare their output with expected/, byte for byte.

Usage: python3 verification/run_scripts.py [group ...]
Groups (default: all):
  proofs    the exact computations the proofs rest on (sym, incid, endpoint, verify_certs on both
            intervals, gen, volume)
  numerics  the floating-point computations of Section 6, which are not part of any proof
            (bp23, jyc_check; jyc_check takes about seven minutes)
  tables    scripts/make_tables.py writes the two tables into a temporary directory; they must equal
            paper/facets_table.tex and paper/certs_table.tex
  search    scripts/cert.py searches for the certificates again (seconds); its output
            certs_search.json must equal scripts/certs.json, so the shipped certificates are the ones
            the search finds

The exact scripts use sympy with rational arithmetic, and the floating-point ones use a fixed random
seed, so every output is deterministic. A difference fails the check. Nothing in expected/ is
rewritten by this script.
"""
import filecmp
import os
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
EXPECTED = os.path.join(ROOT, "expected")

# (expected output name, script, arguments)
GROUPS = {
    "proofs": [
        ("sym", "sym.py", []),
        ("incid", "incid.py", ["1/2", "1"]),
        ("endpoint", "endpoint.py", []),
        ("verify_certs", "verify_certs.py", []),
        ("verify_certs_half_open", "verify_certs.py", ["1/2", "1"]),
        ("gen", "gen.py", []),
        ("volume", "volume.py", []),
    ],
    "numerics": [
        ("bp23", "bp23.py", []),
        ("jyc_check", "jyc_check.py", []),
    ],
}


def run(name, script, args, extra=None):
    t0 = time.time()
    res = subprocess.run([sys.executable, script] + args + (extra or []), cwd=SCRIPTS,
                         capture_output=True, text=True)
    got = res.stdout + res.stderr
    with open(os.path.join(EXPECTED, name + ".out"), encoding="utf-8") as fh:
        want = fh.read()
    ok = res.returncode == 0 and got == want
    print(f"{'ok  ' if ok else 'FAIL'} {name} ({time.time() - t0:.0f}s)", flush=True)
    if not ok:
        for i, (a, b) in enumerate(zip(want.splitlines(), got.splitlines())):
            if a != b:
                print(f"  first difference at line {i + 1}:\n  want: {a}\n  got:  {b}")
                break
        else:
            print(f"  rc={res.returncode}; line counts: want {len(want.splitlines())}, got {len(got.splitlines())}")
    return ok


def tables():
    tmp = tempfile.mkdtemp()
    try:
        ok = run("make_tables", "make_tables.py", [tmp])
        for f in ("facets_table.tex", "certs_table.tex"):
            same = filecmp.cmp(os.path.join(tmp, f), os.path.join(ROOT, "paper", f), shallow=False)
            print(f"{'ok  ' if same else 'FAIL'} paper/{f} equals the regenerated table")
            ok = ok and same
        return ok
    finally:
        shutil.rmtree(tmp)


def search():
    out = os.path.join(SCRIPTS, "certs_search.json")
    if os.path.exists(out):
        os.remove(out)
    ok = run("cert", "cert.py", [])
    same = os.path.exists(out) and filecmp.cmp(out, os.path.join(SCRIPTS, "certs.json"), shallow=False)
    print(f"{'ok  ' if same else 'FAIL'} scripts/certs_search.json equals scripts/certs.json")
    if os.path.exists(out):
        os.remove(out)
    return ok and same


def main(argv):
    groups = argv or ["proofs", "tables", "numerics", "search"]
    failed = []
    for g in groups:
        if g == "tables":
            if not tables():
                failed.append("tables")
        elif g == "search":
            if not search():
                failed.append("search")
        elif g in GROUPS:
            for name, script, args in GROUPS[g]:
                if not run(name, script, args):
                    failed.append(f"{g}/{name}")
        else:
            print(f"unknown group {g}")
            return 2
    print(f"groups {', '.join(groups)}: {len(failed)} failed")
    for f in failed:
        print("  " + f)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
