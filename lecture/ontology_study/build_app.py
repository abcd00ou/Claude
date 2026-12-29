"""content/app_lessons.py의 카드로 학습 앱 app.html을 만든다."""
import hashlib, json, sys
from pathlib import Path
R = Path(__file__).parent
sys.path.insert(0, str(R / "content"))
from app_lessons import LESSONS
SHORT = ["지식의 네 길","RAG 분해","에이전트","온톨로지 정의","형태와 종류","업무 모델링","1주차 정리",
         "RDF와 SPARQL","OWL 추론","SHACL 검증","속성 그래프","GraphRAG","AX 에이전트","캡스톤"]
KEYS = {"s":"hb","f":"hxb","t":"hxb","q":"haxb","o":"hxb","g":"hxb","n":"haeub","v":"hb"}

out, seen = [], set()
for short, (title, cards) in zip(SHORT, LESSONS, strict=True):
    row = []
    for t, *v in cards:
        c = dict(zip(KEYS[t], v, strict=True), t=t)
        # 순서가 바뀌어도 복습 기록이 이어지도록 제목으로 번호를 만든다
        c["id"] = hashlib.sha1(c["h"].encode()).hexdigest()[:8]
        assert c["id"] not in seen, c["h"]; seen.add(c["id"])
        row.append(c)
    out.append({"title": title, "short": short, "cards": row})
html = (R / "app_template.html").read_text().replace("{{data}}", json.dumps(out, ensure_ascii=False).replace("<", "\\u003c"))
(R / "app.html").write_text(html)
print("수업", len(out), "카드", len(seen), "바이트", len(html.encode()))
