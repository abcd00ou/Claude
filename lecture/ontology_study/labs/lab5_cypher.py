"""실습 5. 같은 질문을 속성 그래프(Cypher)로. 임베디드 DB Kuzu를 쓴다."""
import tempfile, kuzu

con = kuzu.Connection(kuzu.Database(tempfile.mkdtemp() + "/scm.db"))
for q in [
    "CREATE NODE TABLE Company(name STRING PRIMARY KEY, role STRING)",
    "CREATE NODE TABLE Item(name STRING PRIMARY KEY, leadTimeDays INT64)",
    "CREATE REL TABLE SUPPLIES(FROM Company TO Item, since INT64)",   # 관계 자체에 속성
    "CREATE REL TABLE PART_OF(FROM Item TO Item)",
    "CREATE REL TABLE BUYS(FROM Company TO Item)",
    """CREATE (h:Company {name:'한빛소재', role:'공급사'}), (n:Company {name:'노바클라우드', role:'고객사'}),
              (o:Company {name:'오리온서버', role:'고객사'}), (p:Company {name:'파인모바일', role:'고객사'}),
              (f:Item {name:'절연필름', leadTimeDays:45}), (s:Item {name:'패키지기판', leadTimeDays:90}),
              (x:Item {name:'메모리X'}), (y:Item {name:'메모리Y'}), (z:Item {name:'메모리Z'}),
              (h)-[:SUPPLIES {since:2021}]->(f), (f)-[:PART_OF]->(s),
              (s)-[:PART_OF]->(x), (s)-[:PART_OF]->(y),
              (n)-[:BUYS]->(x), (o)-[:BUYS]->(y), (p)-[:BUYS]->(z)""",
]:
    con.execute(q)

r = con.execute("""
MATCH (:Company {name:'한빛소재'})-[:SUPPLIES]->(:Item)-[:PART_OF*1..5]->(p:Item)<-[:BUYS]-(c:Company)
RETURN c.name, p.name ORDER BY c.name""")
while r.has_next():
    print("영향 고객:", *r.get_next())
