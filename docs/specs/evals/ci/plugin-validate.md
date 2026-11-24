# 플러그인 검증 CI

## 목적

PR과 main 푸시마다 `claude plugin validate .`를 자동으로 실행한다. 매니페스트, 스킬, 에이전트가 Claude Code가 읽을 수 없는 상태로 바뀌면 사람이 검토하기 전에 실패로 드러나게 한다.

## 검증하는 스킬·동작

- 검증 대상은 저장소 루트의 플러그인과 마켓플레이스다. `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, `skills/*/SKILL.md`, `agents/*.md`가 여기에 들어간다. 범위는 `claude plugin validate .`가 검사하는 범위와 같다.
- 특정 스킬의 실행 동작(분류, 워크트리 생성 등)은 검증하지 않는다. 그것은 eval 단위가 맡는다.

## 케이스와 채점 기준

- 케이스는 하나다. 실행한 커밋의 저장소 루트에서 `claude plugin validate .`를 실행한다.
- 통과 기준: 명령의 종료 코드가 0이면 통과, 0이 아니면 실패다. 경고는 실패로 보지 않는다.
- 다음 경우는 통과해야 한다.
  - 지금 main(7d5f42c)처럼 경고 2개만 있는 상태. 경고는 "루트 CLAUDE.md가 플러그인 컨텍스트로 로드되지 않음"과 플러그인 디렉터리 검사의 ICON_MISSING이다.
- 다음 경우는 실패해야 한다.
  - `.claude-plugin/plugin.json` 또는 `.claude-plugin/marketplace.json`의 JSON이 깨진 커밋
  - 그 밖에 validate가 오류로 판정하는 커밋
- 고정 버전 2.1.331의 validate는 스킬 frontmatter의 `name`이나 `description`이 빠졌거나 YAML이 깨진 경우를 오류로 보지 않는다(로컬에서 확인함, exit 0). 이 CI는 그런 경우를 잡는다고 보장하지 않는다.
- 실행 결과(종료 코드와 validate 출력)는 해당 PR이나 커밋의 검사 결과에서 확인할 수 있다.
- Claude Code는 2.1.331로 고정한다. 버전을 올리지 않는 한, 같은 커밋은 언제 실행해도 같은 결과가 나온다. 버전을 올리는 일은 사람이 별도 변경으로 한다.

## 실행 조건

- 트리거: 모든 브랜치의 PR(열 때와 갱신할 때)과 main 푸시. 변경 경로와 관계없이 실행한다.
- 자격 증명: 필요하지 않다. 저장소 secret이나 API 키 없이 실행된다. 구현 중에 validate가 자격 증명을 요구한다고 드러나면 구현을 멈추고 사용자에게 묻는다.
- 비용 한도: 해당 없음. 모델을 호출하지 않는다.
- 보고서 게시 여부: 해당 없음. validate는 외부에 보고서를 게시하지 않는다.
- 저장소에 쓰지 않는다. 이 검사는 커밋, 푸시, PR 댓글, 라벨을 만들지 않는다.

## 범위 밖

- CI에서 eval 실행(`claude plugin eval`). eval은 로컬에서만 실행한다.
- 브랜치 보호에서 이 검사를 필수로 지정하는 일. 저장소 설정이므로 사용자가 한다.
- `--strict`, `--profile directory`로 기준을 높이는 일. 루트 CLAUDE.md 경고를 해소하거나 CLAUDE.md를 옮기는 일. 아이콘 추가.
- Codex 매니페스트(`.agents/plugins/`) 검사.
- Claude Code 버전을 자동으로 갱신하는 일.

## 따르는 문서

- `docs/workflow.md`의 공통 원칙과 eval·CI 프로필
- `claude plugin validate --help`
- `README.md`의 코드 작업 워크플로 절
