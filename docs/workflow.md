# 작업 흐름

이 문서는 write-profile이 만들고 갱신한다. butler, write-spec, write-mockup, do-feat, do-fix, do-refactor가 읽는다.

## 공통 원칙

### 선택지 판단 순서

여러 선택지가 있으면 아래 순서로 고른다.

1. 요청과 스펙 충족: 절충 대상이 아니다. 충족하지 못하는 안은 제외한다.
2. 원인 해결(do-fix): 증상만 덮는 안은 제외한다.
3. YAGNI: 요청과 스펙에 필요 없는 것을 더하는 안은 제외한다.
4. 최소 변경: 남은 안 중 기존 프로덕션 파일을 가장 적게 건드리는 안을 고른다. 글자 수나 줄 수가 아니라 건드린 파일과 개념의 수가 기준이다. 이 저장소에서는 스킬(`skills/`), 에이전트(`agents/`), 매니페스트, README, CI 워크플로(`.github/workflows/`)를 프로덕션으로 세고, 스펙 문서와 eval 케이스(`evals/`)는 세지 않는다.
5. DRY: 새로 쓰는 문서와 결정에 적용한다. 건드리지 않은 기존 파일을 고치는 근거로 쓰지 않고, 필요하면 PR 설명의 후속 제안으로 남긴다. 세 번째 사용처를 예상한 일반화는 하지 않는다.

do-refactor는 4번 대신 다음을 기준으로 한다. 먼저 고정한 동작(스킬이 보장하는 절차와 승인 경계)이 변하지 않아야 하고, 읽는 부담(계층, 숨은 규칙)이 줄어야 한다. 줄지 않았으면 되돌린다. YAGNI와 DRY는 그대로 적용한다.

### 질문 기준

- 스펙, 아키텍처 문서, 컨벤션이 이미 답하는 것은 결정이 아니므로 따른다.
- 답하지 않는 결정만 사용자에게 선택지와 이유를 갖춰 묻고, 답을 기다린다.
- 스펙이 다룰 영역(외부에서 관찰되는 동작, 승인 경계)의 결정은 사용자가 정한 뒤 커밋 전에 스펙에 반영한다.

### 커밋 단위

이야기 순서대로 작업하면서 바로 커밋한다. 작업이 끝난 뒤에 재구성하지 않는다. 메시지는 프로젝트의 커밋 규칙(CLAUDE.md: `type(scope): 한글 설명` 한 줄, 본문 없음)을 따른다.

- do-feat: 스펙 커밋(이미 있음) → 동작 구현
- do-fix: 재현 근거 → 수정
- do-refactor: 동작 고정 → 삭제 → 구조 변경 → 정리

### 외부 행동 범위

- 브랜치는 현재 브랜치에서 분기하고, PR의 대상은 분기한 브랜치다.
- 푸시는 같은 이름의 원격 브랜치로만 한다. 기본 브랜치로 직접 푸시하지 않는다.
- 작업 전달은 `deliver-work`가 `.agent-workflow.json`에 따라 수행한다. 설정이 없으면 PR 생성까지만 한다.
- 워크트리 정리와 플러그인 설치본 반영(재설치·업데이트)은 사용자가 한다.

## 위치

- 스펙: 스킬 문서는 `docs/specs/skills/{주제}/{슬러그}.md`, eval·CI는 `docs/specs/evals/{주제}/{슬러그}.md`
- 데이터 구조 문서: 해당 없음(저장 구조 없음)
- 목업: 해당 없음(화면 없음)
- 워크트리: `.claude/worktrees/`

## 대상별 프로필

### 스킬 문서 (`skills/`, `agents/`, `.claude-plugin/`, `plugin.json`, `.agents/plugins/`, `README.md`, `README.en.md`)

- 독립된 기능 하나: 스킬 동작 규칙 변경 하나. 여러 스킬에 걸쳐도 한 단위로 본다.
- 스펙 필수 항목: 목적, 바뀌는 동작(전/후), 영향받는 스킬·문서(README 표, 다른 스킬의 description과 교차 참조 포함), 승인 경계 변화, 범위 밖, 따르는 문서
- 구현 전에 읽을 문서: `README.md`의 코드 작업 워크플로 절, `skills/butler/SKILL.md`, 고칠 스킬과 그 `references/`
- 검증: `claude plugin validate .`를 실행하고, 바뀐 스킬에 eval 케이스가 있으면 그 케이스만 `claude plugin eval . --case <케이스> --no-publish`로 실행한다. 다음 수동 검토 체크리스트로도 확인한다.
  - frontmatter의 `name`과 `description`이 유지되고 바뀐 동작과 일치한다.
  - 스킬 간 호출 관계와 교차 참조, 다른 스킬의 description 문구, README 스킬 표가 서로 일치한다.
  - 사용자용 문서는 한국어로 쓴다.
- 추가 산출물: 동작 설명이 바뀌면 `README.md`와 `README.en.md`를 함께 갱신한다.

### eval·CI (`evals/`, `.github/workflows/`)

- 독립된 기능 하나: eval 묶음 하나(검증하는 스킬 동작 하나) 또는 CI 워크플로 하나
- 스펙 필수 항목: 목적, 검증하는 스킬·동작, 케이스와 채점 기준(통과 기준 포함), 실행 조건(트리거, 자격 증명, 비용 한도, 보고서 게시 여부), 범위 밖, 따르는 문서
- 구현 전에 읽을 문서: `claude plugin eval --help`, `claude plugin validate --help`, 검증할 스킬의 `SKILL.md`, `README.md`의 코드 작업 워크플로 절
- 검증: `claude plugin validate .`와 `claude plugin eval . --scaffold --ablation none --model sonnet --max-cost-usd 3 --no-publish`를 실행한다. CI 워크플로는 문법과 트리거를 수동으로 검토한다.
