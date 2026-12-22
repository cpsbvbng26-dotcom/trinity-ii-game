import Mathlib
import TrinityG3.Convex

/-
  TrinityG3/Decomp.lean — 第1層（下層）: 分解・IC・自己生成（土台設計 §1.2）

  置く定義は4つだけ:
  1. 実現可能集合 `feasibleSet`（`Convex.lean` で定義済み）
  2. 一期分解 `Decomposition`
  3. IC 述語 `IC`（閾値形を本体とする。下記未決事項を参照）
  4. 自己生成 `SelfGenerating`

  下層の定理は `E(δ)` という語を一切使わず、「IC 分解を持つならば〜」の形で
  述べる（R9.lean / R2.lean / R3.lean 側）。本ファイルには下層の副産物補題
  （自己生成集合は実現可能集合に含まれる）の陳述スケッチだけを置く。

  未決事項（土台設計 §6-2）: IC 述語の本体の形。
  本雛形では原稿の流儀の閾値形を本体として仮置きし、一発逸脱の不等式形
  `ICDev` との同値補題の陳述スケッチを併置する。着手直前にどちらを本体に
  するか固定し、同値補題を先に証明すれば置き換えは局所的で済む。
-/

namespace TrinityG3

/-- `ε = (1 - δ) / δ`。閾値形 IC に現れる定数。 -/
noncomputable def epsilon (δ : ℝ) : ℝ :=
  (1 - δ) / δ

/-- 一期分解データ。有限添字 `Fin n`（`n > 0`）、重み `w`（非負・総和 1）、
    各添字に対する段階プロファイル `prof` と継続利得 `cont` であって、
    `v = Σ_k w_k • ((1 - δ) • u(prof k) + δ • cont k)` を満たすもの。
    公共ランダム化は重み `w` による有限凸結合として表される（土台設計 §2）。 -/
structure Decomposition (δ : ℝ) (v : V) where
  /-- 添字の個数。 -/
  n : ℕ
  /-- 添字集合は空でない。 -/
  hn : 0 < n
  /-- 重み（公共ランダム化の分布）。 -/
  w : Fin n → ℝ
  /-- 重みは非負。 -/
  w_nonneg : ∀ k, 0 ≤ w k
  /-- 重みの総和は 1。 -/
  w_sum : ∑ k, w k = 1
  /-- 各添字の段階プロファイル。 -/
  prof : Fin n → (Fin 3 → Bool)
  /-- 各添字の継続利得。 -/
  cont : Fin n → V
  /-- 分解の等式。 -/
  eqn : v = ∑ k, w k • ((1 - δ) • stageVec (prof k) + δ • cont k)

/-- IC 述語（閾値形、本体の仮置き）。
    プレイヤー `i` が第0期に協力する添字だけを見たとき、継続利得の
    協力座標の期待値が `ε` 以上であること。
    注: 陳述の正確な形（継続利得ベクトルへの `phi` の適用の意味づけを含む）は
    着手時に原稿の IC 条件と一字一句照合して固定する（土台設計 §6-2）。 -/
def IC (δ : ℝ) {v : V} (d : Decomposition δ v) : Prop :=
  ∀ i : Fin 3,
    epsilon δ ≤ ∑ k ∈ Finset.univ.filter (fun k => d.prof k i = true),
      d.w k * phi (d.cont k) i

/-- IC の一発逸脱の不等式形（同値補題の相手方、陳述スケッチ）。
    第0期に `i` が離反しても利得が増えない、という形。
    注: 離反後の継続利得の扱い（ミニマックス 2 で抑える形）は原稿照合で固定する。 -/
def ICDev (δ : ℝ) {v : V} (d : Decomposition δ v) : Prop :=
  ∀ (i : Fin 3) (k : Fin d.n), d.prof k i = true →
    v i ≥ (1 - δ) * stagePayoff (Function.update (d.prof k) i false) i
      + δ * d.cont k i

/-- 自己生成。集合 `S` が自己生成的 ⟺ すべての `v ∈ S` に対して、
    継続利得がすべて `S` に入り IC を満たす分解が存在する。 -/
def SelfGenerating (δ : ℝ) (S : Set V) : Prop :=
  ∀ v ∈ S, ∃ d : Decomposition δ v, IC δ d ∧ ∀ k, d.cont k ∈ S

