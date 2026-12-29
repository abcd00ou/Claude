"""content/*.md + 실습 실행 결과 -> index.html.  실행: python build.py (pip install markdown 필요)"""
import csv, html, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import markdown
sys.dont_write_bytecode = True
R = Path(__file__).parent
sys.path.insert(0, str(R / "content"))
from quiz import QUIZ1, QUIZ2
sys.path.insert(0, str(R / "labs"))
from ask import questions, run as ask_run
from build_graph import load

G = load()
QS = []
for q in questions():
    cols, rows = ask_run(G, q)
    assert rows, q["id"]
    QS.append({**q, "cols": cols, "rows": rows})

LADDER = ["용어집: 단어와 뜻을 적는다", "분류체계: 상위와 하위를 나눈다", "시소러스: 동의어와 관련어를 잇는다 (SKOS)",
          "가벼운 온톨로지: 클래스, 관계, 속성 (RDFS)", "형식 온톨로지: 논리 규칙과 자동 추론 (OWL)"]
ROAD = [("지금부터 2주", "이해하고 설명한다", "산출물: 작은 온톨로지, 비교 평가표, 60분 강의"),
        ("3개월까지", "업무 질문 5개를 실제 데이터로 푼다", "산출물: 시범 과제 1건, 일반 RAG와의 비교, 사내 강의 2회"),
        ("1년까지", "여러 시스템이 함께 쓰는 의미 계층을 운영한다", "산출물: 책임자와 변경 절차, 자동 검증, 에이전트 1종 연결"),
        ("3년까지", "한 도메인의 기준을 만드는 사람이 된다", "산출물: 도메인 온톨로지, 외부 발표나 공개 표준 기여")]

def execute(f):
    return subprocess.run([sys.executable, f], cwd=R / "labs", capture_output=True, text=True, check=True,
                          env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}).stdout.strip()

LABS = [p.name for p in sorted((R / "labs").glob("lab*.py"))] + ["verify.py"]
with ThreadPoolExecutor(4) as pool:              # 실습은 서로 독립이므로 네 개씩 함께 돌린다
    OUT = dict(zip(LABS, pool.map(execute, LABS)))

def run(f):
    return f'<div class="box run"><span>{f} 출력</span><pre>{html.escape(OUT[f])}</pre></div>'

def code(f):
    return (f'<details><summary>전체 코드: {f}</summary><div class="box"><button class="cp">복사</button>'
            f'<pre><code>{html.escape((R / "labs" / f).read_text().strip())}</code></pre></div></details>')

def bars():
    s = "<p><b>정답 재현율과 문항당 근거 수</b></p>"
    for n, a, k in re.findall(r"([가-힣]+): 정답 재현율 (\d+)% \| 평균 근거 (\d+)개", OUT["lab07_compare.py"]):
        s += f'<div class="bar"><b>{n}</b><div><i style="width:{a}%"></i></div><span>{a}%, 근거 {k}개</span></div>'
    return s

def table(qid):
    q = next(x for x in QS if x["id"] == qid)
    row = lambda t, r: "<tr>" + "".join(f"<{t}>{html.escape(c)}</{t}>" for c in r) + "</tr>"
    return (f'<p><b>{q["title"]}</b> ({qid})</p><div class="t"><table class="stack"><thead>{row("th", q["cols"])}</thead>'
            f'<tbody>{"".join(row("td", r) for r in q["rows"])}</tbody></table></div>')

