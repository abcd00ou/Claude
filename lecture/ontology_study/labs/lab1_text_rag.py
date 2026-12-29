"""실습 1. 텍스트 검색(RAG의 R)과 그 한계. 표준 라이브러리만 사용."""
import math, re
from collections import Counter

DOCS = [
    "한빛소재는 절연필름을 공급한다.",
    "다온기판은 패키지기판을 공급한다.",
    "절연필름은 패키지기판의 구성품이다.",
    "패키지기판은 메모리X와 메모리Y의 구성품이다.",
    "노바클라우드는 메모리X를 구매한다.",
    "오리온서버는 메모리Y를 구매한다.",
    "파인모바일은 메모리Z를 구매한다.",
    "한빛소재는 지난달 신입 사원 교육을 진행했다.",
    "한빛소재 공장은 충청 지역에 있다.",
]

def tokens(text):
    """한국어 조사 문제를 피하려고 글자 2개씩 잘라 쓴다(문자 바이그램)."""
    s = re.sub(r"\W", "", text)
    return [s[i:i + 2] for i in range(len(s) - 1)]

DF = Counter(t for d in DOCS for t in set(tokens(d)))

def vector(text):
    return {t: n * math.log((1 + len(DOCS)) / (1 + DF[t])) for t, n in Counter(tokens(text)).items()}

def cosine(a, b):
    dot = sum(w * b.get(t, 0) for t, w in a.items())
    norm = lambda v: math.sqrt(sum(w * w for w in v.values())) or 1
    return dot / (norm(a) * norm(b))

def search(query, k=3):
    q = vector(query)
    return sorted(((cosine(q, vector(d)), d) for d in DOCS), reverse=True)[:k]

if __name__ == "__main__":
    for q in ["절연필름을 공급하는 회사는?", "한빛소재 공장이 멈추면 영향받는 고객사는?"]:
        print("\n질문:", q)
        for score, doc in search(q):
            print(f"  {score:.2f}  {doc}")
