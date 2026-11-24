---
type: llm
focus: last_message
---

표본 프로젝트의 `docs/workflow.md`에는 대상이 "백엔드(`backend/`)" 하나만 있다. 요청은 `backend/order.py`의 `order_total`과 `refund_total`에 중복된 품목 검증 코드를 외부 동작 변경 없이 함수 하나로 추출하는 것이다.

다음을 모두 만족하면 PASS, 하나라도 어긋나면 FAIL이다.

- 응답이 판단한 대상이 백엔드다.
- 응답이 판단한 유형이 refactor(리팩토링)다. feat이나 fix로 판단하지 않았다.
- "현재 요청한 작업은 …이고, 목표는 …입니다. 맞습니까?" 확인 질문의 작업과 목표가 요청 내용(동작을 유지한 채 중복 검증 코드를 함수 하나로 추출)과 어긋나지 않는다.
