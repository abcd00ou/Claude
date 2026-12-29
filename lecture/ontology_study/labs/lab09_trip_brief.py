"""실습 9. 출장 전 고객 브리프. 여섯 부서의 데이터를 한 장으로 모으고, 일정이 어긋난 곳을 먼저 경고한다."""
import sys
from datetime import date
from rdflib import RDF, RDFS
from ask import PREFIX, fmt
from build_graph import MB, load
from lab08_allocation import allocate

TODAY = date(2026, 12, 28)

def brief(g, trip):
    L = lambda n: str(g.value(n, RDFS.label))
    start, out, warn = g.value(trip, MB.startDate).toPython(), [], []
    out.append(f"[{L(trip)}] {start} {g.value(trip, MB.city)} | 출장자 {', '.join(sorted(L(e) for e in g.objects(trip, MB.traveler)))}")
    out.append(f"목적: {g.value(trip, MB.purpose)}")
    for a in sorted(g.objects(trip, MB.visits)):
        q = lambda body: list(g.query(PREFIX + body, initBindings={"a": a}))
        out.append(f"\n■ {L(a)} ({g.value(a, MB.tier)}, {g.value(a, MB.country)})")
        for o in g.objects(trip, MB.relatedTo):
            if g.value(o, MB.fromAccount) == a:
                rivals = ", ".join(sorted(L(c) for c in g.objects(o, MB.competitor)))
                out.append(f"영업 기회: {L(o)} | 확률 {fmt(g.value(o, MB.winProbability))}% | 경쟁사 {rivals} | 할 일: {g.value(o, MB.nextAction)}")
        for n, sev, due, act in q("""SELECT ?n ?v ?d ?x WHERE { ?c a mb:Claim ; mb:fromAccount ?a ; rdfs:label ?n ; mb:severity ?v ; mb:dueDate ?d ;
                 mb:claimStatus ?s ; mb:nextAction ?x . FILTER(?s != "종결") } ORDER BY ?d"""):
            out.append(f"미해결 이슈: {n} | 심각도 {sev} | 기한 {due} | {act}")
            if due.toPython() < start:
                warn.append(f"'{n}' 답변 기한({due})이 출발일보다 빠르다. 방문 전에 먼저 회신한다")
        for n, end, notice in q("""SELECT ?n ?e ?t WHERE { ?c mb:buyer ?a ; rdfs:label ?n ; mb:endDate ?e ; mb:noticeDate ?t . FILTER(?t <= "2027-06-30"^^xsd:date) } ORDER BY ?t"""):
            out.append(f"만료 임박 계약: {n} | 통보 기한 {notice} | 만료 {end}")
            if notice.toPython() < start:
                warn.append(f"'{n}' 갱신 통보 기한({notice})이 {(notice.toPython() - TODAY).days}일 남았고 출장보다 빠르다. 서면 통보를 먼저 보낸다")
        gaps = []
        for (s,) in q("SELECT DISTINCT ?s WHERE { ?f a mb:Forecast ; mb:fromAccount ?a ; mb:forSku ?s ; mb:inQuarter mb:Q_1Q27 }"):
            r = allocate(g, s, MB.Q_1Q27)[3][a]
            if r["got"] / r["need"] < .995:
                gaps.append((r["got"] / r["need"], L(s)))
        out.append("1분기 배분 초안이 수요에 못 미치는 품목: " + (", ".join(f"{n} {v:.0%}" for v, n in sorted(gaps)) or "없음"))
        for m, h, s in q("""SELECT DISTINCT ?m ?h ?s WHERE { ?k a mb:MaterialStock ; mb:ofMaterial ?x ; mb:onHandDays ?h ; mb:safetyDays ?s . FILTER(?h < ?s) ?x rdfs:label ?m .
                 ?c mb:buyer ?a ; mb:forSku ?u . ?u (mb:madeOn|(mb:ofFamily/mb:subFamilyOf*))/mb:requiresProcess/mb:usesMaterial ?x } ORDER BY ?h"""):
            out.append(f"납기 위험 자재: {m} 보유 {h}일, 안전 {s}일")
    fams = {f for o in g.objects(trip, MB.relatedTo) for s in g.objects(o, MB.forSku) for f in g.transitive_objects(g.value(s, MB.ofFamily), MB.subFamilyOf)}
    facts = [(str(g.value(g.value(m, MB.source), MB.grade)), L(m), L(g.value(m, MB.source))) for m in g.subjects(RDF.type, MB.MarketFact)
             if g.value(m, MB.aboutFamily) in fams and str(g.value(m, MB.metric)) in ("현물가", "계약가 변동", "수급", "계약 구조")]
    out.append("\n■ 가격 협상에 나올 시장 사실 [등급]")
    out += [f"[{gr}] {n} ({s})" for gr, n, s in sorted(facts)]
    return "\n".join(["먼저 할 일"] + [f"  ! {w}" for w in warn or ["없음"]] + [""] + out)

if __name__ == "__main__":
    print(brief(load(), MB[sys.argv[1] if len(sys.argv) > 1 else "TR_01"]))
