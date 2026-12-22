# trinity-ii-game

Equilibrium payoffs of the three-player game in Trinity-Infinity Series II: the exact set for 1/2 ≤ δ ≤ 1/√2 and a sharp threshold（Trinity-Infinity Series II の三人のゲームの均衡の利得：1/2 ≤ δ ≤ 1/√2 での正確な集合と、境目）

種類：数学の稿（草稿）　状態：草稿、版 0.1（2026-12-01）

[English](README.en.md)

## この稿の扱い

これは草稿です。
査読を受けていません。
プレプリントの場にも、DOI を付ける場にも置いていません。
この稿には DOI がありません。
2026-12-01 に、プレプリントの場には出さず、このリポジトリに置くと利用者が決めました。

紙面は 10 頁です。
原稿は `paper/trinity-ii-game.tex`、組んだ PDF は `paper/trinity-ii-game.pdf` です。

## 何が新しく、何が新しくないか

Trinity-Infinity Series II そのものには、数学として新しいものはありません。
その作用素はアフィン反復で、Friedkin–Johnsen モデルの特殊な場合です。
この評価は trinity-infinity の正誤表のとおりで、この稿でも変えていません。

この稿が扱うのは、Series II 第4節が例に使った三人の囚人のジレンマです。
割引因子 δ で繰り返し、純粋戦略と公開の乱数を許したときの部分ゲーム完全均衡の利得の集合を E(δ) と書きます。

前の稿（Figshare `10.6084/m9.figshare.35050300` の第8節）は、E(δ) が 23 点の凸包 P23(δ) に等しいことを、九つの有理数の δ でだけ証明しました。
この稿の新しい結果は次の四つです。

| 結果 | 中身 | 状態 |
| --- | --- | --- |
| 定理 5 | 1/2 ≤ δ < 1 のすべてで E(δ) ⊆ P23(δ) | 新しい。計算機を使った厳密な証明 |
| 定理 6 | 1/2 ≤ δ ≤ 1/√2 のすべてで E(δ) = P23(δ) | 新しい。前の稿は九つの値でだけ証明した |
| 定理 7 | 1/√2 < δ < 1 のすべてで E(δ) ≠ P23(δ) | 新しい。前の稿は二つの値の数値だけだった |
| 系 8 | 1/2 ≤ δ ≤ 1/√2 での E(δ) の体積は ½(8δ⁵ − 24δ⁴ + 29δ³ − 25δ² + 19δ − 3) | 新しい。定理 6 から出る |

紙面の第2節と第3節は、前の稿の第8節の結果を、証明とともに述べ直したものです。
紙面の状態の表は、述べ直した結果と新しい結果を分けています。
1/√2 より大きい δ での E(δ) は、まだ分かっていません。
混合戦略を許したときに E(δ) が変わるかどうかも、まだ分かっていません。

### 新しさの判定は、暫定です

いちばん近い先行研究は、Stahl（1991）と Berg–Kärki（2018）です。
この二つの全文を、この稿を書いた環境からは読めていません。
「文献に見つからなかった」という判定は、全文を読んでいない文献を含んだ判定です。
紙面の第8節に、どの文献をどこまで読んだかを書いてあります。

### Series II の例の訂正

Series II 第4節は、利得 (2,4,2) が「いずれ支えられる」と印字しています。
これは誤りです。
どの δ < 1 でも、(2,4,2) は均衡の利得になりません。
紙面の注 4 がこれを述べています。
凍結した Series II の PDF は変えていません。
訂正は trinity-infinity の正誤表の E7 にあります。

## 証明の組み立て

証明は計算機を使いますが、どの段も厳密です。
係数はどれも δ の有理式です。
区間の上での符号は、分子と分母の実根を孤立させて決めます。
浮動小数は、証明書を探すときにだけ使い、確かめるときには使いません。

