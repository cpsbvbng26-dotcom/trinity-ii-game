import Mathlib

/-
  TrinityG3/Basic.lean — 第0層: 具体ゲーム（土台設計 §1.1）

  置くもの:
  - プレイヤー `Fin 3`、行動 `Bool`（`true` = C、`false` = D）
  - 利得空間 `V = Fin 3 → ℝ`
  - 段階利得 `stagePayoff`（協力座標の式から逆算した定義）
  - 協力座標 `phi`
  - 段階ゲーム側の事実（支配戦略・オール D の利得・ミニマックス・利得範囲・
    `phi` との整合）の陳述スケッチ

  陳述スケッチの規約（雛形全体で共通）:
  未着手の補題・定理は `theorem ... := by sorry` の形では置かない。
  代わりに `def <名前>Statement : Prop := <型>` として陳述だけを型検査可能な
  形で固定し、証明すべき定理の名前と形をコメントに残す。
  したがって本雛形に `sorry` / `admit` / 独自 `axiom` は含まれない。
-/

namespace TrinityG3

/-- プレイヤー。 -/
abbrev Player := Fin 3

/-- 行動。`true` = C（協力）、`false` = D（離反）。 -/
abbrev Action := Bool

/-- 利得空間 `V = Fin 3 → ℝ`。 -/
abbrev V := Fin 3 → ℝ

/-- 段階利得。協力座標の式 `u_i(a) = 2 + #{j ≠ i : a_j = C} - [a_i = C]`
    をそのまま定義とする（土台設計 §1.1）。 -/
def stagePayoff (a : Fin 3 → Bool) (i : Fin 3) : ℝ :=
  2 + (((Finset.univ \ {i}).filter (fun j => a j = true)).card : ℝ)
    - (if a i then 1 else 0)

/-- 段階利得ベクトル。 -/
def stageVec (a : Fin 3 → Bool) : V :=
  fun i => stagePayoff a i

/-- 協力座標 `φ_i(x) = (Σ_{j ≠ i} x_j) - x_i`。
    利得への変換は `v_i = 2 + φ_i(x)`。 -/
def phi (x : Fin 3 → ℝ) (i : Fin 3) : ℝ :=
  (∑ j ∈ Finset.univ \ {i}, x j) - x i

/-! ## 陳述スケッチ（未着手）

以下はすべて陳述の固定であり、証明は未着手である。
着手時は各 `...Statement` に対応する定理を証明する。 -/

/-- 陳述スケッチ: D は支配戦略である。
    着手時に証明する定理:
    `theorem stagePayoff_dominant_D : ∀ (a : Fin 3 → Bool) (i : Fin 3),
       stagePayoff a i ≤ stagePayoff (Function.update a i false) i` -/
def DominantDStatement : Prop :=
  ∀ (a : Fin 3 → Bool) (i : Fin 3),
    stagePayoff a i ≤ stagePayoff (Function.update a i false) i

/-- 陳述スケッチ: オール D の利得は全員 2。
    着手時に証明する定理:
    `theorem stagePayoff_allD : ∀ i : Fin 3, stagePayoff (fun _ => false) i = 2` -/
def AllDStatement : Prop :=
  ∀ i : Fin 3, stagePayoff (fun _ => false) i = 2

/-- 旧形の記録: 純行動ミニマックスは 2
    （どのプロファイルでも利得は 2 以上には崩れず、オール D で 2 に届く）。
    この形は 2026-12-22 の証明着手で偽であることが判明したため、記録として
    残す。反例は「自分だけが協力する」プロファイルで利得は 1 になり、
    否定 `not_minmaxStatement` を下で証明した。
    正しい形は自分の行動を D に固定する形であり、`MinmaxStatement` に直した。 -/
def MinmaxStatementOld : Prop :=
  ∀ i : Fin 3, (∀ a : Fin 3 → Bool, 2 ≤ stagePayoff a i)
    ∧ stagePayoff (fun _ => false) i = 2

/-- 陳述: 純行動ミニマックスは 2（修正形）。
    自分の行動を D に固定すれば、相手の行動によらず利得は 2 以上であり、
    オール D で 2 に届く。証明済みの `stagePayoff_update_false_ge_two` と
    `stagePayoff_allD` から直接従うため、対応する定理 `minmaxStatement` を
    下で証明した。
    注: 厳密なミニマックス（相手の混合に対する最大化）の形にするかは着手時に原稿と照合する。 -/
def MinmaxStatement : Prop :=
  ∀ i : Fin 3, (∀ a : Fin 3 → Bool, 2 ≤ stagePayoff (Function.update a i false) i)
    ∧ stagePayoff (fun _ => false) i = 2

/-- 陳述スケッチ: 段階利得の範囲は `[1, 4]` に入る。
    着手時に証明する定理:
    `theorem stagePayoff_mem_Icc : ∀ (a : Fin 3 → Bool) (i : Fin 3),
       stagePayoff a i ∈ Set.Icc 1 4` -/
def PayoffRangeStatement : Prop :=
  ∀ (a : Fin 3 → Bool) (i : Fin 3), stagePayoff a i ∈ Set.Icc (1 : ℝ) 4

/-- 陳述スケッチ: `phi` と段階利得の整合。
    プロファイル `a` の協力指示ベクトル `x_j = [a_j = C]` に対して
    `stagePayoff a i = 2 + φ_i(x)`。
    着手時に証明する定理:
    `theorem stagePayoff_eq_two_add_phi : ∀ (a : Fin 3 → Bool) (i : Fin 3),
       stagePayoff a i = 2 + phi (fun j => if a j then 1 else 0) i` -/
