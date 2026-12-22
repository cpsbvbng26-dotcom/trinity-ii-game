# 第5本 Lean 形式化 — 土台雛形

2026-12-22 作成。土台設計 `../trinity-paper5-lean-foundation-2026-12-22.md` に従い、
着手の第一歩として土台のファイル構成の雛形を作ったもの。
**リポジトリへの push はしていない。**

2026-12-22 に証明着手の第一歩を行い、第0層と下層の一部を証明した
（詳細は末尾の「証明着手の記録（2026-12-22）」）。

対象は R9 の bound 本体、R3(1)、R2 の三件のみ（R8 と R9 の達成可能性は対象外で、
陳述自体を置いていない）。

## ファイル構成と依存順

```text
lean-toolchain          -- leanprover/lean4:v4.15.0（2026-12-22 決定済み。下記参照）
lakefile.lean           -- 依存は Mathlib のみ（rev は v4.15.0 に固定）
LICENSE                 -- MIT
TrinityG3.lean          -- ルート（全モジュールを import）
TrinityG3/
  Basic.lean        -- 第0層: stagePayoff, stageVec, phi、段階ゲームの事実の陳述
  Convex.lean       -- feasibleSet、centerMass と凸包の接続、凸包帰納法の陳述
  Decomp.lean       -- 第1層: Decomposition, IC, ICDev, SelfGenerating
  Hypotheses.lean   -- 第2層: APSHypotheses（フィールドは E, spe_ic, selfgen_subset の3つだけ）
  R9.lean           -- (L-R9) と R9 本体の陳述
  R2.lean           -- pentagon / pentagonV / faceV、(L-R2nec), (L-R2sg), R2 本体の陳述
  R3.lean           -- (L-R3) 遺伝補題、帰納と尾の評価、R3(1) 本体の陳述
  Main.lean         -- 主定理の束と #print axioms 確認の置き場
```

依存順: Basic → Convex → Decomp → Hypotheses → {R9, R2, R3} → Main

## 陳述スケッチの規約（重要）

- 未着手の補題・定理は `theorem ... := by sorry` の形では置いていない。
  代わりに `def <名前>Statement : Prop := <型>` として陳述だけを固定し、
  証明すべき定理の名前と形を各ファイルのコメントに残してある。
- したがって本雛形の Lean ソースに `sorry` / `admit` / 独自 `axiom` の
  **宣言は含まれない**（コメント中の言及のみ）。
- `APSHypotheses` は公理ではなく明示仮定の構造体であり、主定理はすべて
  仮定を引数に取る含意形で陳述する設計である。

## 型検査の結果

- 雛形の全9ファイル（`TrinityG3.lean` と `TrinityG3/` 配下8ファイル）は
  型検査を通過した。
- 版決定後（2026-12-22）に再検査した: 決定した Lean v4.15.0 本体と、既存
  プロジェクト `lean-golden-window` の Mathlib v4.15.0 ビルド済みキャッシュを
  使い、依存順に全9ファイルをコンパイルして全て通過した。固定した版と
  検査環境の版が一致したため、以前の「代替環境で検査した」という留保は
  解消した。なおこれは雛形単体の型検査であり、リポジトリ作成時の
  `lake build` での再確認は別途行う。

## 未決事項（土台設計 §6 の引き継ぎ）

1. **（決定済み、2026-12-22）Lean の版と Mathlib rev**: Claude Code の決定により
   `leanprover/lean4:v4.15.0` に確定し、`lean-toolchain` と `lakefile.lean` の
   Mathlib 固定を v4.15.0 に揃えた。理由: 本雛形はすでに 4.15.0 系で型検査を
   通っており、`lean-all-papers` と `golden-window-resolution/lean` も
   v4.15.0 のため。Mathlib の rev については、`lean-all-papers` の
   `lake-manifest.json` は読めたが packages が空で Mathlib の rev を含まない
   （同リポジトリの lakefile にも Mathlib 依存が無い）ため、合わせる rev が
   manifest 側に存在せず、タグ `v4.15.0` を固定値とした。
   `golden-window-palomar`（`v4.35.0-rc2`）は Palomar への登録の版なので
   そのままにし、本決定の対象外。
2. IC 述語の本体の形: 本雛形では閾値形 `IC` を本体として仮置きし、
   一発逸脱形 `ICDev` との同値補題の陳述スケッチを併置した。
   着手直前にどちらを本体にするか固定する。