def directory():
    """공개 층 자료를 찾아보기 표로 만든다. ID는 사람이 읽는 이름으로 바꾼다."""
    read = lambda n: list(csv.DictReader(open(R / f"labs/data/public/{n}.csv", encoding="utf-8")))
    name = {r["id"]: r["label"] for n in ("companies", "families", "segments", "materials", "equipment", "processes") for r in read(n)}
    src = {r["id"]: r for r in read("sources")}
    N = lambda v: ", ".join(name.get(x, x) for x in v.split(";") if x)
    S = lambda r: f'{src[r["source"]]["grade"]} {src[r["source"]]["label"]}'
    span = lambda r: "" if not r["valueLow"] else (r["valueLow"] if r["valueLow"] == r["valueHigh"] else f'{r["valueLow"]}~{r["valueHigh"]}') + " " + r["unit"]
    return [
        ["실제 기업", ["기업", "영문명", "국가", "세그먼트", "공급하는 소재와 장비"],
         [[r["label"], r["nameEn"], r["country"], N(r["inSegment"]), N(r["offersMaterial"] + ";" + r["offersEquipment"])] for r in read("companies")]],
        ["팹", ["팹", "운영사", "국가", "생산", "월 용량(천 장)", "상태와 내용", "출처"],
         [[r["label"], N(r["operatedBy"]), r["country"], N(r["produces"]), " ".join(filter(None, [r["capacityKwpm"], r["capacityBasis"] and f'({r["capacityBasis"]})'])),
           ". ".join(filter(None, [r["fabStatus"], r["fabNote"]])), S(r)] for r in read("fabs")]],
        ["공정과 소재", ["공정", "구간", "하는 일", "소재", "장비"],
         [[r["label"], r["stage"], r["processNote"], N(r["usesMaterial"]), N(r["usesEquipment"])] for r in read("processes")]],
        ["시중 제품", ["제품", "제조사", "제품군", "용량", "핀 속도(Gbps)", "대역폭(GB/s)", "상태와 내용", "출처"],
         [[r["label"], N(r["madeBy"]), N(r["ofFamily"]), r["capacityGB"] and f'{float(r["capacityGB"]):,.0f}GB', r["pinSpeedGbps"], r["bandwidthGBs"],
           ". ".join(filter(None, [r["productStatus"], r["productNote"]])), S(r)] for r in read("vendor_products")]],
        ["시장 사실", ["사실", "지표", "값", "기간", "출처"], [[r["label"], r["metric"], span(r), r["period"], S(r)] for r in read("facts")]],
        ["출처", ["등급", "출처", "발행", "시점", "주소"], [[r["grade"], r["label"], r["publisher"], r["published"], r["url"]] for r in src.values()]],
    ]

quiz = lambda q: "".join(f"<details><summary>{a}</summary><p>{b}</p></details>" for a, b in q)
FIX = {"ladder": lambda: '<div class="lad">' + "".join(f'<div style="width:{52 + 12 * i}%">{x}</div>' for i, x in enumerate(LADDER)) + "</div>",
       "quiz1": lambda: quiz(QUIZ1), "quiz2": lambda: quiz(QUIZ2), "bars": bars,
       "road": lambda: '<div class="road">' + "".join(f"<div><b>{a}</b><p>{b}</p><p>{c}</p></div>" for a, b, c in ROAD) + "</div>"}

def md(t):
    h = markdown.markdown(t, extensions=["tables", "fenced_code", "sane_lists"])
    h = h.replace("<table>", '<div class="t"><table class="stack">').replace("</table>", "</table></div>")
    def sub(m):
        k, _, a = m[1].partition(":")
        return {"run": run, "code": code, "q": table}[k](a) if a else FIX[k]()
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
nav = ['<a href="#case">예제</a>', '<a href="#plan">일정</a>', '<a href="#questions">내 질문</a>'] + nav + ['<a href="#blueprint">청사진</a>']
out = (R / "template.html").read_text()
for k, v in {"NAV": "".join(nav), "PLAN": "".join(p + "</div>" for p in plan), "DAYS": "".join(days),
             "BLUEPRINT": md((R / "content/blueprint.md").read_text()),
             "DATA": json.dumps({"q": QS, "d": directory()}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")}.items():
    out = out.replace("{{" + k + "}}", v)
left = re.findall(r"\{\{(?:[A-Z]+|(?:run|code|q):.+?|bars|quiz\d|ladder|road)\}\}", out)
assert not left, left
(R / "index.html").write_text(out)
print("days", len(days), "bytes", len(out.encode()))
