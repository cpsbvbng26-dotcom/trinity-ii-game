# trinity-ii-game

稿 "Equilibrium payoffs of the three-player game in Trinity-Infinity Series II: the exact set for 1/2 ≤ δ ≤ 1/√2 and a sharp threshold" の原稿・PDF・台本・証明書。
Trinity-Infinity Series II 第4節のゲームの続きで、Figshare の稿（`10.6084/m9.figshare.35050300`）の第8節が九つの値でだけ証明したことを、区間の全体で証明する。
草稿であり、査読を受けておらず、プレプリントの場にも DOI の場にも置いていない（2026-12-01 に利用者が決めた）。10 リポジトリの外に置く（golden-window-resolution と同じ扱い）。

## 決めごと

1. **DOI を推測で埋めない**。この稿には DOI が無い。利用者から番号を受け取るまで、どこにも DOI を書かない。`verification/check_text.py` が、CITATION.cff と README の DOI の欄を見る。
2. **公開した版を改変しない**。版を付けて公開したら、その PDF は凍結する。誤りは正誤表と `self-correction` に記録する。版を付けるまでは草稿として直してよい。
3. **所属を書かない**。自称の肩書きも書かない。`verification/check_text.py` が止める（語は符号で組んであり、ここには書き写さない）。
4. **知られている結果を自分の結果として書かない**。紙面の状態の表（restated / new / open）と本文を食い違わせない。新規性の判定は暫定である（Stahl 1991 と Berg–Kärki 2018 の全文を読めていない）。その断りを外さない。
5. **紙面に数を書いたら、出した台本と出力を置き、`check_numbers.py` に一行足す**。
6. **検査の期待値・乱数種を、通すために変えない**。`expected/` は台本の出力そのもの。落ちたら中身を直す。足した検査は壊して落ちることを確かめる（`--break`）。
7. **証明書は浮動小数で探し、厳密な計算で確かめる**。`scripts/verify_certs.py` は探す側（`cert.py`）を読まずに、制約を作り直して確かめる。この分け方を崩さない。
8. **言語モデル利用の開示は消さない。Claude を著者にしない**（紙面・CITATION.cff・README）。
9. 稿と散文は CC BY 4.0、台本は MIT。勝手に変えない。`scripts/p23.py` と `scripts/p23_facets.py` は golden-window-resolution の台本の写しで、一字も変えない。
10. `SECURITY.md` と `.github/ISSUE_TEMPLATE/error-report.yml` と `.github/workflows/empty-issue.yml` と、突き合わせの受付の `.github/checked-intake/verify.js` と `.github/workflows/checked-intake.yml` の五つは、cpsbvbng26-dotcom の正本と一字一句同じに置く。`check_copies.py` がハッシュで見る。受付の設定 `.github/checked-intake/config.json` はこのリポジトリのもので、写しではない。
11. 枝を切って PR にする。コミットは種別ごとに分ける（原稿・PDF・台本・検査・文書）。マージの本文に開示の二行を入れる。
12. **Claude は利用者に命令しない**（cpsbvbng26-dotcom の決めごと 16）。返答・PR・文書に利用者の作業の一覧を書かない。Claude に触れられないものは、触れられないという事実だけを書く。利用者が自分から手順を求めたときだけ手順を書く。
13. **他人の書いたものを言語モデルに渡さない。**
    運営者のほかの人が書いたもの（issue の題・本文・コメント、図鑑の寄せ書き、知らせ、メール）は、
    Claude にもほかの言語モデルにも渡さない。同意があっても渡さない。
    どの様式にも、言語モデルに渡すことへの同意の欄を置かない。
    Claude は、運営者のほかの人が開いた issue・コメント・投稿・メールを読まない。
    `list_issues` で一覧を取らない（本文も返る）。`search_issues` には `author:cpsbvbng26-dotcom` を付け、
    利用者（運営者）が開いた issue だけを読む。
    2026-11-13 から 2026-11-29 までは、同意の欄に印のある題と本文を読んでいた。その事実は記録から消さない。
    2026-11-30 に利用者が求め、Claude が決めた。
14. **合っているかを、最低 10 回確かめる**（cpsbvbng26-dotcom の決めごと 18）。報告・コミット・PR・マージの前に、互いに独立したやり方で 10 回確かめ、回数とやり方を一行で書く。
15. **独学の系列の続きとして置く**（cpsbvbng26-dotcom の決めごと 15）。学部一年次の成果である Series II の続きと修正であって、新しい主題ではない。

```
python3 verification/run_scripts.py [proofs|tables|search|numerics]   # 台本を回して expected/ と一字一句比べる（proofs は五分ほど、numerics は七分ほど）
python3 verification/check_numbers.py      # 紙面と README の数を、台本の出力と突き合わせる（--break）
python3 verification/check_text.py         # 所属・使わない語・CITATION.cff・DOI の欄・開示（--break）
python3 verification/check_copies.py       # 正本の写し・題・PDF の題と頁数（--break）
cd paper && pdflatex trinity-ii-game.tex && pdflatex trinity-ii-game.tex   # 組み直す（表は scripts/make_tables.py の生成物）
```
