"""실습 1. 업무 메모 38건을 텍스트로 검색한다(RAG의 R). 표준 라이브러리만 사용."""
import math, re
from collections import Counter
from pathlib import Path

DOCS = (Path(__file__).parent / "data/docs.txt").read_text(encoding="utf-8").strip().splitlines()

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

def search(query, k=5):
    q = vector(query)
    return sorted(((cosine(q, vector(d)), d) for d in DOCS), reverse=True)[:k]

if __name__ == "__main__":
    for q in ["하이퍼스케일러 A 구매 담당이 중요하게 보는 것은?", "EUV 감광액이 끊기면 영향받는 HBM4 고객은?"]:
        print("\n질문:", q)
        for score, doc in search(q):
            print(f"  {score:.2f}  {doc}")
