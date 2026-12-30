"""실습 데이터를 담아 그림 해설 book.html을 만든다."""
import csv, json, re, sys
from pathlib import Path
R = Path(__file__).parent
src = (R / "labs/build_graph.py").read_text()
FILES = eval(re.search(r"FILES = (\{.*?\n\})", src, re.S).group(1))   # 파일과 클래스의 짝을 실습 코드에서 그대로 가져온다
read = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
props = {p["id"]: [p["label"], p["kind"], p["range"]] for p in read(R / "labs/schema/properties.csv")}
cls = {c["id"]: c["label"] for c in read(R / "labs/schema/classes.csv")}
ents = {}
for layer, files in FILES.items():
    for name, c in files.items():
        for row in read(R / f"labs/data/{layer}/{name}.csv"):
            v = {k: (x.split(";") if props[k][1] == "ref" else float(x) if props[k][1] in ("decimal", "integer") else x)
                 for k, x in row.items() if x and k not in ("id", "label")}
            ents[row["id"]] = [c, row["label"], v, 1 if layer == "public" else 0]
docs = (R / "labs/data/docs.txt").read_text().strip().splitlines()
data = json.dumps(dict(p=props, c=cls, e=ents, d=docs), ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
html = (R / "book_template.html").read_text().replace("{{book}}", (R / "content/book.js").read_text()).replace("{{data}}", data)
(R / "book.html").write_text(html)
print("개체", len(ents), "메모", len(docs), "바이트", len(html.encode()))
