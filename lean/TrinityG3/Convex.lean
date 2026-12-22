import Mathlib
import TrinityG3.Basic

/-
  TrinityG3/Convex.lean — 公共ランダム化の表現（土台設計 §2）

  方針: 公共ランダム化と混合はすべて有限凸結合で表す。
  正本は Mathlib の `Finset.centerMass` と `convexHull ℝ`。
  確率測度・期待値のライブラリは使わない。

  置くもの:
  - 実現可能集合 `feasibleSet`（段階利得ベクトル全体の凸包）
  - centerMass と凸包の接続のラッパー補題の陳述スケッチ
  - 「凸集合の自己生成は頂点確認で足りる」型の補題の下ごしらえとなる
    凸包帰納法の陳述スケッチ
-/

namespace TrinityG3

/-- 実現可能集合 `F`: 段階利得ベクトル全体の凸包。 -/
def feasibleSet : Set V :=
  convexHull ℝ (Set.range stageVec)

/-! ## 陳述スケッチ（未着手） -/

/-- 陳述スケッチ: 凸包の元は有限凸結合（centerMass）で書ける。
    着手時に証明する定理:
    `theorem mem_feasibleSet_iff : ∀ v : V, v ∈ feasibleSet ↔
       ∃ (s : Finset (Fin 3 → Bool)) (w : (Fin 3 → Bool) → ℝ),
         (∀ a ∈ s, 0 ≤ w a) ∧ (∑ a ∈ s, w a) = 1 ∧
         v = s.centerMass w stageVec`
    根拠は Mathlib の `Finset.centerMass_mem_convexHull` 系の既存補題。 -/
def HullEqCenterMassStatement : Prop :=
  ∀ v : V, v ∈ feasibleSet ↔
    ∃ (s : Finset (Fin 3 → Bool)) (w : (Fin 3 → Bool) → ℝ),
      (∀ a ∈ s, 0 ≤ w a) ∧ (∑ a ∈ s, w a) = 1 ∧
      v = s.centerMass w stageVec

/-- 陳述スケッチ: 重み非負・総和正の centerMass は凸包に入る。
    着手時に証明する定理:
    `theorem centerMass_mem_feasibleSet : ∀ (s : Finset V) (w : V → ℝ),
       (∀ y ∈ s, 0 ≤ w y) → 0 < ∑ y ∈ s, w y →
       (∀ y ∈ s, y ∈ feasibleSet) → s.centerMass w (fun y => y) ∈ feasibleSet` -/
def CenterMassMemStatement : Prop :=
  ∀ (s : Finset V) (w : V → ℝ),
    (∀ y ∈ s, 0 ≤ w y) → 0 < ∑ y ∈ s, w y →
    (∀ y ∈ s, y ∈ feasibleSet) → s.centerMass w (fun y => y) ∈ feasibleSet

/-- 陳述スケッチ: 凸包帰納法（頂点確認補題の下ごしらえ）。
    centerMass で閉じた述語 `P` が生成元（段階利得ベクトル）すべてで成り立てば、
    `feasibleSet` の元すべてで成り立つ。R2 十分性で使う
    「凸集合の自己生成は頂点で確認すれば足りる」は、この形に
    `Decomp.SelfGenerating` 側の材料を組み合わせて `R2.lean` で閉じる。
    着手時に証明する定理:
    `theorem hull_induction : ∀ (P : V → Prop), ... → ∀ v ∈ feasibleSet, P v`
    （下の型そのもの） -/
def HullInductionStatement : Prop :=
  ∀ (P : V → Prop),
    (∀ a : Fin 3 → Bool, P (stageVec a)) →
    (∀ (t : Finset V) (w : V → ℝ), (∀ y ∈ t, 0 ≤ w y) → (∑ y ∈ t, w y) = 1 →
      (∀ y ∈ t, P y) → P (t.centerMass w (fun y => y))) →
    ∀ v ∈ feasibleSet, P v

/-! ## 証明済み（Mathlib の凸包補題への薄いラッパー） -/

/-- 段階利得ベクトルは実現可能集合に入る。 -/
theorem stageVec_mem_feasibleSet (a : Fin 3 → Bool) : stageVec a ∈ feasibleSet :=
  subset_convexHull ℝ _ ⟨a, rfl⟩

/-- 重み非負・総和正の centerMass は、点がすべて実現可能集合に入れば
    実現可能集合に入る（`CenterMassMemStatement` の証明）。 -/
theorem centerMass_mem_feasibleSet : ∀ (s : Finset V) (w : V → ℝ),
    (∀ y ∈ s, 0 ≤ w y) → 0 < ∑ y ∈ s, w y →
    (∀ y ∈ s, y ∈ feasibleSet) → s.centerMass w (fun y => y) ∈ feasibleSet := by
  intro s w hw₀ hws hy
  exact (convex_convexHull ℝ (Set.range stageVec)).centerMass_mem hw₀ hws hy

end TrinityG3
