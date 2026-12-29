"""SPARQL 결과를 SPARQL 없이 CSV만으로 다시 계산해 맞춰 본다. 하나라도 다르면 멈춘다."""
from collections import defaultdict
from ask import questions, run
from build_graph import R, load, read

S = lambda n: read(R / f"data/sim/{n}.csv")
P = lambda n: read(R / f"data/public/{n}.csv")
g = load()
ans = {q["id"]: run(g, q)[1] for q in questions()}
sku = {r["id"]: r for r in S("skus")}
acc = {r["id"]: r for r in S("accounts")}
name = lambda i: (sku.get(i) or acc[i])["label"]

def same(q, mine, theirs):
    assert mine == theirs, (q, mine, theirs)
    print(f"{q} 일치 ({len(mine)}건)")

steps = {p["id"] for p in P("processes") if "M_EUVPR" in p["usesMaterial"].split(";")}
nodes = {n["id"] for n in P("nodes") if steps & set(n["requiresProcess"].split(";"))}
hit = defaultdict(set)
for c in S("contracts_lta"):
    if sku[c["forSku"]]["madeOn"] in nodes:
        hit[name(c["forSku"])].add(name(c["buyer"]))
same("Q05", dict(hit), {r[0]: set(r[2].split(", ")) for r in ans["Q05"]})

def balance(quarter):
    d, s = defaultdict(float), {}
    for f in S("forecasts"):
        if f["inQuarter"] == quarter:
            d[f["forSku"]] += float(f["judgedK"])
    for p in S("supply_plan"):
        if p["inQuarter"] == quarter:
            s[p["forSku"]] = float(p["supplyK"])
    return {k: (d[k], s[k]) for k in s}
same("Q09", {name(k) for k, (d, s) in balance("Q_1Q27").items() if d > s * 1.005}, {r[0] for r in ans["Q09"]})
same("Q10", {name(k) for k, (d, s) in balance("Q_4Q27").items() if s > d * 1.005}, {r[0] for r in ans["Q10"]})
same("Q04", {m["ofMaterial"] for m in S("material_stock") if int(m["onHandDays"]) < int(m["safetyDays"])},
     {next(x["id"] for x in P("materials") if x["label"] == r[0]) for r in ans["Q04"]})
same("Q15", {c["label"] for c in S("contracts_lta") if c["noticeDate"] <= "2027-06-30"}, {r[0] for r in ans["Q15"]})

rules = sorted((float(r["maxDiscountPct"]), r["approver"]) for r in S("approval_rules"))
def approver(q):
    off = round(100 * (1 - float(q["quotedPrice"]) / float(sku[q["forSku"]]["listPrice"])), 1)
    return next((w for m, w in rules if off <= m), "규칙 없음: 제출 불가")
same("Q16", {q["label"]: approver(q) for q in S("quotes")}, {r[0]: r[2] for r in ans["Q16"]})
floor = {(c["buyer"], c["forSku"]): c["floorPrice"] for f in ("contracts_lta", "contracts_quarterly") for c in S(f)}
same("Q17", {q["label"] for q in S("quotes") if (q["fromAccount"], q["forSku"]) in floor and float(q["quotedPrice"]) < float(floor[q["fromAccount"], q["forSku"]])},
     {r[0] for r in ans["Q17"]})
rev = defaultdict(float)
for c in S("contracts_lta"):
    rev[name(c["buyer"])] += float(c["quarterlyMinK"]) * float(c["floorPrice"]) / 1000
same("Q19", {k: f"{round(v):,}" for k, v in rev.items()}, {r[0]: r[2] for r in ans["Q19"]})
late = {(c["label"], t["label"]) for c in S("claims") for t in S("trips") if c["severity"] == "높음" and c["claimStatus"] != "종결"
        and c["fromAccount"] in t["visits"].split(";") and t["startDate"] > c["dueDate"]}
same("Q21", late, {(r[1], r[3]) for r in ans["Q21"]})
same("Q28", {c["label"] for c in P("companies") if len(c["inSegment"].split(";")) >= 3}, {r[0] for r in ans["Q28"]})
print("비어 있는 질문:", [k for k, v in ans.items() if not v] or "없음")
