"""content/*.md + 실습 실행 결과 -> index.html.  실행: python build.py (pip install markdown 필요)"""
import html, os, re, subprocess, sys
from pathlib import Path
import markdown
sys.dont_write_bytecode = True
R = Path(__file__).parent
sys.path.insert(0, str(R / "content"))
from quiz import QUIZ1, QUIZ2

LADDER = ["용어집: 단어와 뜻을 적는다", "분류체계: 상위와 하위를 나눈다", "시소러스: 동의어와 관련어를 잇는다 (SKOS)",
          "가벼운 온톨로지: 클래스, 관계, 속성 (RDFS)", "형식 온톨로지: 논리 규칙과 자동 추론 (OWL)"]
ROAD = [("지금부터 2주", "이해하고 설명한다", "산출물: 작은 온톨로지, 비교 평가표, 60분 강의"),
        ("3개월까지", "업무 질문 5개를 실제 데이터로 푼다", "산출물: 시범 과제 1건, 일반 RAG와의 비교, 사내 강의 2회"),
        ("1년까지", "여러 시스템이 함께 쓰는 의미 계층을 운영한다", "산출물: 책임자와 변경 절차, 자동 검증, 에이전트 1종 연결"),
        ("3년까지", "한 도메인의 기준을 만드는 사람이 된다", "산출물: 도메인 온톨로지, 외부 발표나 공개 표준 기여")]

def run(f):
    out = subprocess.run([sys.executable, f], cwd=R / "labs", capture_output=True, text=True, check=True,
                         env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}).stdout.strip()
    return f'<div class="box run"><span>{f} 출력</span><pre>{html.escape(out)}</pre></div>'

def code(f):
    return (f'<details><summary>전체 코드: {f}</summary><div class="box"><button class="cp">복사</button>'
            f'<pre><code>{html.escape((R / "labs" / f).read_text().strip())}</code></pre></div></details>')

def bars():
    out = run("lab6_graphrag.py")
    s = '<p><b>정답 재현율(옅은 막대)과 근거 재현율(진한 막대)</b></p>'
    for n, a, e in re.findall(r"([가-힣]+): 정답 재현율 (\d+)% \| 근거 재현율 (\d+)%", out):
        s += f'<div class="bar"><b>{n}</b><div><i class="o" style="width:{a}%">정답 {a}%</i><i style="width:{e}%">근거 {e}%</i></div></div>'
    return s

quiz = lambda q: "".join(f"<details><summary>{a}</summary><p>{b}</p></details>" for a, b in q)
FIX = {"ladder": lambda: '<div class="lad">' + "".join(f'<div style="width:{52 + 12 * i}%">{x}</div>' for i, x in enumerate(LADDER)) + "</div>",
       "quiz1": lambda: quiz(QUIZ1), "quiz2": lambda: quiz(QUIZ2), "bars": bars,
       "road": lambda: '<div class="road">' + "".join(f"<div><b>{a}</b><p>{b}</p><p>{c}</p></div>" for a, b, c in ROAD) + "</div>"}

def md(t):
    h = markdown.markdown(t, extensions=["tables", "fenced_code", "sane_lists"])
    h = h.replace("<table>", '<div class="t"><table class="stack">').replace("</table>", "</table></div>")
    def sub(m):
        k, _, a = m[1].partition(":")
        return {"run": run, "code": code}[k](a) if a else FIX[k]()
    return re.sub(r"<p>((?:\{\{.+?\}\}\s*)+)</p>", lambda m: re.sub(r"\{\{(.+?)\}\}", sub, m[1]), h)

days, nav, plan = [], [], ["<div><b>1주차: 이해하고 설명하기</b>", "<div><b>2주차: 만들고 검증하기</b>"]
text = (R / "content/week1.md").read_text() + "\n" + (R / "content/week2.md").read_text()
for i, d in enumerate(re.split(r"^## ", text, flags=re.M)[1:], 1):
    head, _, body = d.partition("\n")
    _, title, _ = [x.strip() for x in head.split(" | ")]
    parts = ""
    for p in re.split(r"^### ", body, flags=re.M)[1:]:
        name, _, t = p.partition("\n")
        cls = {"과제": ' class="task"', "예상 결과": ' class="out"'}.get(name.strip(), "")
        parts += f'<section class="part"><h3>{name.strip()}</h3><div{cls}>{md(t)}</div></section>'
    days.append(f'<article class="day" id="day-{i}"><header><span>{i}일차</span><h2>{title}</h2></header>{parts}</article>')
    nav.append(f'<a href="#day-{i}">{i}일차</a>')
    plan[(i - 1) // 7] += f'<label><input type="checkbox" id="c-day-{i}" aria-label="{i}일차 완료"><a href="#day-{i}">{i}일차. {title}</a></label>'
nav = ['<a href="#plan">일정</a>'] + nav + ['<a href="#blueprint">청사진</a>']
out = (R / "template.html").read_text()
for k, v in {"NAV": "".join(nav), "PLAN": "".join(p + "</div>" for p in plan), "DAYS": "".join(days),
             "BLUEPRINT": md((R / "content/blueprint.md").read_text())}.items():
    out = out.replace("{{" + k + "}}", v)
assert "{{" not in out.replace("{{since", ""), re.findall(r".{30}\{\{.{30}", out)
(R / "index.html").write_text(out)
print("days", len(days), "bytes", len(out.encode()))
