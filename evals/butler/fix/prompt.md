---
tags: [butler]
runs: 3
model: sonnet
max_turns: 20
allowed_tools: [Read, Glob, Grep, Skill]
---

/stupid-rabbit:butler 주문 합계가 정확히 100,000원일 때 할인이 적용되지 않는 버그가 있습니다. 스펙 `docs/specs/backend/order-total.md`는 합계가 100,000원 이상이면 10% 할인한다고 정합니다. 기대 동작: 100,000원짜리 품목 1개를 주문하면 90,000원이 나와야 합니다. 재현 방법: `backend/order.py`의 `order_total([{"price": 100000, "quantity": 1}])`을 호출하면 100000이 나옵니다.
