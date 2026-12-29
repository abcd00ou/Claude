"""실습 8. 공급 배분(S&OP) 초안. 규칙: ① 계약 최소물량을 먼저 채운다 ② 남은 물량은 거래처 등급 가중치로 나눈다."""
from rdflib import RDFS
from build_graph import MB, load

WEIGHT = {"전략": 3, "주요": 2, "일반": 1}

def allocate(g, sku, quarter):
    num = lambda s, p: float(g.value(s, p) or 0)
    supply = sum(num(p, MB.supplyK) for p in g.subjects(MB.forSku, sku) if (p, MB.inQuarter, quarter) in g and (p, MB.supplyK, None) in g)
    stock = sum(num(i, MB.quantityK) for i in g.subjects(MB.forSku, sku) if str(g.value(i, MB.stockStage)) == "완제품")
    rows = {}
    for f in g.subjects(MB.forSku, sku):
        if (f, MB.judgedK, None) in g and (f, MB.inQuarter, quarter) in g:
            rows[g.value(f, MB.fromAccount)] = dict(need=num(f, MB.judgedK), floor=0.0, got=0.0)
    for c in g.subjects(MB.forSku, sku):
        a = g.value(c, MB.buyer)
        if a in rows:
            rows[a]["floor"] += num(c, MB.quarterlyMinK)
    left = supply + stock
    for r in rows.values():                                   # ① 계약분
        r["got"] = min(r["floor"], left)
        left -= r["got"]
    while left > 1e-6:                                        # ② 가중 배분. 다 채운 고객이 나오면 남은 고객끼리 다시 나눈다
        open_ = {a: r for a, r in rows.items() if r["need"] - r["got"] > 1e-6}
        if not open_:
            break
        w = {a: WEIGHT[str(g.value(a, MB.tier))] * (r["need"] - r["got"]) for a, r in open_.items()}
        total, pool = sum(w.values()), left
        for a, r in open_.items():
            add = min(pool * w[a] / total, r["need"] - r["got"])
            r["got"] += add
            left -= add
    return supply, stock, left, rows

def report(g, sku, quarter):
    supply, stock, left, rows = allocate(g, sku, quarter)
    need = sum(r["need"] for r in rows.values())
    print(f"{g.value(sku, RDFS.label)} {g.value(quarter, RDFS.label)}: 공급 {supply:,.0f} + 재고 {stock:,.0f} = {supply + stock:,.0f}, 판단 수요 {need:,.0f} (천 개)")
    for a, r in sorted(rows.items(), key=lambda x: (-round(x[1]["need"]), str(g.value(x[0], RDFS.label)))):
        print(f"  {g.value(a, RDFS.label)} [{g.value(a, MB.tier)}] 수요 {r['need']:,.0f} | 계약 {r['floor']:,.0f} | 배분 {r['got']:,.0f} | 충족 {r['got'] / r['need']:.0%}")
    print(f"  남는 물량 {abs(left):,.0f}")

if __name__ == "__main__":
    g = load()
    report(g, MB.SK_H4_36, MB.Q_1Q27)
    report(g, MB.SK_RD_64, MB.Q_1Q27)
