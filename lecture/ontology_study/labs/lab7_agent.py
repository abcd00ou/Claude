"""실습 7. 온톨로지 기반 에이전트의 뼈대: 도구 선택 -> 조회 -> 변경 제안 -> 검증 -> 반영.
planner()는 LLM 자리에 놓은 규칙 함수다. 실제 LLM으로 바꿔도 나머지 구조는 같다."""
import re
from pathlib import Path
from rdflib import Graph, Literal, Namespace, RDFS
from pyshacl import validate
from lab1_text_rag import search

HERE = Path(__file__).parent
EX = Namespace("http://example.org/scm#")
g = Graph().parse(HERE / "scm.ttl")
shapes = Graph().parse(HERE / "shapes.ttl")
log = []

def find(name):
    return next((s for s, o in g.subject_objects(RDFS.label) if str(o) == name), None)

def search_docs(question):
    return [d for _, d in search(question, 2)]

def impacted_customers(supplier):
    q = """PREFIX ex: <http://example.org/scm#> PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
    SELECT DISTINCT ?n WHERE { ?s ex:supplies/ex:partOf+ ?p . ?c ex:buys ?p ; rdfs:label ?n } ORDER BY ?n"""
    return [str(r[0]) for r in g.query(q, initBindings={"s": find(supplier)})]

def set_lead_time(item, days):
    """복사본에 먼저 적용하고 SHACL을 통과한 변경만 반영한다."""
    trial = Graph() + g
    trial.set((find(item), EX.leadTimeDays, Literal(days)))
    ok, _, _ = validate(trial, shacl_graph=shapes)
    if ok:
        g.set((find(item), EX.leadTimeDays, Literal(days)))
    log.append(("set_lead_time", item, days, "반영" if ok else "거부"))
    return log[-1][-1]

TOOLS = {f.__name__: f for f in (search_docs, impacted_customers, set_lead_time)}

def planner(q):
    if m := re.search(r"(\S+) 납기를 (-?\d+)일", q):
        return "set_lead_time", (m[1], int(m[2]))
    if "영향" in q:
        return "impacted_customers", (q.split()[0],)
    return "search_docs", (q,)

if __name__ == "__main__":
    for q in ["한빛소재 공장은 어느 지역에 있나?", "한빛소재 공장이 멈추면 영향받는 고객사는?",
              "절연필름 납기를 60일로 바꿔줘", "절연필름 납기를 900일로 바꿔줘"]:
        tool, args = planner(q)
        print(f"{q}\n  도구: {tool}{args}\n  결과: {TOOLS[tool](*args)}")
    print("감사 로그:", log)
