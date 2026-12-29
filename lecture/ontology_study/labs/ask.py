"""역량 질문을 실행한다.  python ask.py        -> 목록과 결과 건수
                         python ask.py Q05    -> 질문 하나의 결과"""
import re, sys
from pathlib import Path
from build_graph import load

PREFIX = "PREFIX mb: <http://example.org/membiz#>\nPREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>\nPREFIX xsd: <http://www.w3.org/2001/XMLSchema#>\n"

def questions():
    out = []
    for block in re.split(r"^### ", (Path(__file__).parent / "questions.rq").read_text(encoding="utf-8"), flags=re.M)[1:]:
        head, note, body = block.split("\n", 2)
        qid, area, title = [x.strip() for x in head.split(" | ")]
        out.append(dict(id=qid, area=area, title=title, note=note.lstrip("# "), sparql=body.strip()))
    return out

def fmt(v):
    if v is None:
        return ""
    x = v.toPython()
    if isinstance(x, bool) or not isinstance(x, (int, float)) and x.__class__.__name__ != "Decimal":
        return str(x)
    return f"{float(x):,.1f}".rstrip("0").rstrip(".")

def run(g, q):
    r = g.query(PREFIX + q["sparql"])
    cols = [str(v) for v in r.vars]
    lists = set(re.findall(r"GROUP_CONCAT\(.*? AS \?(\w+)\)", q["sparql"]))   # 묶은 목록은 순서가 정해져 있지 않으므로 가나다순으로 맞춘다
    return cols, [[", ".join(sorted(fmt(v).split(", "))) if c in lists else fmt(v) for c, v in zip(cols, row)] for row in r]

if __name__ == "__main__":
    g, want = load(), sys.argv[1:]
    for q in questions():
        if want and q["id"] not in want:
            continue
        cols, rows = run(g, q)
        print(f"{q['id']} [{q['area']}] {q['title']} -> {len(rows)}건")
        if want:
            print(" | ".join(cols))
            for r in rows:
                print(" | ".join(r))
