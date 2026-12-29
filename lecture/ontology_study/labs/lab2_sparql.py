"""실습 2. 온톨로지를 읽고 SPARQL로 여러 단계를 건너 질문하기."""
from pathlib import Path
from rdflib import Graph

g = Graph().parse(Path(__file__).with_name("scm.ttl"))
print("트리플 수:", len(g))

IMPACT = """
PREFIX ex: <http://example.org/scm#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
SELECT ?고객 ?제품 WHERE {
  ?s rdfs:label "한빛소재" ; ex:supplies ?item .
  ?item ex:partOf+ ?p .            # + : 한 번 이상 반복해서 따라간다
  ?c ex:buys ?p ; rdfs:label ?고객 .
  ?p rdfs:label ?제품 .
} ORDER BY ?고객"""

for row in g.query(IMPACT):
    print(f"영향 고객: {row[0]} (경유 제품: {row[1]})")
