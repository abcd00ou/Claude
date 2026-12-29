"""실습 6. 텍스트 검색 대 그래프 검색 비교 평가.
LLM 없이 '검색된 근거에 정답이 들어 있는가'만 잰다(문맥 재현율)."""
from pathlib import Path
from rdflib import Graph, Namespace, OWL, RDF, RDFS
from lab1_text_rag import search

EX = Namespace("http://example.org/scm#")
g = Graph().parse(Path(__file__).with_name("scm.ttl"))
# 클래스("소재" 같은 일반어)는 빼고 실제 개체의 이름만 쓴다
NAMES = {str(o): s for s, o in g.subject_objects(RDFS.label)
         if not any(str(t).startswith(str(OWL)) for t in g.objects(s, RDF.type))}
KOR = {EX.supplies: "공급한다", EX.partOf: "구성품이다", EX.buys: "구매한다"}

def graph_search(question, hops=4):
    """1) 질문 속 개체 찾기 -> 2) 관계를 hops만큼 확장 -> 3) 사실을 문장으로 바꾸기"""
    front = {n for name, n in NAMES.items() if name in question}
    seen, facts = set(front), []
    for _ in range(hops):
        nxt = set()
        for s, p, o in g:
            if p in KOR and (s in front or o in front):
                fact = f"{g.value(s, RDFS.label)} -{KOR[p]}-> {g.value(o, RDFS.label)}"
                if fact not in facts:
                    facts.append(fact)
                nxt |= {s, o} - seen
        seen |= nxt
        front = nxt
    return facts

# (질문, 정답, 근거 사슬). 근거 한 칸 = 한 문장 안에 함께 나와야 하는 두 개체
QUESTIONS = [
    ("절연필름을 공급하는 회사는?", ["한빛소재"], [("한빛소재", "절연필름")]),
    ("메모리Z를 구매하는 회사는?", ["파인모바일"], [("파인모바일", "메모리Z")]),
    ("한빛소재 공장은 어느 지역에 있나?", ["충청"], [("한빛소재", "충청")]),
    ("한빛소재 공장이 멈추면 영향받는 고객사는?", ["노바클라우드", "오리온서버"],
     [("한빛소재", "절연필름"), ("절연필름", "패키지기판"), ("패키지기판", "메모리X"),
      ("패키지기판", "메모리Y"), ("노바클라우드", "메모리X"), ("오리온서버", "메모리Y")]),
    ("노바클라우드가 사는 제품에 들어가는 소재의 공급사는?", ["한빛소재", "다온기판"],
     [("노바클라우드", "메모리X"), ("패키지기판", "메모리X"), ("다온기판", "패키지기판"),
      ("절연필름", "패키지기판"), ("한빛소재", "절연필름")]),
]

def answer_recall(ctx, answers):
    return sum(any(a in c for c in ctx) for a in answers) / len(answers)

def evidence_recall(ctx, chain):
    return sum(any(a in c and b in c for c in ctx) for a, b in chain) / len(chain)

def text_search(q):
    return [d for _, d in search(q, 3)]

if __name__ == "__main__":
    methods = {"텍스트": text_search, "그래프": graph_search,
               "결합": lambda q: text_search(q) + graph_search(q)}
    n = len(QUESTIONS)
    for name, f in methods.items():
        ans = [answer_recall(f(q), a) for q, a, _ in QUESTIONS]
        ev = [evidence_recall(f(q), e) for q, _, e in QUESTIONS]
        size = sum(len(f(q)) for q, _, _ in QUESTIONS) / n
        print(f"{name}: 정답 재현율 {sum(ans)/n:.0%} | 근거 재현율 {sum(ev)/n:.0%} | 평균 근거 {size:.1f}개")
        print("   문항별 근거:", " ".join(f"{x:.0%}" for x in ev))
