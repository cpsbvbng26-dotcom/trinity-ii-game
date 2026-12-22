import TrinityG3.R9
import TrinityG3.R2
import TrinityG3.R3

/-
  TrinityG3/Main.lean — 上層主定理の寄せ集めと公理確認の置き場（土台設計 §4）

  本ファイルには新しい証明は入れない。各ファイルで証明された主定理の
  再掲と、`#print axioms` による確認結果の記録専用とする。

  確認規律（土台設計 §5）: 各主定理について `#print axioms` の出力が
  標準3公理（propext、Classical.choice、Quot.sound）のみであることを
  確認し、結果をここか README に記録する。
-/

namespace TrinityG3

/-- 上層主定理の束（陳述スケッチ）。R9・R2・R3(1) の本体陳述の連言。
    各本体が証明されたら、本定義は対応する定理の連言への置き換え対象になる。 -/
def MainStatements : Prop :=
  R9Statement ∧ R2Statement ∧ R3Statement

end TrinityG3

/-! ## 公理確認（未着手）

主定理が証明されたら、以下を有効化して出力を記録する:

```
-- #print axioms TrinityG3.r9_main
-- #print axioms TrinityG3.r2_main
-- #print axioms TrinityG3.r3_main
```

期待される出力: `depends on axioms: [propext, Classical.choice, Quot.sound]`
（プロジェクト内 axiom と `sorryAx` が混じらないこと）。
-/