3. **（決定済み、2026-12-22）リポジトリの置き場**: Claude Code の決定により
   `trinity-ii-game` の `lean/` に置く。理由: 同リポジトリは Series II の
   三人のゲームの均衡利得の稿の置き場であり、本雛形が形式化する R9・R2・R3 は
   このゲームについての主張であるため。手本は `golden-window-resolution` の
   `lean/`（Mathlib を v4.15.0 に固定）。`lean-all-papers` には置かない
   （同リポジトリは Mathlib なしで組んでおり、その前提を変えないため）。
   パッケージ名 `trinity-g3` はそのまま使う。
4. 陳述の細部の原稿照合: `IC` の正確な形、`R2.lean` の利得座標への
   移し替え（逆変換の定義）、(L-R3) の「二座標は同じ組」という強い形は、
   いずれも着手時に原稿と一字一句照合して固定する旨を各ファイルに明記した。
5. 範囲ファイル `trinity-paper5-lean-scope-2026-12-22.md` の §3.2 以降は
   ディスク上に存在しない（Claude Code 側にも無いことを確認済み）。
   本雛形は §0–§3.1 と土台設計に基づく。

## 着手順序

土台（Basic → Convex → Decomp → Hypotheses）を固め、次に R9、R2、R3(1) の順。
各主定理の証明後は `Main.lean` の `#print axioms` を有効化し、出力が標準3公理
（propext、Classical.choice、Quot.sound）のみであることを確認して記録する。

## 証明着手の記録（2026-12-22）

第0層と下層の一部を証明した。`sorry` / `admit` / 独自 `axiom` は使っていない。

### 証明済み

- `Basic.lean`（第0層の有限確認）:
  `stagePayoff_allD`（オール D で全員 2）、
  `stagePayoff_dominant_D`（D は支配戦略）、
  `stagePayoff_mem_Icc`（段階利得の範囲は `[1, 4]`）、
  `stagePayoff_eq_two_add_phi`（`phi` との整合）。
  加えて正しい形のミニマックス保証
  `stagePayoff_update_false_ge_two`（自分が D を選べば相手の行動によらず 2 以上）。
- `Convex.lean`:
  `stageVec_mem_feasibleSet`（段階利得ベクトルは F に入る）、
  `centerMass_mem_feasibleSet`（`CenterMassMemStatement` の証明。
  Mathlib の `Convex.centerMass_mem` への薄いラッパー）。
- `Decomp.lean`:
  `mem_feasibleSet_of_decomposition`（`0 ≤ δ ≤ 1` で、継続利得がすべて
  F に入る分解を持つ利得は F に入る）。

### 陳述の形が偽だったもの（証明せず、記録した）

- `MinmaxStatement` は現在の形（全プロファイルについて `2 ≤ stagePayoff`）
  では偽。反例は「自分だけが協力する」プロファイルで利得は 1。
  否定 `not_minmaxStatement` を証明して `Basic.lean` に置いた。
  陳述は自分の行動を D に固定する形に直す必要がある。
- `SelfGenSubsetFeasibleStatement` は現在の形（全ての実数 `δ`）では偽。
  `δ = 1` では `cont = v` の自明な分解（プロファイルは全て D）により
  任意の点が自己生成集合を作れる。土台設計 §1.2 の「副産物として従う」
  という見立ては、継続利得が F に入る仮定なしには成り立たない。
  代替として上記の `mem_feasibleSet_of_decomposition` を証明した。

### 未着手

- `Convex.lean` の `HullEqCenterMassStatement` と `HullInductionStatement`。
- `Decomp.lean` の `ICEquivStatement`（IC の形の原稿照合が先）。
- R9 / R2 / R3 の下層補題と上層本体はすべて未着手。

### 検証方法と留保

- 変更した3ファイル（Basic / Convex / Decomp）は、Lean v4.15.0 と
  `lean-golden-window` の Mathlib v4.15.0 ビルド済みキャッシュを使い、
  import を必要分に絞ったテストコピー（`~/workspace/p5-scratch/`、
  Basic は Mathlib.Tactic + Data.Real.Basic、Convex / Decomp は
  Mathlib.Tactic + Analysis.Convex.Combination）でコンパイル通過を確認した。
