# trinity-ii-game

Equilibrium payoffs of the three-player game in Trinity-Infinity Series II: the exact set for 1/2 ≤ δ ≤ 1/√2 and a sharp threshold

Type: mathematics paper (draft) · Status: draft, version 0.1 (2026-12-01)

[日本語](README.md)

## Status of this paper

This is a draft.
It has not been peer reviewed.
It has not been deposited on any preprint server or with any service that assigns DOIs.
It has no DOI.
On 2026-12-01 the author decided to keep it in this repository rather than on a preprint server.

The paper has 10 pages.
The source is `paper/trinity-ii-game.tex` and the typeset PDF is `paper/trinity-ii-game.pdf`.

## What is new and what is not

Trinity-Infinity Series II itself contains no new mathematics.
Its operator is an affine iteration and a special case of the Friedkin–Johnsen model.
That assessment is the one in the trinity-infinity errata, and this paper does not change it.

This paper is about the three-player prisoner's dilemma that Section 4 of Series II uses as an example.
E(δ) is the set of payoffs of pure-strategy subgame-perfect equilibria with public randomization when the game is repeated with discount factor δ.

The earlier preprint (Figshare `10.6084/m9.figshare.35050300`, Section 8) proved that E(δ) equals the convex hull P23(δ) of 23 points at nine rational values of δ only.
The new results of this paper are these four.

| result | content | status |
| --- | --- | --- |
| Theorem 5 | E(δ) ⊆ P23(δ) for every 1/2 ≤ δ < 1 | new; exact computer-assisted proof |
| Theorem 6 | E(δ) = P23(δ) for every 1/2 ≤ δ ≤ 1/√2 | new; the earlier preprint proved it at nine values only |
| Theorem 7 | E(δ) ≠ P23(δ) for every 1/√2 < δ < 1 | new; the earlier preprint had numerics at two values only |
| Corollary 8 | the volume of E(δ) for 1/2 ≤ δ ≤ 1/√2 is ½(8δ⁵ − 24δ⁴ + 29δ³ − 25δ² + 19δ − 3) | new; follows from Theorem 6 |

Sections 2 and 3 of the paper restate, with proofs, results of Section 8 of the earlier preprint.
The status table of the paper separates the restated results from the new ones.
E(δ) for δ above 1/√2 is still unknown.
Whether E(δ) changes when mixed actions are allowed is also unknown.

### The novelty judgement is provisional

The closest earlier work is Stahl (1991) and Berg–Kärki (2018).
Neither full text could be read from the environment in which this paper was written.
"Not found in the literature" is therefore a judgement that includes works whose full text was not read.
Section 8 of the paper says which works were read and how far.

### Correction of the Series II example

Section 4 of Series II prints that the payoff (2,4,2) is "eventually sustainable".
That is false.
(2,4,2) is not an equilibrium payoff for any δ < 1.
Remark 4 of the paper states this.
The frozen PDF of Series II is not changed.
The correction is entry E7 of the trinity-infinity errata.

## How the proof is built

The proofs use a computer, and every step is exact.
Every coefficient is a rational function of δ.
Its sign on an interval is decided by isolating the real roots of its numerator and denominator.
Floating point is used only to find certificates, never to check them.

- P23(δ) has 24 facets (`scripts/incid.py`, `scripts/endpoint.py`).
- Twelve of them hold for E(δ) for elementary reasons, such as individual rationality. The other twelve are the new facets.
- For each new facet and each of the eight pure profiles there is one linear-programming dual certificate, 96 in all (`scripts/certs.json`).
- Of the 96, 90 use only the twelve elementary facets.
- `scripts/verify_certs.py` rebuilds the constraints without reading `scripts/cert.py`, which searched for the certificates, and checks all 96 on the whole interval.
- `scripts/gen.py` decides exactly for which δ each of the 23 points is generated. Only the 6 points of family D stop being generated, at 1/√2.

## Scripts and outputs

| script | role | output |
| --- | --- | --- |
| `scripts/sym.py` | vertices and facets of P23(δ), symbolically | `expected/sym.out` |
| `scripts/incid.py` | the facet structure on all of (1/2, 1) | `expected/incid.out` |
| `scripts/endpoint.py` | at δ = 1/2 and 1/√2 the 24 inequalities cut out P23 | `expected/endpoint.out` |
| `scripts/verify_certs.py` | the 96 certificates, exactly, on two intervals | `expected/verify_certs.out`, `expected/verify_certs_half_open.out` |
| `scripts/gen.py` | the generation lemma | `expected/gen.out` |
| `scripts/volume.py` | the volume polynomial | `expected/volume.out` |
| `scripts/cert.py` | searches for the certificates again | `expected/cert.out` |
| `scripts/make_tables.py` | the two tables of the appendix | `expected/make_tables.out` |
| `scripts/jyc_check.py`, `scripts/bp23.py` | the numerics of Section 6, not used in any proof | `expected/jyc_check.out`, `expected/bp23.out` |

`scripts/p23.py` and `scripts/p23_facets.py` are unchanged copies of scripts of golden-window-resolution (MIT).

```
python3 verification/run_scripts.py [proofs|tables|search|numerics]   # run the scripts and compare with expected/ byte for byte
python3 verification/check_numbers.py      # numbers in the paper and the READMEs against the script outputs (--break)
python3 verification/check_text.py         # affiliation, excluded words, CITATION.cff, DOIs, disclosure (--break)
python3 verification/check_copies.py       # canonical copies, title, PDF (--break)
```

`search` searches for the certificates again and checks that the result is byte for byte `scripts/certs.json`.
`jyc_check.py` in `numerics` takes about seven minutes.

## Lean skeleton (lean/)

`lean/` holds a skeleton for formalising the basic results on the game of this paper in Lean 4.
It was placed here on 2026-12-22.
It covers the bound of R9, R3(1) and R2.
Lean and Mathlib are pinned at v4.15.0.
Claims not yet proved are stated as `Prop` definitions, without `sorry`.
Some foundation lemmas are proved.
The main results are not yet proved.
Two statements turned out to be false; their negations are proved and recorded.
The `lean` job of the CI builds `lean/` and checks that it has no `sorry`, `admit` or `axiom` of its own (`verification/check_lean.py`).
See `lean/README.md` for details.

## Use of a language model

The language model Claude Code (Anthropic) was used for this paper.
At the author's request it searched the literature, found and checked the certificates, wrote and ran the scripts, and drafted the text.
Every claim marked as proved rests on an argument in the paper or on an exact computation kept here.
The Lean skeleton in `lean/` was written with the language model Muse (Meta); Claude Code set up its place and the CI.
The author is responsible for the content.
Claude is not an author.
Muse is not an author either.

## Licence

The paper and the documents are CC BY 4.0 (`LICENSE`); the scripts are MIT (`LICENSE-CODE`).
The Lean code in `lean/` is MIT (`lean/LICENSE`).

## Related places

- The three Trinity-Infinity papers and their errata: the trinity-infinity repository
- The earlier preprint: Figshare `10.6084/m9.figshare.35050300`; its source and scripts are in the golden-window-resolution repository
- Reporting an error: the issue form "Report an error"
