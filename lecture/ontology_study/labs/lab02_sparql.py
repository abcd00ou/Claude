"""실습 2. 업무 질문을 SPARQL로 묻는다. 질의문은 questions.rq에 있다."""
from ask import questions, run
from build_graph import load

g = load()
print(f"트리플 {len(g):,}개를 읽었다")
for q in questions():
    if q["id"] in ("Q05", "Q15", "Q21"):
        cols, rows = run(g, q)
        print(f"\n{q['id']} {q['title']}\n  [{' | '.join(cols)}]")
        for r in rows:
            print("  " + " | ".join(r))
