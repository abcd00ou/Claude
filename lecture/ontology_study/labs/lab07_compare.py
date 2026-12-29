"""실습 7. 같은 시험지로 네 가지 검색을 비교한다. LLM 없이 '가져온 근거에 정답이 들어 있는가'만 잰다."""
from rdflib import RDF, RDFS
from ask import questions, run
from build_graph import MB, load
from lab01_text_rag import search

g = load()
QS = {q["id"]: q for q in questions()}
LABEL = {s: str(o) for s, o in g.subject_objects(RDFS.label)}
ENT = {str(g.value(s, RDFS.label)): s for s in g.subjects(MB.layer, None)}

# (업무, 질문, 정답 목록, 질의 생성이 고를 역량 질문)
EXAM = [
    ("자재", "EUV 감광액이 끊기면 영향받는 장기계약 고객 전부는?",
     ["가속기 업체 H", "가속기 업체 I", "맞춤형 칩 업체 J", "NPU 업체 K", "하이퍼스케일러 A", "하이퍼스케일러 B", "하이퍼스케일러 C",
      "아시아 클라우드 D", "중국 클라우드 E", "완성차 업체 W", "차량 부품사 X"], "Q05"),
    ("자재", "안전재고에 못 미치는 자재는?", ["EUV 감광액", "육불화텅스텐", "프로브 카드"], "Q04"),
    ("수요", "1분기에 가장 부족한 품목은?", ["GM-HBM4-48"], "Q09"),
    ("재고", "오래 쌓인 cSSD를 제안할 수 있는 거래처는?", ["PC 제조사 Q", "PC 제조사 R", "모듈 업체 Z", "게임기 업체 V", "산업용 PC 업체 AA"], "Q13"),
    ("가격", "모듈 업체 Z의 cSSD 견적은 누가 승인하나?", ["제출"], "Q16"),
    ("계약", "이번 달에 갱신 통보 기한이 끝나는 계약은?", ["하이퍼스케일러 A", "맞춤형 칩 업체 J"], "Q15"),
    ("이슈", "방문하기 전에 답변 기한이 지나는 고객은?", ["가속기 업체 H", "완성차 업체 W"], "Q21"),
    ("규제", "HBM 제안 전에 심사가 필요한 거래처는?", ["중국 클라우드 E", "중국 AI 칩 업체 L"], "Q29"),
    ("면담", "하이퍼스케일러 A 구매 담당이 중요하게 보는 것은?", ["분할 출하 일정"], None),
    ("면담", "스마트폰 업체 T의 신모델 일정에 변화가 있나?", ["한 분기 밀릴"], None),
    ("면담", "AI 클라우드 G가 물량을 확정하지 못하는 이유는?", ["투자 유치"], None),
    ("시장", "현물가가 내려간 제품은?", ["DDR5"], None),
]

def text(q, _):
    return [d for _, d in search(q, 5)]

def expand(q, _, hops=2):
    """이웃 확장: 질문에 나온 개체에서 출발해 관계를 hops번 따라가며 모두 가져온다."""
    front = {s for n, s in ENT.items() if n in q}
    seen, facts = set(front), set()
    for _ in range(hops):
        nxt = set()
        for n in front:
            for s, p, o in list(g.triples((n, None, None))) + list(g.triples((None, None, n))):
                if p in (RDF.type, RDFS.label, MB.layer, MB.source):
                    continue
                facts.add(f"{LABEL.get(s, s)} - {LABEL.get(p, p)} - {LABEL.get(o, o)}")
                nxt |= {x for x in (s, o) if x in LABEL} - seen
        seen |= nxt
        front = nxt
    return sorted(facts)

def query(_, qid):
    """질의 생성: LLM이 질의를 고르는 자리에 미리 짝지은 역량 질문을 둔다. 짝이 없으면 빈손이다."""
    return [" | ".join(r) for r in run(g, QS[qid])[1]] if qid else []

METHODS = {"텍스트": text, "이웃확장": expand, "질의": query, "결합": lambda q, i: text(q, i) + query(q, i)}

if __name__ == "__main__":
    for name, f in METHODS.items():
        got = [f(q, i) for _, q, _, i in EXAM]
        rec = [sum(any(a in c for c in ctx) for a in ans) / len(ans) for ctx, (_, _, ans, _) in zip(got, EXAM)]
        size = sum(sum(map(len, c)) for c in got) / len(EXAM)
        print(f"{name}: 정답 재현율 {sum(rec) / len(rec):.0%} | 평균 근거 {sum(map(len, got)) / len(EXAM):.0f}개, {size:,.0f}자")
        print("   " + " ".join(f"{e[0]} {r:.0%}" for e, r in zip(EXAM, rec)))

    _, q, ans, _ = EXAM[0]
    print("\n첫 문항에서 이웃 확장 단계를 늘리면")
    for h in (1, 2, 3, 4, 5):
        ctx = expand(q, None, h)
        hit = sum(any(a in c for c in ctx) for a in ans) / len(ans)
        print(f"  {h}단계: 근거 {len(ctx):,}개, 정답 재현율 {hit:.0%}")
