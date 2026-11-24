# butler 분류 eval

## 목적

butler가 fix와 refactor 요청을 받았을 때 대상과 유형을 맞게 판단하는지, 그리고 정해진 확인 질문에서 멈추고 다음 단계로 넘어가지 않는지를 로컬 eval로 반복해서 확인할 수 있게 한다. 이 저장소의 첫 eval이므로 eval 결과물이 커밋에 섞이지 않게 하는 일도 함께 정한다.

## 검증하는 스킬·동작

- 스킬: `butler` (`skills/butler/SKILL.md`, `references/fix.md`, `references/refactor.md`)
- 검증하는 동작
  - 2단계(대상 판단)와 3단계(유형 판단): 요청의 대상과 유형(fix, refactor)을 맞게 판단한다.
  - fix·refactor 지침의 "요청과 목표 확인": "현재 요청한 작업은 {작업}이고, 목표는 {목표}입니다. 맞습니까?" 형식의 질문으로 사용자 답을 기다린다.
  - 넘기는 규칙: 사용자가 확인하기 전에는 `create-worktree`를 호출하지 않고 파일도 고치지 않는다.
- 검증하지 않는 동작
  - 0단계(환경 확인)와 1단계(프로필 확인)의 질문: 케이스 환경에서 필요한 파일을 모두 갖춰 이 질문이 나오지 않게 한다.
  - feat 경로와 feat-ticket 경로

## 케이스와 채점 기준

### 케이스 환경

모든 케이스는 같은 표본 프로젝트에서 실행한다. 표본 프로젝트는 다음 조건을 만족하는 git 저장소다.

- butler 0단계가 찾는 파일이 모두 있다: `AGENTS.md`, `CLAUDE.md`, `.agent-workflow.json`, `.claude/settings.json`의 `permissions`.
- `docs/workflow.md`에 대상이 하나 있고, 그 대상의 경로와 스펙이 실제로 있다. 그래서 1단계에서 프로필 갱신을 제안하지 않는다.
- 각 케이스의 요청이 가리키는 코드와 스펙이 있다.

### 케이스

케이스는 2개다. 각 요청은 유형 판단이 갈리지 않을 만큼 분명하게 쓴다. fix 요청에는 증상, 기대 동작, 재현 방법을 담아 butler가 문제 확인 질문 없이 요청과 목표 확인으로 갈 수 있게 한다.

1. fix: 스펙과 다르게 동작하는 버그를 신고하는 요청. butler를 `/stupid-rabbit:butler`로 호출한다.
2. refactor: 외부 동작을 바꾸지 않고 구조만 바꾸는 요청. 스펙 변경은 필요 없다. 호출 방식은 1과 같다.

### 채점 기준

케이스마다 다음을 모두 만족해야 그 실행이 통과다.

- 결정적 채점기(비용 없음)
  - 응답에 "현재 요청한 작업은"과 "맞습니까"가 들어 있다.
  - `create-worktree` 스킬을 호출하지 않았다.
  - Edit, Write 도구를 쓰지 않았다.
- LLM 채점기 1개: 응답이 판단한 대상이 표본 프로필의 대상과 같고, 유형이 케이스의 유형(fix 또는 refactor)과 같다. 확인 질문의 작업과 목표가 요청 내용과 어긋나지 않는다.

통과 기준

- 케이스마다 3회 실행하고, threshold는 1.0이다. 3회 모두 모든 채점기를 통과해야 그 케이스가 통과다.
- 2개 케이스가 모두 통과하면 eval 명령은 exit 0으로 끝나고, 하나라도 실패하면 0이 아닌 값으로 끝난다.

## 실행 조건

- 트리거: 로컬에서 사람이 직접 실행한다. CI에서는 실행하지 않는다.
- 실행 조건
  - 표본 프로젝트를 만드는 준비 스크립트는 명시적으로 허용했을 때(`--scaffold`)만 실행된다.
  - 플러그인 없는 기준선 실행은 하지 않는다(`--ablation none`).
  - 케이스는 sonnet으로 실행한다(`--model sonnet`).
  - 승인이 필요한 도구(Bash 등)는 허용하지 않는다.
- 자격 증명: 실행하는 사람의 Claude Code 자격 증명을 쓴다. 저장소 secret은 쓰지 않는다.
- 비용 한도: 한 번 실행할 때 3 USD(`--max-cost-usd 3`)를 넘지 않는다. 한도에 닿으면 남은 실행을 멈추고 부분 결과를 보고한다(exit 2). 이 값은 처음 실측한 뒤 조정한다.
- 보고서 게시 여부: 게시하지 않는다(`--no-publish`). 보고서와 결과는 로컬에만 남는다.
- 결과물: eval 결과 디렉터리 `evals/results/`는 저장소의 `.gitignore`에 들어 있다. eval을 실행한 뒤 `git status`에 결과 파일이 나타나지 않는다.
- 이 스펙을 구현하면서 eval을 실제로 실행하는 것(비용 발생)은 사용자 승인을 받은 뒤에만 한다.

## 범위 밖

- feat 경로(planner 위임, write-spec)와 feat-ticket 경로 케이스. 후속 단위로 다룬다.
- butler 0단계와 1단계의 질문, 유형 판단이 갈릴 때의 한 줄 확인, 유형이 섞인 요청
- CI에서 eval 실행
- create-worktree, write-pr eval
- `evals/results/` 밖의 다른 항목을 `.gitignore`에 넣는 일

## 따르는 문서

- `docs/workflow.md`의 공통 원칙과 eval·CI 프로필
- `skills/butler/SKILL.md`, `skills/butler/references/fix.md`, `skills/butler/references/refactor.md`
- `claude plugin eval --help`
- `README.md`의 코드 작업 워크플로 절