def PhiConsistencyStatement : Prop :=
  ∀ (a : Fin 3 → Bool) (i : Fin 3),
    stagePayoff a i = 2 + phi (fun j => if a j then (1 : ℝ) else 0) i

/-! ## 証明済み（第0層の有限確認）

以下は陳述スケッチに対応する実際の定理である。`sorry` は使っていない。
なおミニマックスについては、旧形 `MinmaxStatementOld` が偽であることを
反例による否定で記録し、正しい形の保証（自分が D を選べば相手の行動に
よらず 2 以上）を分けて証明したうえで、修正形 `MinmaxStatement` の定理
`minmaxStatement` を置いた。 -/

/-- オール D の利得は全員 2。 -/
theorem stagePayoff_allD : ∀ i : Fin 3, stagePayoff (fun _ => false) i = 2 := by
  intro i
  fin_cases i <;> simp [stagePayoff]

/-- D は支配戦略である。自分以外の協力数は変わらず、自分の協力指示だけが
    消えるため、利得は下がらない。 -/
theorem stagePayoff_dominant_D : ∀ (a : Fin 3 → Bool) (i : Fin 3),
    stagePayoff a i ≤ stagePayoff (Function.update a i false) i := by
  intro a i
  have hfilter :
      (Finset.univ \ {i}).filter (fun j => a j = true) =
        (Finset.univ \ {i}).filter (fun j => Function.update a i false j = true) := by
    apply Finset.filter_congr
    intro j hj
    have hji : j ≠ i := by
      simpa using (Finset.mem_sdiff.mp hj).2
    simp [Function.update, hji]
  unfold stagePayoff
  rw [hfilter]
  simp only [Function.update_self]
  cases hai : a i <;> simp [hai]

/-- 段階利得の範囲は `[1, 4]` に入る。 -/
theorem stagePayoff_mem_Icc : ∀ (a : Fin 3 → Bool) (i : Fin 3),
    stagePayoff a i ∈ Set.Icc (1 : ℝ) 4 := by
  intro a i
  have hcard_le : ((Finset.univ \ {i}).filter (fun j => a j = true)).card ≤ 2 := by
    calc
      ((Finset.univ \ {i}).filter (fun j => a j = true)).card
          ≤ (Finset.univ \ {i}).card := Finset.card_filter_le _ _
      _ = 2 := by
        rw [Finset.card_sdiff (Finset.subset_univ _), Finset.card_univ,
          Finset.card_singleton, Fintype.card_fin]
  have hcard0 : (0 : ℝ) ≤
      (((Finset.univ \ {i}).filter (fun j => a j = true)).card : ℝ) :=
    Nat.cast_nonneg _
  have hcard2 : (((Finset.univ \ {i}).filter (fun j => a j = true)).card : ℝ) ≤ 2 := by
    exact_mod_cast hcard_le
  unfold stagePayoff
  constructor
  · split_ifs <;> linarith
  · split_ifs <;> linarith

/-- `phi` と段階利得の整合。 -/
theorem stagePayoff_eq_two_add_phi : ∀ (a : Fin 3 → Bool) (i : Fin 3),
    stagePayoff a i = 2 + phi (fun j => if a j then (1 : ℝ) else 0) i := by
  intro a i
  unfold stagePayoff phi
  rw [Finset.card_filter]
  push_cast
  ring

/-- 正しい形のミニマックス保証: 自分が D を選べば、他のプレイヤーの
    行動によらず利得は 2 以上である。 -/
theorem stagePayoff_update_false_ge_two : ∀ (a : Fin 3 → Bool) (i : Fin 3),
    2 ≤ stagePayoff (Function.update a i false) i := by
  intro a i
  have hcard0 : (0 : ℝ) ≤
      (((Finset.univ \ {i}).filter
        (fun j => Function.update a i false j = true)).card : ℝ) :=
    Nat.cast_nonneg _
  have hown : (if (Function.update a i false) i then (1 : ℝ) else 0) = 0 := by
    simp
  unfold stagePayoff
  rw [hown, sub_zero]
  exact le_add_of_nonneg_right hcard0

/-- 修正形のミニマックス陳述。保証 `stagePayoff_update_false_ge_two` と
    到達 `stagePayoff_allD` から直接従う。 -/
theorem minmaxStatement : MinmaxStatement := by
  intro i
  exact ⟨fun a => stagePayoff_update_false_ge_two a i, stagePayoff_allD i⟩

/-- 旧形 `MinmaxStatementOld`（全プロファイルについて `2 ≤ stagePayoff`）
    は偽である。反例は「自分だけが協力する」プロファイルで、利得は 1。
    ミニマックスの主張は自分の行動を D に固定する形
    （`stagePayoff_update_false_ge_two`）でなければならない。 -/
theorem not_minmaxStatement : ¬ MinmaxStatementOld := by
  intro h
  have h0 := (h 0).1 (Function.update (fun _ => false) 0 true)
  have hfilter : (Finset.univ \ {(0 : Fin 3)}).filter (fun j => j = 0) = ∅ := by
    rw [Finset.filter_eq_empty_iff]
    intro j hj
    have hne : j ≠ 0 := by
      simpa using (Finset.mem_sdiff.mp hj).2
    exact hne
  have h1 : stagePayoff (Function.update (fun _ => false) 0 true) 0 = 1 := by
    norm_num [stagePayoff, Function.update, hfilter]
  rw [h1] at h0
  norm_num at h0

end TrinityG3
