"""실습 5. 같은 질문을 속성 그래프(Cypher)로. 같은 CSV를 임베디드 DB Kuzu에 넣는다."""
import tempfile
import kuzu
from build_graph import R, read

con = kuzu.Connection(kuzu.Database(tempfile.mkdtemp() + "/mem.db"))
for q in ["CREATE NODE TABLE Thing(id STRING PRIMARY KEY, name STRING, kind STRING)",
          "CREATE REL TABLE USES_MATERIAL(FROM Thing TO Thing)",
          "CREATE REL TABLE REQUIRES(FROM Thing TO Thing)",
          "CREATE REL TABLE MADE_ON(FROM Thing TO Thing)",
          # 계약을 노드가 아니라 선으로 두고, 선에 수량과 종류를 붙인다
          "CREATE REL TABLE COMMITS(FROM Thing TO Thing, kind STRING, minK DOUBLE, notice STRING)"]:
    con.execute(q)

def node(path, kind):
    for r in read(R / path):
        con.execute("CREATE (:Thing {id:$i, name:$n, kind:$k})", {"i": r["id"], "n": r["label"], "k": kind})

def rel(name, a, b, **p):
    props = "{" + ", ".join(f"{k}:${k}" for k in p) + "}" if p else ""
    con.execute(f"MATCH (a:Thing {{id:$a}}), (b:Thing {{id:$b}}) CREATE (a)-[:{name} {props}]->(b)", {"a": a, "b": b, **p})

for path, kind in [("data/public/materials.csv", "소재"), ("data/public/processes.csv", "공정"), ("data/public/nodes.csv", "공정세대"),
                   ("data/sim/skus.csv", "품목"), ("data/sim/accounts.csv", "거래처")]:
    node(path, kind)
for r in read(R / "data/public/processes.csv"):
    for m in filter(None, r["usesMaterial"].split(";")):
        rel("USES_MATERIAL", r["id"], m)
for r in read(R / "data/public/nodes.csv"):
    for p in r["requiresProcess"].split(";"):
        rel("REQUIRES", r["id"], p)
for r in read(R / "data/sim/skus.csv"):
    rel("MADE_ON", r["id"], r["madeOn"])
for f, kind in [("contracts_lta", "장기계약"), ("contracts_quarterly", "분기계약"), ("contracts_spot", "현물")]:
    for r in read(R / f"data/sim/{f}.csv"):
        rel("COMMITS", r["buyer"], r["forSku"], kind=kind, minK=float(r["quarterlyMinK"]), notice=r["noticeDate"])

def show(title, cypher):
    print(title)
    r = con.execute(cypher)
    while r.has_next():
        print("  " + " | ".join(str(round(x, 1) if isinstance(x, float) else x) for x in r.get_next()))

# count(DISTINCT ...)와 sum을 함께 쓰면 이 버전의 Kuzu에서 합계가 비므로 DISTINCT를 뺐다. 경로가 하나뿐이라 값은 같다
show("EUV 감광액이 끊길 때 흔들리는 장기계약 (실습 2의 Q05와 같은 질문)", """
MATCH (m:Thing {name:'EUV 감광액'})<-[:USES_MATERIAL]-(:Thing)<-[:REQUIRES]-(:Thing)<-[:MADE_ON]-(s:Thing)<-[c:COMMITS {kind:'장기계약'}]-(a:Thing)
RETURN s.name, count(a.name) AS n, sum(c.minK) ORDER BY n DESC, s.name""")
show("\n상반기에 갱신 통보 기한이 오는 장기계약 (Q15와 같은 질문)", """
MATCH (a:Thing)-[c:COMMITS {kind:'장기계약'}]->(s:Thing) WHERE c.notice <= '2027-06-30'
RETURN a.name, s.name, c.notice ORDER BY c.notice, a.name""")
