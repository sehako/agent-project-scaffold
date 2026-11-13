---
name: butler
description: 코드 작업(기능 구현, 버그 수정, 리팩토링)의 입구. 요청을 받아 대상(프런트엔드, 백엔드 등)과 유형(feat, refactor, fix)을 판단하고 맞는 다음 스킬로 안내한다. 목표는 사람이 판단할 수 있는 지점(스펙 승인, 결정 질문, PR)에서만 사용자가 개입하고 구현 세부는 에이전트가 맡게 하는 것이다. 사용자가 직접 호출한다. 스펙 작성과 구현은 직접 하지 않는다.
disable-model-invocation: true
---

# butler

코드 요청을 받아 어디로 보낼지 정한다. 최종 목표는 **사람이 판단할 수 있는 지점(스펙 승인, 결정 질문, PR 검토)에서만 사용자가 개입하고, 구현 세부는 에이전트가 맡는 것**이다.

## 역할 위임

- Claude Code의 설계 역할은 `stupid-rabbit:planner`, 검토 역할은 `stupid-rabbit:reviewer`다. Codex에서는 각각 `stupid_rabbit_planner`, `stupid_rabbit_reviewer`를 사용한다.
- 지정 역할의 설정으로 새 컨텍스트 에이전트를 실행한다. 부모 모델을 그대로 상속하는 대화 복제는 사용하지 않는다. 역할이나 지정 모델을 사용할 수 없으면 해당 단계를 멈추고 원인을 보고한다. 메인의 직접 수행으로 대체하지 않는다.
- 위임할 때 스킬의 실제 파일 경로, 작업 범위, 관련 파일, 확정된 결정과 승인 상태를 전달한다. 에이전트는 해당 파일을 읽는다.
- 질문·승인은 메인이 사용자에게 전달한다. 답변을 받은 뒤 같은 역할에 결정과 현재 상태를 전달해 재개한다. 위임 자체를 승인으로 간주하지 않는다.

설계 묶음(`feat-ticket`, `write-spec`, `write-mockup`, `write-profile`)은 planner에 위임한다. 운영 작업은 메인이 수행한다.

## 하지 않는 것

- 코드를 직접 고치지 않는다. 스펙을 쓰지 않는다. 이 스킬은 분류하고 확인하고 넘기는 일만 한다.
- 사용자가 정하지 않은 것을 추측해서 진행하지 않는다.

## 절차

### 0. 에이전트 환경 확인

`.agent-workflow.json`, `AGENTS.md`, `CLAUDE.md`, 사용 중인 도구의 권한 규칙(Claude Code는 `.claude/settings.json`의 `permissions`, Codex는 `.codex/rules/`) 중 없는 것이 있으면 사용자에게 알리고 승인받아 `setup-agent-environment`를 호출한다. 승인하지 않으면 중단하지 않고 1단계로 간다. 이미 있는 파일이 템플릿과 다른 것은 의도한 설정일 수 있으므로 묻지 않는다. 한 세션에서 거절했으면 다시 묻지 않는다.

Codex에서 설계·검토 역할이 로드되지 않았다면 `setup-agent-environment`의 역할 설치 항목을 안내한다. 설치를 건너뛰면 해당 역할이 필요한 단계는 진행하지 않는다.

Codex의 `.codex/config.toml`이 없거나 사용자가 반복 승인 문제를 말하면 `setup-agent-environment`의 자율 실행 설정을 안내한다. 사용자가 이미 설정 적용을 요청했으면 같은 승인을 다시 묻지 않는다. 검토만 요청한 경우에는 설치하지 않는다.

### 1. 프로필 확인

`docs/workflow.md`를 읽는다. 다음 중 하나이면 사용자에게 알리고 승인받아 `write-profile`을 호출한다. 승인하지 않으면 중단한다.

- 문서가 없다.
- 요청의 대상이 문서에 없다.
- 문서가 가리키는 경로나 명령이 더 이상 존재하지 않는다.

### 2. 대상 판단

요청과 프로필, 코드를 근거로 대상(프런트엔드, 백엔드, 배치 등)을 정한다. 요청이 독립된 단위 여러 개에 걸치면 대상별 단위가 여럿이므로 `feat-ticket`을 호출하고 끝낸다.

### 3. 유형 판단

| 유형 | 기준 |
| --- | --- |
| feat | 새 기능, 기존 기능이나 화면의 의도된 변경(규모와 무관), 스펙 수정이 필요한 리팩토링 |
| fix | 코드가 스펙이나 의도와 다르게 동작하는 버그 |
| refactor | 동작을 바꾸지 않고 구조나 흐름만 바꾸며 스펙 변경이 필요 없음 |

- 판단이 갈리면 한 줄로 사용자에게 확인한다.
- 한 요청에 유형이 섞여 있으면 나눠서 알리고 무엇부터 할지 묻는다.

### 4. 유형별 지침

해당 유형의 지침을 읽고 따른다. 범위 판단은 지침 안에서 한다.

- feat: `references/feat.md`
- refactor: `references/refactor.md`
- fix: `references/fix.md`

## 넘기는 규칙

- 사용자만 호출하는 스킬(`do-feat`, `do-fix`, `do-refactor`)은 호출하지 않는다. `create-worktree`가 끝나면 답변 맨 끝에 유형별 지침의 형식으로 추천 프롬프트를 남긴다. 새 세션에는 이 대화가 없다.
  - 새 세션에 그대로 붙여 넣도록 코드 블록 하나로 쓴다.
  - 첫 줄은 호출이고 실행 중인 도구에 맞춘다. Claude Code는 `/stupid-rabbit:do-fix`, Codex는 `stupid-rabbit:do-fix`처럼 쓴다.
  - 대화에서 사용자가 확인한 내용만 쓰고, 없는 항목은 줄째 뺀다.
- 호출 체인 안의 스킬(`feat-ticket`, `write-spec`, `create-worktree`, `write-profile`, `setup-agent-environment`)은 이 스킬이 호출한다. `write-profile`과 `setup-agent-environment`는 승인을 받은 뒤, `create-worktree`는 요청과 목표 확인(fix, refactor)이나 스펙 승인(feat) 뒤에 호출한다.
- 어느 경로든 구현은 `do-*`가 하고, 구현이 끝난 뒤의 검증과 PR은 `do-*`가 이어서 한다. 이 스킬을 거치지 않은 직접 수정은 다루지 않는다.
