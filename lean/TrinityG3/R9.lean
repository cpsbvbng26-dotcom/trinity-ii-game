import TrinityG3.Hypotheses

/-
  TrinityG3/R9.lean — R9: 利得ギャップ bound（土台設計 §3.1）

  対象は bound 本体のみ。達成可能性
  （`(3 + δ, 3 - δ, 3 - δ) ∈ E(δ)`）は R8 依存のため、
  陳述自体を置かない（仮定付きの系としても書かない）。

  構成: 下層補題 (L-R9) は一期の条件付けだけで閉じる形、
  上層本体は `APSHypotheses` を引数に取る短い適用になる形。
-/

namespace TrinityG3

/-! ## 陳述スケッチ（未着手） -/

/-- 陳述スケッチ: 下層補題 (L-R9)。
    IC を満たし、すべての継続利得が `[1, 4]^3` に入る分解を持つ `v` について
    `|v_i - v_j| ≤ 2δ`。
    着手時に証明する定理:
    `theorem payoff_gap_le : ∀ (δ : ℝ) (v : V),
       (∃ d : Decomposition δ v, IC δ d ∧
         ∀ k i, d.cont k i ∈ Set.Icc 1 4) →
       ∀ i j, |v i - v j| ≤ 2 * δ`
    証明の型: プレイヤー `j` の第0期行動で条件付けする一期計算のみ。
    帰納法・自己生成は使わない。 -/
def LR9Statement : Prop :=
  ∀ (δ : ℝ) (v : V),
    (∃ d : Decomposition δ v, IC δ d ∧
      ∀ k i, d.cont k i ∈ Set.Icc (1 : ℝ) 4) →
    ∀ i j, |v i - v j| ≤ 2 * δ

/-- 陳述スケッチ: 上層本体 (R9)。
    着手時に証明する定理:
    `theorem r9_main : ∀ (δ : ℝ) (h : APSHypotheses δ) (v : V),
       v ∈ h.E → ∀ i j, |v i - v j| ≤ 2 * δ`
    証明の型: `h.spe_ic` で分解を取り、(L-R9) を適用するだけ。 -/
def R9Statement : Prop :=
  ∀ (δ : ℝ) (h : APSHypotheses δ) (v : V), v ∈ h.E →
    ∀ i j, |v i - v j| ≤ 2 * δ

end TrinityG3
