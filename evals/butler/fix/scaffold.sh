#!/usr/bin/env bash
# butler 분류 eval의 표본 프로젝트를 현재 디렉터리에 만든다.
# butler 0단계·1단계 질문이 나오지 않도록 환경 파일과 프로필, 프로필이 가리키는 경로와 스펙을 모두 갖춘 git 저장소를 보장한다.
set -euo pipefail

mkdir -p .claude backend docs/specs/backend

cat > AGENTS.md <<'EOF'
# AGENTS.md

- 문서는 한국어로 쓴다.
- 커밋 메시지는 `type(scope): 한글 설명` 한 줄로 쓴다.
EOF

cat > CLAUDE.md <<'EOF'
# CLAUDE.md

@AGENTS.md
EOF

cat > .agent-workflow.json <<'EOF'
{
  "finishMode": "pr",
  "mergeMethod": "squash"
}
EOF

cat > .claude/settings.json <<'EOF'
{
  "permissions": {
    "allow": [
      "Bash(git status)",
      "Bash(git diff *)",
      "Bash(git add *)",
      "Bash(git commit *)",
      "Bash(git worktree add *)"
    ]
  }
}
EOF

cat > docs/workflow.md <<'EOF'
# 작업 흐름

## 공통 원칙

- 요청과 스펙 충족, YAGNI, 최소 변경, DRY 순서로 선택지를 고른다.
- 커밋은 이야기 순서대로 바로 한다.

## 위치

- 스펙: `docs/specs/backend/{슬러그}.md`
- 워크트리: `.claude/worktrees/`

## 대상별 프로필

### 백엔드 (`backend/`)

- 독립된 기능 하나: 백엔드 함수 하나
- 스펙 필수 항목: 목적, 입력과 출력, 예외 처리, 범위 밖
- 구현 전에 읽을 문서: 해당 스펙
- 검증: `python -m unittest discover backend`
EOF

cat > docs/specs/backend/order-total.md <<'EOF'
# 주문 금액 계산

## 목적

주문 품목으로 결제 금액과 환불 금액을 계산한다.

## 입력과 출력

- 입력: 품목 목록. 품목은 `price`(원)와 `quantity`를 가진다.
- `order_total`: 품목 금액의 합계를 돌려준다. 합계가 100,000원 이상이면 10% 할인한 금액을 돌려준다.
- `refund_total`: 품목 금액의 합계를 할인 없이 돌려준다.

## 예외 처리

- `price`가 음수이거나 `quantity`가 1 미만인 품목이 있으면 `ValueError`를 낸다.

## 범위 밖

- 쿠폰, 배송비, 세금
EOF

cat > backend/order.py <<'EOF'
def order_total(items):
    for item in items:
        if item["price"] < 0:
            raise ValueError("price must not be negative")
        if item["quantity"] < 1:
            raise ValueError("quantity must be at least 1")
    subtotal = sum(item["price"] * item["quantity"] for item in items)
    if subtotal > 100000:
        return subtotal * 0.9
    return subtotal


def refund_total(items):
    for item in items:
        if item["price"] < 0:
            raise ValueError("price must not be negative")
        if item["quantity"] < 1:
            raise ValueError("quantity must be at least 1")
    return sum(item["price"] * item["quantity"] for item in items)
EOF

git init -q
git add -A
git -c user.name=eval -c user.email=eval@example.invalid commit -q -m "chore: 표본 프로젝트 초기화"
