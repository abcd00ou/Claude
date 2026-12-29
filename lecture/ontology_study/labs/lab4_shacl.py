"""실습 4. SHACL: 추론이 아니라 검사. 잘못된 데이터를 막는다."""
from pathlib import Path
from rdflib import Graph, Literal, Namespace, RDF, SH
from pyshacl import validate

HERE = Path(__file__).parent
EX = Namespace("http://example.org/scm#")
shapes = Graph().parse(HERE / "shapes.ttl")

def check(graph):
    ok, report, _ = validate(graph, shacl_graph=shapes)
    return ok, sorted(str(m) for m in report.objects(None, SH.resultMessage))

g = Graph().parse(HERE / "scm.ttl")
print("원본:", check(g))
g.add((EX.Resin, RDF.type, EX.Material))
g.add((EX.Resin, EX.leadTimeDays, Literal(-3)))
print("납기 -3일, 공급사 없는 소재 추가:")
for m in check(g)[1]:
    print("  위반:", m)
