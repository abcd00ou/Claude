"""실습 3. 추론: 적지 않은 사실이 규칙에서 나온다. 그리고 추론은 검사가 아니다."""
import owlrl
from rdflib import OWL, RDF, RDFS
from build_graph import MB, data, ontology

def small():
    """계산이 빨리 끝나도록 제품군, 공정, 팹, 거래처, 기업, 계약만 쓴다."""
    d, keep = data(), {MB[c] for c in ("ProductFamily", "ProcessStep", "Material", "PublicFab", "Account", "Company", "LongTermAgreement", "SKU")}
    g = ontology()
    for s in {s for s, c in d.subject_objects(RDF.type) if c in keep}:
        for t in d.triples((s, None, None)):
            g.add(t)
    return g

def infer(g):
    owlrl.DeductiveClosure(owlrl.OWLRL_Semantics).expand(g)
    return g

if __name__ == "__main__":
    CHECKS = {
        "HBM4는 메모리의 하위 제품군이다 (전이)": (MB.HBM4, MB.subFamilyOf, MB.Memory),
        "장기계약은 계약이다 (하위 클래스)": (MB.CT_AI1_H4_36, RDF.type, MB.Contract),
        "가속기 업체 H는 이 계약을 가진다 (역관계)": (MB.A_AI1, MB.hasContract, MB.CT_AI1_H4_36),
        "SK하이닉스는 M15X를 운영한다 (역관계)": (MB.SK_hynix, MB.operates, MB.F_HY_M15X),
    }
    g = small()
    n, before = len(g), {k: t in g for k, t in CHECKS.items()}
    infer(g)
    print(f"트리플 {n:,}개 -> 추론 후 {len(g):,}개")
    for k, t in CHECKS.items():
        print(f"  {k}: {before[k]} -> {t in g}")

    # 함정: 가상 계약의 구매자 자리에 실제 기업을 잘못 넣었다. 오류가 날까?
    bad = small()
    bad.add((MB.CT_AI1_H4_36, MB.buyer, MB.NVIDIA))
    infer(bad)
    kinds = sorted(str(bad.value(c, RDFS.label)) for c in bad.objects(MB.NVIDIA, RDF.type) if (c, MB.module, None) in bad)
    print("\n잘못된 입력 뒤 엔비디아의 종류:", kinds)
    print("모순 보고:", "있음" if list(bad.subjects(RDF.type, OWL.Nothing)) else "없음")
