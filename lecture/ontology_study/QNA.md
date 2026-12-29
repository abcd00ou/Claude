# 질문 처리 절차

강의안 페이지의 "내 질문"은 아티팩트 저장소의 `questions` 컬렉션에 한 건씩 저장된다.
아티팩트: https://claude.ai/artifact/4voTorcszxacVAHCK23t6n

| 필드 | 뜻 |
|---|---|
| `at`, `anchor`, `quote` | 질문한 위치와 고른 문장 |
| `text` | 질문 |
| `parent` | 더 묻기로 이어진 앞 질문의 id |
| `status` | `open` 답변 대기, `answered` 답변 도착, `done` 이해함 |
| `answer` | 답변. 줄바꿈과 https 주소만 살아나는 일반 텍스트 |

**"질문 답해줘"라는 요청을 받으면**

1. `status`가 `open`인 문서를 모두 읽는다. `parent`가 있으면 앞 질문과 답도 읽는다.
2. `content/`의 해당 일차와 `labs/`를 확인하고 답한다. 수치는 실제로 실행하거나 출처와 등급을 밝힌다. 모르는 것은 모른다고 쓴다.
3. 문서 버전을 지정해 `answer`, `answeredAt`(밀리초), `status: "answered"`만 병합한다. 질문 원문은 고치지 않는다.
4. 대화창에는 질문별 한 줄 요약과, 본문을 고치는 편이 나은 곳을 적는다. 본문 수정은 확인을 받은 뒤에 한다.
