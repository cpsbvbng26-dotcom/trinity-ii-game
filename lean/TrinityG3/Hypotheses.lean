import TrinityG3.Decomp

/-
  TrinityG3/Hypotheses.lean — 第2層（上層）: APS の橋渡し（土台設計 §1.3）

  `E(δ)`（SPE 利得集合）は定義しない。APS の2方向を明示仮定の構造体
  `APSHypotheses` のフィールドとして外から渡す。公理（axiom）にはしない。
  上層の主定理はすべて `∀ (h : APSHypotheses δ), …` の形で述べるため、
  `#print axioms` で残るのは標準3公理のみ、という形を保つ。

  フィールドは `E`、`spe_ic`、`selfgen_subset` の3つだけに限る。
  R3(2) が要する E の凸性や、R9 の達成可能性が要する R8 の結論は、
  対象外の主張のために仮定を太らせることになるので入れない。
-/

namespace TrinityG3

/-- APS の橋渡し仮定。`E` は SPE 利得集合（中身は問わない）。 -/
structure APSHypotheses (δ : ℝ) where
  /-- SPE 利得集合。中身は定義せず、外から渡す。 -/
  E : Set V
  /-- 分解方向: SPE 利得は、継続利得がすべて `E` に入る IC 分解を持つ
      （Abreu–Pearce–Stacchetti の自己生成分解）。 -/
  spe_ic : ∀ v ∈ E, ∃ d : Decomposition δ v, IC δ d ∧ ∀ k, d.cont k ∈ E
  /-- 構成方向: 自己生成集合は `E` に含まれる。 -/
  selfgen_subset : ∀ S : Set V, SelfGenerating δ S → S ⊆ E

end TrinityG3
