"""CSV를 지식그래프로 바꾼다.  규칙은 하나: 열 이름이 곧 관계 이름이고, 관계의 종류는 schema/properties.csv가 정한다."""
import csv
from pathlib import Path
from rdflib import Graph, Literal, Namespace, OWL, RDF, RDFS, XSD

R = Path(__file__).parent
MB = Namespace("http://example.org/membiz#")
FILES = {  # 파일 이름 -> 클래스
    "public": dict(sources="Source", families="ProductFamily", processes="ProcessStep", nodes="TechNode", materials="Material",
                   equipment="Equipment", segments="Segment", companies="Company", vendor_products="VendorProduct",
                   platforms="Platform", fabs="PublicFab", facts="MarketFact", regulations="Regulation", events="Event"),
    "sim": dict(quarters="Quarter", own_sites="OwnSite", employees="Employee", skus="SKU", accounts="Account",
                supply_plan="SupplyPlan", forecasts="Forecast", contracts_lta="LongTermAgreement",
                contracts_quarterly="QuarterlyContract", contracts_spot="SpotDeal", inventory="Inventory",
                material_stock="MaterialStock", approval_rules="ApprovalRule", quotes="Quote", opportunities="Opportunity",
                trips="Trip", claims="Claim", work_processes="WorkProcess", ax_cases="AXCase"),
}

def read(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))

PROPS = {p["id"]: p for p in read(R / "schema/properties.csv")}

def ontology():
    g = Graph()
    g.bind("mb", MB)
    for c in read(R / "schema/classes.csv"):
        g.add((MB[c["id"]], RDF.type, OWL.Class))
        g.add((MB[c["id"]], RDFS.label, Literal(c["label"], lang="ko")))
        g.add((MB[c["id"]], MB.module, Literal(c["module"])))
        if c["subClassOf"]:
            g.add((MB[c["id"]], RDFS.subClassOf, MB[c["subClassOf"]]))
    for p in PROPS.values():
        u = MB[p["id"]]
        g.add((u, RDF.type, OWL.ObjectProperty if p["kind"] == "ref" else OWL.DatatypeProperty))
        g.add((u, RDFS.label, Literal(p["label"], lang="ko")))
        if p["range"]:
            g.add((u, RDFS.range, MB[p["range"]]))
        if p["inverseOf"]:
            g.add((u, OWL.inverseOf, MB[p["inverseOf"]]))
        if p["transitive"]:
            g.add((u, RDF.type, OWL.TransitiveProperty))
    return g

def data():
    g = Graph()
    g.bind("mb", MB)
    for layer, files in FILES.items():
        for name, cls in files.items():
            for row in read(R / f"data/{layer}/{name}.csv"):
                s = MB[row["id"]]
                g.add((s, RDF.type, MB[cls]))
                g.add((s, MB.layer, Literal("공개" if layer == "public" else "가상")))
                for col, val in row.items():
                    if not val or col == "id":
                        continue
                    if col == "label":
                        g.add((s, RDFS.label, Literal(val)))
                        continue
                    kind = PROPS[col]["kind"]            # 스키마에 없는 열이면 여기서 바로 멈춘다
                    if kind == "ref":
                        for v in val.split(";"):
                            g.add((s, MB[col], MB[v]))
                    else:
                        g.add((s, MB[col], Literal(val, datatype=XSD[kind]) if kind != "string" else Literal(val)))
    return g

def load():
    return ontology() + data()

if __name__ == "__main__":
    o, d = ontology(), data()
    o.serialize(R / "ontology.ttl")
    d.serialize(R / "data.ttl")
    subjects = set(d.subjects())
    broken = sorted({str(x).split("#")[1] for _, p, x in d if str(x).startswith(MB) and x not in subjects
                     and (x, RDF.type, OWL.Class) not in o})
    print(f"온톨로지 {len(o)}개, 데이터 {len(d)}개 트리플, 개체 {len(subjects)}개")
    print("끊어진 참조:", broken or "없음")
