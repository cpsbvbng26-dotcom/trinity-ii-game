import TrinityG3.Hypotheses

/-
  TrinityG3/R2.lean — R2: 面の五角形（土台設計 §3.3）

  面は `v_2 + v_3 = 6`、協力座標では `x_1 = 1`。
  五角形は不等式表示を正本とする。凸包表示は `δ > 1/2` の場合分けの中でのみ
  使う（`δ = 1/2` では頂点 `(δ, 1 - δ)` と `(1 - δ, δ)` が一致して退化する）。

  構成: 必要性 (L-R2nec) はプレイヤー1の IC だけからの線形計算、
  十分性 (L-R2sg) は五角形の自己生成、上層本体は両者を `APSHypotheses`
  経由で繋ぐ形。
-/

namespace TrinityG3

/-- 五角形 `P(δ)`（協力座標 `x` での不等式表示、正本）。
    面 `x_1 = 1` 上で `x_2 ≥ 1 - δ`、`x_3 ≥ 1 - δ`、`x_2 + x_3 ≥ 1`。 -/
def pentagon (δ : ℝ) : Set (Fin 3 → ℝ) :=
  {x | x 0 = 1 ∧ 1 - δ ≤ x 1 ∧ 1 - δ ≤ x 2 ∧ 1 ≤ x 1 + x 2}

/-- 五角形の利得座標表示。`v_i = 2 + φ_i(x)` で移したもの。 -/
def pentagonV (δ : ℝ) : Set V :=
  {v | ∃ x ∈ pentagon δ, ∀ i, v i = 2 + phi x i}

/-- R2 の面（利得座標）。プレイヤー2・3の利得の和が 6。 -/
def faceV : Set V :=
  {v | v 1 + v 2 = 6}

/-! ## 陳述スケッチ（未着手） -/

/-- 陳述スケッチ: 座標の移し替え。
    `v ∈ pentagonV δ` と、`v ∈ faceV` かつ `φ` 座標で五角形の不等式を
    満たすことの同値（陳述の正確な形は着手時に固定する）。
    着手時に証明する定理:
    `theorem pentagonV_eq : ∀ δ : ℝ, pentagonV δ =
       {v ∈ faceV | 1 - δ ≤ phi (fun j => ...) 1 ∧ ...}`
    注: `phi` は利得ベクトルではなく協力頻度ベクトルに適用する関数なので、
    利得座標側の不等式は `v` からの逆変換を経由する形になる。
    逆変換の定義自体が着手時の最初の小課題である。 -/
def PentagonTransferStatement : Prop :=
  ∀ δ : ℝ, ∀ v : V, v ∈ pentagonV δ → v ∈ faceV

/-- 陳述スケッチ: 必要性（下層 L-R2nec）。
    面上の `v` が IC 分解を持てば、プレイヤー1の IC だけから
    `δ ≥ 1/2` と五角形の不等式が従う。
    着手時に証明する定理:
    `theorem r2_necessary : ∀ (δ : ℝ) (v : V), v ∈ faceV →
       (∃ d : Decomposition δ v, IC δ d) →
       1 / 2 ≤ δ ∧ v ∈ pentagonV δ`
    系として `δ < 1/2` では面上の IC 分解は存在しない。
    証明の型: 線形不等式の計算のみ（`linarith` が効く領域）。 -/
def LR2NecStatement : Prop :=
  ∀ (δ : ℝ) (v : V), v ∈ faceV →
    (∃ d : Decomposition δ v, IC δ d) →
    1 / 2 ≤ δ ∧ v ∈ pentagonV δ

/-- 陳述スケッチ: 十分性（下層 L-R2sg）。五角形は自己生成的である。
    着手時に証明する定理:
    `theorem pentagon_selfGenerating : ∀ δ : ℝ, 1 / 2 ≤ δ →
       SelfGenerating δ (pentagonV δ)`
    証明の型: 5頂点が原稿明示の凸結合式で生成されることを有限確認し、
    `Convex.lean` の凸包帰納法で閉じる。
    `δ = 1/2` の退化は不等式表示を正本とすることで処理する。 -/
def LR2SgStatement : Prop :=
  ∀ δ : ℝ, 1 / 2 ≤ δ → SelfGenerating δ (pentagonV δ)

/-- 陳述スケッチ: 上層本体 (R2)。
    着手時に証明する定理:
    `theorem r2_main : ∀ (δ : ℝ) (h : APSHypotheses δ),
       (1 / 2 ≤ δ → h.E ∩ faceV = pentagonV δ) ∧
       (δ < 1 / 2 → h.E ∩ faceV = ∅)`
    証明の型: ⊆ は `h.spe_ic` + (L-R2nec)、⊇ は (L-R2sg) + `h.selfgen_subset`。 -/
def R2Statement : Prop :=
  ∀ (δ : ℝ) (h : APSHypotheses δ),
    (1 / 2 ≤ δ → h.E ∩ faceV = pentagonV δ) ∧
    (δ < 1 / 2 → h.E ∩ faceV = ∅)

end TrinityG3
