"""실습 10. 영업 지원 에이전트의 뼈대: 도구 선택 -> 조회 -> 변경 제안 -> 검증 -> 승인 요청.
planner()는 LLM 자리에 놓은 규칙 함수다. 실제 LLM의 도구 호출로 바꿔도 나머지 구조는 같다."""
import re
from rdflib import Graph, Literal, RDF, RDFS
from ask import questions, run
from build_graph import MB, load
from lab01_text_rag import search
from lab04_shacl import check
from lab09_trip_brief import brief

g = load()
log = []
IDS = {str(o): s for s, o in g.subject_objects(RDFS.label)}

def ask_graph(qid):
    q = next(x for x in questions() if x["id"] == qid)
    cols, rows = run(g, q)
    return f"{q['title']} -> {len(rows)}건. 첫 줄: " + " | ".join(rows[0])

def search_memo(text):
    return search(text, 1)[0][1]

def trip_warnings(account):
    trips = sorted((g.value(t, MB.startDate), t) for t in g.subjects(MB.visits, IDS[account]))
    return brief(g, trips[0][1]).split("\n\n")[0]

def draft_quote(account, sku, price, qty):
    """복사본에 견적을 넣어 SHACL로 검사한다. 통과해도 확정하지 않고 승인권자에게 넘긴다."""
    a, s = IDS[account], IDS[sku]
    trial = Graph() + g
    q = MB[f"QT_NEW_{len(log) + 1}"]
    facts = [(q, RDF.type, MB.Quote), (q, RDFS.label, Literal(f"{account} {sku} 새 견적")), (q, MB.fromAccount, a), (q, MB.forSku, s),
             (q, MB.quotedPrice, Literal(price)), (q, MB.quantityK, Literal(qty)), (q, MB.quoteStatus, Literal("승인 대기"))]
    for t in facts:
        trial.add(t)
    bad = [m for n, m in check(trial) if n == f"{account} {sku} 새 견적"]
    if bad:
        log.append((account, sku, price, "거부"))
        return "거부: " + " / ".join(bad)
    for t in facts:
        g.add(t)
    off = 100 * (1 - price / float(g.value(s, MB.listPrice)))
    rules = sorted((float(g.value(r, MB.maxDiscountPct)), str(g.value(r, MB.approver))) for r in g.subjects(RDF.type, MB.ApprovalRule))
    who = next(w for m, w in rules if off <= m)
    log.append((account, sku, price, f"승인 대기({who})"))
    return f"규칙 통과. 할인율 {off:.1f}%이므로 {who}의 승인을 요청한다"

TOOLS = {f.__name__: f for f in (ask_graph, search_memo, trip_warnings, draft_quote)}

def planner(t):
    if m := re.match(r"(.+?)에 (GM-\S+(?: \(\d+단\))?) (\d+)천 개를 ([\d.]+)에 견적", t):
        return "draft_quote", (m[1], m[2], float(m[4]), int(m[3]))
    if m := re.match(r"(.+?) 출장", t):
        return "trip_warnings", (m[1],)
    for word, qid in (("감광액", "Q05"), ("부족", "Q09"), ("오래된 재고", "Q13")):
        if word in t:
            return "ask_graph", (qid,)
    return "search_memo", (t,)

if __name__ == "__main__":
    for t in ["EUV 감광액이 끊기면 어느 계약이 흔들려?",
              "하이퍼스케일러 A 구매 담당이 중요하게 보는 게 뭐였지?",
              "가속기 업체 H 출장 준비해줘",
              "하이퍼스케일러 A에 GM-RDIMM-64GB 500천 개를 294에 견적 내줘",
              "PC 제조사 R에 GM-cSSD-1TB 300천 개를 72에 견적 내줘",
              "중국 AI 칩 업체 L에 GM-HBM3E-36 (12단) 20천 개를 640에 견적 내줘"]:
        tool, args = planner(t)
        print(f"요청: {t}\n  도구: {tool}{args}\n  결과: {TOOLS[tool](*args)}")
    print("감사 로그:")
    for x in log:
        print("  ", x)
