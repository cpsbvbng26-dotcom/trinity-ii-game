import Lake
open Lake DSL

/-
  第5本（Trinity-Infinity Series II ゲーム G3 の基礎結果の Lean 形式化）
  土台雛形。土台設計 `trinity-paper5-lean-foundation-2026-12-22.md` §4–§5 に従う。

  版の決定（Claude Code 決定、2026-12-22）:
  - Lean は leanprover/lean4:v4.15.0 に確定。理由: 本雛形はすでに 4.15.0 系で
    型検査を通っており、lean-all-papers と golden-window-resolution/lean も
    v4.15.0 のため。lean-toolchain と下の Mathlib 固定を v4.15.0 に揃えた。
  - Mathlib の固定について: lean-all-papers の lake-manifest.json は読めたが、
    packages が空で Mathlib の rev を含まない（同リポジトリの lakefile にも
    Mathlib 依存が無い）。合わせる rev が manifest 側に存在しないため、
    下の rev はタグ `v4.15.0` とした。
  - golden-window-palomar（v4.35.0-rc2）は Palomar への登録の版なので、
    そのままにし、本雛形の版決定の対象外。

  置き場の決定（Claude Code 決定、2026-12-22）:
  - 置き場は trinity-ii-game の lean/ に決まった（Series II のゲームの稿の
    リポジトリであり、golden-window-resolution の lean/ が手本。lean-all-papers
    には置かない）。パッケージ名 `trinity-g3` はそのまま使う。
  依存は Mathlib のみ。ライセンスは MIT（LICENSE 参照）。
-/
package «trinity-g3» where
  leanOptions := #[⟨`autoImplicit, false⟩]

require mathlib from git
  "https://github.com/leanprover-community/mathlib4.git" @ "v4.15.0"

@[default_target]
lean_lib TrinityG3 where
