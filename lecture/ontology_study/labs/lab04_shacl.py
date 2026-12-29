"""실습 4. SHACL: 추론이 아니라 검사. 업무 규칙 다섯 개를 데이터에 적용한다."""
from pathlib import Path
from pyshacl import validate
from rdflib import Graph, Literal, RDF, RDFS, SH
from build_graph import MB, load

SHAPES = Graph().parse(Path(__file__).parent / "shapes.ttl")

def check(g):
    """위반 목록을 [(대상 이름, 메시지)]로 돌려준다."""
    _, rep, _ = validate(g, shacl_graph=SHAPES, advanced=True)
    out = []
    for r in rep.subjects(RDF.type, SH.ValidationResult):
        node = rep.value(r, SH.focusNode)
        out.append((str(g.value(node, RDFS.label) or node), str(rep.value(r, SH.resultMessage))))
    return sorted(set(out))

if __name__ == "__main__":
    g = load()
    found = check(g)
    print(f"현재 데이터: 위반 {len(found)}건")
    for n, m in found:
        print(f"  {n}: {m}")

    # 잘못된 계약 하나를 일부러 넣는다
    c = MB.CT_BAD
    g.add((c, RDF.type, MB.LongTermAgreement))
    g.add((c, RDFS.label, Literal("시험용 불량 계약")))
    g.add((c, MB.buyer, MB.NVIDIA))                 # 실제 기업에 가상 계약을 붙였다
    g.add((c, MB.forSku, MB.SK_H4_36))
    g.add((c, MB.quarterlyMinK, Literal(0)))
    g.add((c, MB.floorPrice, Literal(1300)))
    g.add((c, MB.ceilingPrice, Literal(1200)))
    new = [x for x in check(g) if x not in found]
    print(f"\n불량 계약 추가 뒤 새 위반: {len(new)}건")
    for n, m in new:
        print(f"  {n}: {m}")