/-! ## 陳述スケッチ（未着手） -/

/-- 陳述スケッチ: 閾値形 IC と一発逸脱形 IC の同値。
    着手時に証明する定理:
    `theorem ic_iff_icDev : ∀ (δ : ℝ) {v : V} (d : Decomposition δ v),
       IC δ d ↔ ICDev δ d`
    着手の最初に置く補題であり、IC 本体の形の確定（未決事項 §6-2）は
    この補題を介して局所化される。 -/
def ICEquivStatement : Prop :=
  ∀ (δ : ℝ) {v : V} (d : Decomposition δ v), IC δ d ↔ ICDev δ d

/-- 旧形の記録: 自己生成集合は実現可能集合に含まれる（副産物補題）。
    この形（全ての実数 `δ` について、仮定は自己生成性のみ）は 2026-12-22 の
    証明着手で偽であることが判明したため、記録として残す。`δ = 1` では
    継続利得だけが残るため、`cont = v` とする自明な分解により任意の点が
    自己生成集合を作れてしまう。修正形は `SelfGenSubsetFeasibleStatement`。 -/
def SelfGenSubsetFeasibleStatementOld : Prop :=
  ∀ (δ : ℝ) (S : Set V), SelfGenerating δ S → S ⊆ feasibleSet

/-- 陳述: 自己生成集合は実現可能集合に含まれる（修正形）。
    `0 ≤ δ ≤ 1` の範囲で、自己生成性に加えて、各点が継続利得のすべてが
    実現可能集合に入る分解を持つことを仮定する。この追加仮定なしには
    主張は成り立たない（旧形の記録参照）。証明済みの分解補題
    `mem_feasibleSet_of_decomposition` から直接従うため、対応する定理
    `selfGenerating_subset_feasibleSet` を下で証明した。 -/
def SelfGenSubsetFeasibleStatement : Prop :=
  ∀ (δ : ℝ) (S : Set V), 0 ≤ δ → δ ≤ 1 → SelfGenerating δ S →
    (∀ v ∈ S, ∃ d : Decomposition δ v, ∀ k, d.cont k ∈ feasibleSet) →
    S ⊆ feasibleSet

/-! ## 証明済み（下層の核の一部）

旧形 `SelfGenSubsetFeasibleStatementOld`（全ての実数 `δ` について、
仮定は自己生成性のみ）は証明しない。`δ = 1` では継続利得だけが残るため、
`cont = v` とする自明な分解により任意の点が自己生成集合を作れてしまい、
主張は偽になる（詳細は作業報告に記載）。代わりに、継続利得が実現可能
集合に入ることを仮定した分解補題を証明し、そこから直接従う形として
修正形 `SelfGenSubsetFeasibleStatement` の定理を置いた。 -/

/-- 分解補題: `0 ≤ δ ≤ 1` で、継続利得がすべて実現可能集合に入る分解を
    持つ利得は、実現可能集合に入る。各項が凸結合で実現可能集合に入り、
    全体も重み付き和として実現可能集合に入るためである。 -/
theorem mem_feasibleSet_of_decomposition {δ : ℝ} (hδ₀ : 0 ≤ δ) (hδ₁ : δ ≤ 1)
    {v : V} (d : Decomposition δ v) (hcont : ∀ k, d.cont k ∈ feasibleSet) :
    v ∈ feasibleSet := by
  rw [d.eqn]
  apply (convex_convexHull ℝ (Set.range stageVec)).sum_mem
    (fun k _ => d.w_nonneg k) d.w_sum
  intro k _
  exact (convex_convexHull ℝ (Set.range stageVec))
    (stageVec_mem_feasibleSet _) (hcont k)
    (sub_nonneg.mpr hδ₁) hδ₀ (by ring)

/-- 修正形の自己生成包含。追加仮定の分解に対して分解補題
    `mem_feasibleSet_of_decomposition` を適用すれば直接従う。 -/
theorem selfGenerating_subset_feasibleSet : SelfGenSubsetFeasibleStatement := by
  intro δ S hδ₀ hδ₁ _hsg hcont v hv
  obtain ⟨d, hd⟩ := hcont v hv
  exact mem_feasibleSet_of_decomposition hδ₀ hδ₁ d hd

end TrinityG3
