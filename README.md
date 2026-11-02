# Agent Project Scaffold

[English](README.en.md)

Codex와 Claude Code를 사용하는 프로젝트의 시작점입니다. 에이전트 작업 지침, 재사용 가능한 스킬, 도구 설정을 포함합니다. 아직 애플리케이션 코드나 빌드 시스템은 없습니다.

## 프로젝트 목적

AI 에이전트로 코딩할 때 프로젝트 지침, 스킬, 도구 권한을 매번 처음부터 설정하지 않고 시작하기 위한 스캐폴드입니다. 새 프로젝트용으로 복제한 뒤 자신의 원격 저장소에 연결하고, 필요한 설정을 프로젝트에 맞게 조정해서 사용합니다.

이 README 문서들은 스캐폴드 자체를 설명합니다. 초기 설정을 마치면 삭제하거나 새 프로젝트의 문서로 교체하세요.

## 시작하기

1. 새 프로젝트용 디렉터리에 저장소를 복제합니다.

   ```sh
   git clone https://github.com/sehako/agent-project-scaffold.git my-project
   cd my-project
   ```

2. 프로젝트용 빈 원격 저장소를 만든 뒤 `origin`을 변경합니다. 아래 예시 URL을 자신의 저장소 URL로 바꾸세요.

   ```sh
   git remote set-url origin https://github.com/YOUR_ACCOUNT/YOUR_REPOSITORY.git
   git remote -v
   ```

   원격 연결 대상만 변경하며 스캐폴드의 Git 이력은 유지됩니다. 이 명령으로 파일이 푸시되지는 않습니다.