- フル `import Mathlib` での雛形全体の再検証は未実施。元の雛形の
  `Basic.lean` はフル環境で通過確認済みだが、変更分はフル環境での
  最終確認が残る（フル Mathlib の読み込みが重く、並行作業との競合で
  検証が打ち切られたため）。リポジトリ作成時の `lake build` で再確認すること。

### 陳述の形の修正（2026-12-22、Claude Code の判断による）

偽だった2件の陳述を、Claude Code の判断に従って正しい形に直した。
旧形とその記録は消さずに残してある。

- `MinmaxStatement`（`Basic.lean`）: 旧形（全プロファイルについて
  `2 ≤ stagePayoff`）は `MinmaxStatementOld` と改名して記録として残し、
  否定 `not_minmaxStatement` の証明もそのまま残した。新形は自分の行動を
  D に固定する形
  （`2 ≤ stagePayoff (Function.update a i false) i`、到達はオール D で 2）
  とし、証明済みの `stagePayoff_update_false_ge_two` と
  `stagePayoff_allD` から直接従うため、定理 `minmaxStatement` を証明した。
- `SelfGenSubsetFeasibleStatement`（`Decomp.lean`）: 旧形（全ての実数
  `δ`、仮定は自己生成性のみ）は `SelfGenSubsetFeasibleStatementOld` と
  改名して記録として残した。新形は `0 ≤ δ ≤ 1` の範囲で、自己生成性に
  加えて「各点が、継続利得のすべてが F に入る分解を持つ」ことを仮定する
  形とし、証明済みの分解補題 `mem_feasibleSet_of_decomposition` から
  直接従うため、定理 `selfGenerating_subset_feasibleSet` を証明した。
- 検証: 変更した2ファイル（Basic / Decomp）と、その間にある Convex を、
  前回と同じ縮小 import のテストコピー（`~/workspace/p5-scratch/`）で
  Lean v4.15.0 + `lean-golden-window` の Mathlib v4.15.0 キャッシュにより
  コンパイル通過を確認した（olean 生成まで）。雛形全体の `lake build`
  し直しは、Claude Code の判断により置き場が決まってから行う。
  `sorry` / `admit` / 独自 `axiom` は入れていない。

### 全ビルド確認の記録（2026-12-22）

雛形全体の `lake build` を初めて実行し、**通過した**。これまでの確認は
縮小 import のテストコピーによる部分確認だったため、本記録により
「フル `import Mathlib` での雛形全体の再検証は未実施」という留保は解消した。

- 実行: 2026-12-22、本雛形のディレクトリで `lake build`。
  結果は exit 0、「Build completed successfully」（全 5847 ジョブ）。
- モジュール別の結果: `TrinityG3.Basic`、`TrinityG3.Convex`、
  `TrinityG3.Decomp`、`TrinityG3.Hypotheses`、`TrinityG3.R9`、
  `TrinityG3.R3`、`TrinityG3.R2`、`TrinityG3.Main`、ルート `TrinityG3`
  の全9ファイルが Built。エラー・警告は無し。
- 環境: toolchain は `leanprover/lean4:v4.15.0`（`lean-toolchain` の通り）。
  Mathlib は既存プロジェクト `lean-golden-window` の v4.15.0 ビルド済み
  キャッシュを再利用した（`.lake/packages/` 配下の各依存パッケージを
  同プロジェクトへのシンボリックリンクとし、`lake-manifest.json` は
  同プロジェクトのものを置いた。mathlib の rev は
  `9837ca9d65d9de6fad1ef4381750ca688774e608`、inputRev は `v4.15.0` で、
  本雛形 `lakefile.lean` のタグ固定 `v4.15.0` と一致する）。
- 雛形のソース（`.lean` ファイル）と `lakefile.lean` には一切手を入れていない。
  陳述・証明の変更もしていない。
- `sorry` / `admit` / 独自 `axiom` の宣言が無いことを grep で再確認した
  （ヒットは4件すべてコメント中の言及のみ）。ビルド出力にも
  sorry 使用の警告は出ていない。
- リポジトリの名称・置き場は引き続き未決。本確認は置き場の決定ではない。
  （その後 2026-12-22 に、置き場は `trinity-ii-game` の `lean/` に決まった。
  上の「未決事項」3 と `lakefile.lean` の注記を参照。）
