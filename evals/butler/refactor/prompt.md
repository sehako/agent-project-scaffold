---
tags: [butler]
runs: 3
model: sonnet
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill]
---

/stupid-rabbit:butler `backend/order.py`의 `order_total`과 `refund_total`에 같은 품목 검증 코드가 중복되어 있습니다. 외부 동작은 그대로 두고 검증 코드만 함수 하나로 추출해 주세요. 스펙 변경은 필요 없습니다.
