"""content/app_lessons.py의 카드로 학습 앱 app.html을 만든다."""
import hashlib, json, sys
from pathlib import Path
R = Path(__file__).parent
sys.path.insert(0, str(R / "content"))
from app_lessons import LESSONS
from app_more import MORE
SHORT = ["지식의 네 길","RAG 분해","에이전트","온톨로지 정의","형태와 종류","업무 모델링","1주차 정리",
         "RDF와 SPARQL","OWL 추론","SHACL 검증","속성 그래프","GraphRAG","AX 에이전트","캡스톤"]
KEYS = {"s":"hb","f":"hxb","t":"hxb","q":"haxb","o":"hxb","g":"hxb","n":"haeub","v":"hb","p":"hfbx"}

out, seen = [], set()
for n, (short, (title, cards), m) in enumerate(zip(SHORT, LESSONS, MORE, strict=True), 1):
    heads = [c[1] for c in cards]
    assert set(m["deep"]) <= set(heads) and {a for a, _ in m["add"]} <= set(heads), title
    # 소개 카드, 기존 카드와 그 뒤에 붙는 새 카드, 마지막 말하기 앞의 정리 카드
    full = [dict(t="i", h=f"{n}일차에서 말하려는 것", b=m["say"], y=m["why"], x=m["know"])]
    for card in cards:
        if card is cards[-1]:
            assert card[0] == "v"
            full.append(dict(t="e", h=f"{n}일차 정리", x=m["sum"], y=m["mis"], b=m["nxt"]))
        for t, *v in [card] + [c for a, c in m["add"] if a == card[1]]:
            c = dict(zip(KEYS[t], v, strict=True), t=t)
            if c["h"] in m["deep"]: c["m"] = m["deep"][c["h"]]
            full.append(c)
    row = []
    for c in full:
        # 순서가 바뀌어도 복습 기록이 이어지도록 제목으로 번호를 만든다
        c["id"] = hashlib.sha1(c["h"].encode()).hexdigest()[:8]
        assert c["id"] not in seen, c["h"]; seen.add(c["id"])
        row.append(c)
    out.append({"title": title, "short": short, "say": m["say"], "cards": row})
html = (R / "app_template.html").read_text().replace("{{figs}}", (R / "content/figs.js").read_text()).replace("{{data}}", json.dumps(out, ensure_ascii=False).replace("<", "\\u003c"))
(R / "app.html").write_text(html)
print("수업", len(out), "카드", len(seen), "바이트", len(html.encode()))
