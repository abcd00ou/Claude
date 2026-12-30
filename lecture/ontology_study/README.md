# 온톨로지 2주 강의안: 메모리 영업과 마케팅 예제

- `index.html`: 완성된 강의안
- `content/`: 강의안 원문(Markdown)
- `labs/data/public/`: 공개 층. 실제 기업, 팹, 제품, 시장 사실과 출처(등급 A~D)
- `labs/data/sim/`: 가상 층. 가온메모리의 거래처, 계약, 수요예측, 재고, 견적, 출장. `gen_sim.py`가 만든 지어낸 값
- `labs/schema/`: 클래스와 관계 정의. `build_graph.py`가 CSV를 RDF로 바꾼다
- `labs/questions.rq`: 업무 질문 32개. `python ask.py`로 실행, `python verify.py`로 검산
- `labs/lab01`~`lab10`: 실습. `pip install -r labs/requirements.txt` 후 실행
- `app_template.html`, `content/app_lessons.py`, `build_app.py`: 폰 학습 앱 `app.html`의 화면, 카드, 빌드(본문을 더해 모두 180장)
- `content/app_more.py`, `content/figs.js`: 학습 앱 수업의 핵심, 자세한 설명, 정리와 단계별 그림
- `content/book.js`, `book_template.html`, `build_book.py`: 처음 배우는 사람을 위한 그림 해설 `book.html`의 내용, 화면, 빌드(14장, 선택 연습 9개)
- `QNA.md`: 페이지에 적은 질문을 읽고 답하는 절차
- `build.py`: 실습을 실제로 실행해 결과를 넣고 `index.html`을 만든다 (`pip install markdown` 필요)

실제 기업에 가상 거래를 붙이지 않는다. 이 규칙은 `labs/shapes.ttl`이 검사한다.
