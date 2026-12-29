"""실습 6. 개체 해소: 문서마다 다르게 적힌 기업명을 하나의 ID로 모은다. 확신이 없으면 사람에게 넘긴다."""
import re
from difflib import SequenceMatcher
from build_graph import R, read

COMPANIES = read(R / "data/public/companies.csv")
ALIAS = {"하이닉스": "SK_hynix", "aws": "Amazon", "구글": "Google", "알파벳": "Google", "tsmc": "TSMC", "ms": "Microsoft", "도요타": "Toyota"}

def norm(s):
    s = re.sub(r"\(주\)|㈜|주식회사|inc\.?|corp\.?|co\.,? ?ltd\.?|corporation|technology", "", s.lower())
    return re.sub(r"[\W_]", "", s)

NAMES = {}
for c in COMPANIES:
    for n in (c["label"], c["nameEn"]):
        NAMES.setdefault(norm(n), set()).add(c["id"])

def resolve(text):
    n = norm(text)
    if n in NAMES and len(NAMES[n]) == 1:
        return "확정", list(NAMES[n]), "이름 일치"
    if n in ALIAS:
        return "확정", [ALIAS[n]], "별칭표"
    part = sorted({i for k, ids in NAMES.items() if n and k.startswith(n) for i in ids})
    if len(part) > 1:
        return "사람 확인", part, "후보 여러 곳"
    score, best = max((SequenceMatcher(None, n, k).ratio(), sorted(ids)[0]) for k, ids in NAMES.items())
    if part or score >= .75:
        return "사람 확인", part or [best], f"비슷한 이름({score:.2f})"
    return "미등록", [], f"가장 비슷한 이름도 {score:.2f}"

if __name__ == "__main__":
    for t in ["SK hynix Inc.", "㈜한미반도체", "하이닉스", "AWS", "구글", "삼성", "마이크론테크놀로지", "Nvidia Corp.", "현대", "제이에스알", "한빛물산"]:
        status, ids, why = resolve(t)
        print(f"{t:<14} {status:<6} {', '.join(ids) or '-'}  [{why}]")