- P23(δ) の面は 24 枚あります（`scripts/incid.py`、`scripts/endpoint.py`）。
- そのうち 12 枚は、個人合理性などの初等的な理由で E(δ) に効きます。残りの 12 枚が新しい面です。
- 新しい面と八つの純粋戦略の組ごとに、線形計画の双対の証明書を一つずつ置きます。証明書は 96 個です（`scripts/certs.json`）。
- 96 個のうち 90 個は、初等的な 12 枚の面だけを使います。
- `scripts/verify_certs.py` は、証明書を探す `scripts/cert.py` を読まずに制約を作り直し、96 個を区間の全体で確かめます。
- `scripts/gen.py` は、23 点のそれぞれがどの δ で生成されるかを厳密に決めます。D の族の 6 点だけが、1/√2 を境に生成されなくなります。

## 台本と出力

| 台本 | 役目 | 出力 |
| --- | --- | --- |
| `scripts/sym.py` | P23(δ) の頂点と面を記号で求める | `expected/sym.out` |
| `scripts/incid.py` | 面の構造を (1/2, 1) の全体で確かめる | `expected/incid.out` |
| `scripts/endpoint.py` | δ = 1/2 と 1/√2 で、24 の不等式が P23 を切り出すことを確かめる | `expected/endpoint.out` |
| `scripts/verify_certs.py` | 96 個の証明書を、二つの区間で厳密に確かめる | `expected/verify_certs.out`、`expected/verify_certs_half_open.out` |
| `scripts/gen.py` | 生成の補題 | `expected/gen.out` |
| `scripts/volume.py` | 体積の多項式 | `expected/volume.out` |
| `scripts/cert.py` | 証明書を探し直す | `expected/cert.out` |
| `scripts/make_tables.py` | 紙面の付録の二つの表を作る | `expected/make_tables.out` |
| `scripts/jyc_check.py`、`scripts/bp23.py` | 第6節の数値。証明には使わない | `expected/jyc_check.out`、`expected/bp23.out` |

`scripts/p23.py` と `scripts/p23_facets.py` は、golden-window-resolution の台本の写しで、一字も変えていません（MIT）。

```
python3 verification/run_scripts.py [proofs|tables|search|numerics]   # 台本を回して expected/ と一字一句比べる
python3 verification/check_numbers.py      # 紙面と README の数を、台本の出力と突き合わせる（--break）
python3 verification/check_text.py         # 所属・使わない語・CITATION.cff・DOI・開示（--break）
python3 verification/check_copies.py       # 正本の写し・題・PDF（--break）
```

`search` は証明書を探し直し、出てきたものが `scripts/certs.json` と一字一句同じであることを確かめます。
`numerics` の `jyc_check.py` は七分ほど掛かります。

## Lean の骨格（lean/）

`lean/` に、この稿のゲームの基礎の結果を Lean 4 で形式化するための骨格があります。
2026-12-22 に置きました。
対象は R9 の上界、R3(1)、R2 です。
Lean は v4.15.0、Mathlib は v4.15.0 に固定しています。
まだ証明していない主張は、`sorry` を使わず、陳述だけを `Prop` として置いています。
証明したのは、土台の補題の一部です。
主な結果は、まだ証明していません。
陳述が偽だった二つは、否定を証明して記録しました。
CI の `lean` の仕事が、`lean/` を組み、`sorry`・`admit`・独自の `axiom` が無いことを確かめます（`verification/check_lean.py`）。
詳しくは `lean/README.md` にあります。

## 言語モデルの利用

この稿には、言語モデル Claude Code（Anthropic）を使いました。
著者の求めで、文献の検索、証明書の探索と確認、台本の作成と実行、本文の下書きに使いました。
証明済みとした主張は、どれも紙面の議論か、ここに置いた厳密な計算に拠っています。
`lean/` の骨格は、言語モデル Muse（Meta）が書きました。Claude Code は、その置き場と CI を用意しました。
責任は著者が負います。
Claude は著者ではありません。
Muse も著者ではありません。

## ライセンス

稿と文書は CC BY 4.0（`LICENSE`）、台本は MIT（`LICENSE-CODE`）です。
`lean/` の Lean のコードは MIT（`lean/LICENSE`）です。

## 関係する場所

- Trinity-Infinity の三篇と正誤表：trinity-infinity のリポジトリ
- 前の稿：Figshare `10.6084/m9.figshare.35050300`、その原稿と台本は golden-window-resolution のリポジトリ
- 誤りの知らせ：issue の様式「誤りの知らせ」
