"""실습 3. 추론: 적지 않은 사실이 규칙에서 나온다."""
from pathlib import Path
from rdflib import Graph, Namespace, RDF
import owlrl

EX = Namespace("http://example.org/scm#")
g = Graph().parse(Path(__file__).with_name("scm.ttl"))
CHECKS = {
    "한빛소재는 공급사다 (domain)": (EX.Hanbit, RDF.type, EX.Supplier),
    "한빛소재는 기업이다 (subClassOf)": (EX.Hanbit, RDF.type, EX.Company),
    "절연필름은 메모리X의 구성품이다 (transitive)": (EX.Film, EX.partOf, EX.MemX),
    "절연필름의 공급처는 한빛소재다 (inverseOf)": (EX.Film, EX.suppliedBy, EX.Hanbit),
}
before = {k: t in g for k, t in CHECKS.items()}
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)
for k, t in CHECKS.items():
    print(f"{k}: 추론 전 {before[k]} -> 추론 후 {t in g}")

# 함정: domain은 '검사'가 아니라 '추론'이다. 고객사에 supplies를 잘못 써도 오류가 나지 않는다.
g2 = Graph().parse(Path(__file__).with_name("scm.ttl"))
g2.add((EX.Pine, EX.supplies, EX.Film))
owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g2)
print("잘못 입력한 파인모바일이 공급사로 추론됨:", (EX.Pine, RDF.type, EX.Supplier) in g2)