3. [AGENTS.md](AGENTS.md)의 프로젝트 지침과 [CLAUDE.md](CLAUDE.md)의 Claude 지침을 읽습니다.
4. 포함된 Graphify 워크플로 또는 Claude 훅을 사용하려면 Graphify CLI를 설치합니다. [uv](https://docs.astral.sh/uv/)가 설치된 환경에서 실행합니다.

   ```sh
   uv tool install graphifyy
   graphify --help
   ```

   에이전트가 사용하는 PATH에서 `graphify`를 실행할 수 있어야 합니다. 포함된 Claude 설정은 검색 및 파일 읽기 도구를 사용하기 전에 `graphify hook-guard`를 호출합니다. 자세한 설치 및 사용 방법은 [Graphify 스킬](.agents/skills/graphify/SKILL.md)을 참고하세요.

5. 코드 작업은 Claude Code에서 `/butler`, Codex에서 `$butler`로 시작합니다. 처음에는 프로젝트별 설정 문서 `docs/workflow.md`가 없으므로 butler가 알리고, 승인하면 `write-profile`이 저장소를 읽어 만듭니다. 자세한 흐름은 [코드 작업 워크플로](#코드-작업-워크플로)를 참고하세요.
6. 프로젝트에 맞게 지침과 권한을 조정합니다. `README.md`와 `README.en.md`는 삭제하거나 새 프로젝트의 문서로 교체하세요. 이후 애플리케이션 코드를 추가하고, 준비되면 새 저장소에 커밋하고 푸시합니다.

## 기존 저장소에 스킬 적용하기

`jq`가 설치된 환경에서 이 저장소의 스크립트를 실행합니다. 대상은 이미 존재하는 디렉터리여야 하며, 실행 위치와 관계없이 이 스캐폴드의 스킬을 복사합니다.

```sh
./scripts/sync-skills.sh --dry-run /path/to/target-repo
./scripts/sync-skills.sh /path/to/target-repo
```

- `.agents/skills/`와 `.claude/skills/`의 같은 이름의 스킬을 디렉터리째 교체합니다. **교체되는 스킬의 로컬 수정과 원본에 없는 파일은 삭제됩니다.** 대상에만 있는 스킬은 보존하고, 상대 심볼릭 링크는 그대로 복사합니다.
- `skills-lock.json`은 복사한 외부 스킬의 항목을 추가·갱신합니다. 원본 lock에 없는 로컬 스킬로 교체하면 기존 항목을 제거합니다. 대상 전용 항목과 그 밖의 최상위 필드는 보존합니다.
- `AGENTS.md`와 도구 설정 등 스킬 외 파일은 변경하지 않습니다. 대상 lock이 없으면 생성하며, 잘못된 JSON 또는 지원하지 않는 lock 버전(`version: 1` 이외)은 파일 변경 전에 거부합니다.
- 워크플로 스킬이 쓰는 권한(`git switch`, `git config branch.*`, `git push`, `gh pr create` 등)은 `.claude/settings.json`과 `.codex/rules/`에 있어서 복사되지 않습니다. 대상 저장소의 설정에 직접 병합하세요.
- 대상 상위 경로나 lock 파일이 심볼릭 링크이면 실행을 거부합니다. 개별 스킬 경로의 심볼릭 링크는 링크 자체를 교체합니다.

스크립트 검증은 Python 3와 `jq`가 있는 환경에서 실행합니다.

```sh
python3 -B -m unittest discover -s tests -p 'test_sync_skills.py' -v
```

## 저장소 구성

| 경로 | 용도 |
| --- | --- |
| `AGENTS.md` | 에이전트용 프로젝트 작업 지침과 소통 방식 |
| `CLAUDE.md` | Claude Code용 프로젝트 작업 지침 |
| `.agents/skills/` | 코드 작업 워크플로 스킬 12종과 Graphify 스킬 |
| `.claude/skills/` | 공유 스킬 링크 등을 포함한 Claude 스킬 구성 |
| `.claude/settings.json` | Graphify 훅과 Git·GitHub 명령 권한 |
| `.claude/output-styles/` | Claude 응답 스타일 지침 |
| `.codex/rules/project.rules` | 일부 Git·GitHub 명령에 대한 Codex 승인 규칙 |
| `skills-lock.json` | 설치 도구가 기록한 외부 스킬의 출처와 해시 정보. 현재 외부 스킬이 없어 비어 있습니다. |

## 포함된 워크플로

### 코드 작업 워크플로

코드 요청을 기능 구현(feat), 버그 수정(fix), 리팩토링(refactor)으로 나누고, 사람이 판단할 수 있는 지점(스펙 승인, 결정 질문, PR 검토)에서만 사용자가 개입하게 합니다. 구현 세부는 에이전트가 맡고, 스펙 이후에 사람이 읽는 문서를 더 만들지 않습니다.

```text
butler (입구)
├─ feat      write-spec → "스펙 커밋해" → create-worktree → [새 세션] do-feat
├─ fix       요청·목표 확인 → create-worktree → [새 세션] do-fix
└─ refactor  요청·목표 확인 → create-worktree → [새 세션] do-refactor
끝은 같습니다: write-comments → check-diff → 수정 커밋 → write-pr
```

- feat은 기존 기능의 변경과 스펙 수정이 필요한 리팩토링도 맡습니다. 대상은 독립된 구현 단위 하나(백엔드 API 하나, 프런트엔드 화면 하나, 배치 Step 하나)이고, 큰 요청은 `feat-ticket`이 채팅으로 나눠 안내합니다.
- `create-worktree`는 브랜치와 워크트리를 만들기만 하고 끝납니다. 사용자가 그 경로에서 새 세션을 시작해 `do-*` 스킬을 호출합니다.
- 프로젝트마다 달라지는 정보(대상별 독립된 기능의 정의, 스펙 필수 항목, 읽을 문서, 검증 명령, 공통 원칙)는 `docs/workflow.md`에 두고 스킬이 읽습니다.
- 푸시와 PR 생성까지만 하고 머지하지 않습니다.

| 스킬 | 하는 일 | 호출 |
| --- | --- | --- |
| `butler` | 요청의 대상과 유형을 판단하고 다음 스킬로 안내합니다. | 사용자 |
| `write-profile` | `docs/workflow.md`를 만들거나 갱신합니다. | butler(승인 후) 또는 사용자 |
| `write-spec` | 독립된 구현 단위의 스펙을 작성하거나 수정합니다. 구현 세부는 쓰지 않습니다. | 사용자 |
| `write-mockup` | 화면 변화가 있을 때 목업 HTML을 만듭니다. | write-spec(승인 후) |
| `feat-ticket` | 큰 요청을 독립된 단위로 나눠 채팅으로 안내합니다. | butler |
| `create-worktree` | 기능 브랜치(스펙 커밋 포함)와 워크트리를 만들고 끝냅니다. | 사용자의 "스펙 커밋해" 또는 butler |
| `do-feat`, `do-fix`, `do-refactor` | 구현합니다. | 사용자(워크트리 세션) |
| `write-comments` | 바뀐 함수의 주석을 함수가 책임지는 행위만 남기도록 정리합니다. | do-* |
| `check-diff` | 서브에이전트로 스펙 일치와 불필요한 변경을 검사합니다. | do-* |
| `write-pr` | 푸시하고 PR을 만듭니다. | do-* |

사용자만 호출하는 스킬(`butler`, `write-spec`, `do-*`)은 Claude Code의 `disable-model-invocation`과 Codex의 `allow_implicit_invocation: false`로 에이전트가 스스로 부르지 못하게 했습니다.

### Graphify

- **Graphify:** 프로젝트 내용으로 지식 그래프를 만들고 조회합니다.

Codex 규칙과 Claude 설정은 스테이징, 커밋, 브랜치 전환, worktree 생성, 푸시, PR 생성·조회 등 일부 Git·GitHub 작업을 허용하고, 강제 푸시, 삭제 푸시, `main`·`master`로의 푸시, PR 머지는 막습니다. 이 규칙은 명령어 문자열만 비교하므로 `git -C . push`처럼 다른 형태로 쓴 명령은 걸리지 않습니다. 보안 경계가 아닙니다. Codex는 규칙이 접두사만 비교해 인자를 좁힐 수 없어서 `git push`가 승인을 묻도록 설정했습니다. 이 구성을 다른 프로젝트에 적용할 때 권한을 검토하세요.

## 작업 규칙

- 별도의 언어 요청이 없다면 사용자용 프로젝트 문서는 한글로 작성합니다. 기본 README는 한글이며, `README.en.md`에서 영문 안내를 제공합니다.
- 커밋 메시지는 `type(scope): description` 형식의 Conventional Commits를 따릅니다. 설명은 간결한 한글로 작성하며 본문 없이 한 줄만 사용합니다.
- 요청한 작업에 집중하고, 완료를 보고하기 전에 결과를 검증합니다.

커밋 메시지 예시:

```text
chore(scaffold): 에이전트 작업 지침과 스킬 및 개발 환경 설정 추가
```
