# Agent Project Scaffold

[한국어 문서 (Korean)](README.md)

A starting point for projects developed with Codex and Claude Code. This repository contains agent instructions, reusable skills, and tool settings. It does not yet include application code or a build system.

## Purpose

Use this scaffold to start coding with AI agents without setting up project instructions, skills, and tool permissions from scratch each time. Clone it for a new project, connect the clone to your own remote repository, and adapt the included configuration to your needs.

These READMEs explain the scaffold itself. After setup, delete them or replace them with documentation for your new project.

## Getting started

1. Clone this repository into a directory for your new project:

   ```sh
   git clone https://github.com/sehako/agent-project-scaffold.git my-project
   cd my-project
   ```

2. Create an empty remote repository for your project, then replace `origin`. Substitute your repository URL for the example below:

   ```sh
   git remote set-url origin https://github.com/YOUR_ACCOUNT/YOUR_REPOSITORY.git
   git remote -v
   ```

   This changes the remote destination and preserves the scaffold's Git history. It does not push any files.

3. Read [AGENTS.md](AGENTS.md) for the project guidelines and [CLAUDE.md](CLAUDE.md) for the Claude instructions.
4. Install the Graphify CLI if you use the included Graphify workflows or Claude hooks. With [uv](https://docs.astral.sh/uv/) available:

   ```sh
   uv tool install graphifyy
   graphify --help
   ```

   Ensure `graphify` is on the PATH available to your agent. The included Claude settings invoke `graphify hook-guard` before search and file-reading tools. See the [Graphify skill](.agents/skills/graphify/SKILL.md) for setup and usage details.

5. Start code work with `/butler` in Claude Code or `$butler` in Codex. On first use the project settings document `docs/workflow.md` does not exist, so butler tells you, and `write-profile` creates it from the repository after you approve. See [Code work workflow](#code-work-workflow) for the full flow.
6. Adapt the instructions and permissions to your project. Delete `README.md` and `README.en.md`, or replace their contents with your project's documentation. Then add your application code and commit and push to your new repository when ready.

## Repository contents

| Path | Purpose |
| --- | --- |
| `AGENTS.md` | Project instructions and communication guidelines for agents |
| `CLAUDE.md` | Project instructions for Claude Code |
| `.agents/skills/` | Twelve code work workflow skills and the Graphify skill |
| `.claude/skills/` | Claude skill entries, including links to shared skills |
| `.claude/settings.json` | Graphify hooks and Git and GitHub command permissions |
| `.claude/output-styles/` | Claude communication style instructions |
| `.codex/rules/project.rules` | Codex approval rules for selected Git and GitHub commands |
| `skills-lock.json` | Source and hash metadata for external skills recorded by the installer. It is empty because no external skills are included. |

## Included workflows

### Code work workflow

Code requests are split into feature (feat), bug fix (fix), and refactor, and you step in only where a person can judge: spec approval, decision questions, and PR review. The agent owns implementation details, and no further human-read documents are produced after the spec.

```text
butler (entry point)
├─ feat      write-spec → "스펙 커밋해" (commit the spec) → create-worktree → [new session] do-feat
├─ fix       confirm request and goal → create-worktree → [new session] do-fix
└─ refactor  confirm request and goal → create-worktree → [new session] do-refactor
Every path ends the same way: write-comments → check-diff → fix commits → write-pr
```

- feat also covers changes to existing features and refactors that need a spec change. Its target is one independent implementation unit (one backend API, one frontend screen, or one batch step). `feat-ticket` splits larger requests and advises in chat.
- `create-worktree` only creates the branch and worktree, then stops. You start a new session at that path and invoke a `do-*` skill.
- Project-specific information (what counts as one independent feature per target, required spec items, documents to read, verification commands, and common principles) lives in `docs/workflow.md`, which the skills read.
- The workflow pushes and opens the pull request, and never merges.

| Skill | What it does | Invoked by |
| --- | --- | --- |
| `butler` | Judges the target and type of a request and points to the next skill. | You |
| `write-profile` | Creates or updates `docs/workflow.md`. | butler (after approval) or you |
| `write-spec` | Writes or edits the spec for one independent unit, without implementation details. | You |
| `write-mockup` | Builds a mockup HTML when the screen changes. | write-spec (after approval) |
| `feat-ticket` | Splits a large request into independent units and advises in chat. | butler |
| `create-worktree` | Creates the feature branch (with the spec commit) and worktree, then stops. | Your "스펙 커밋해" or butler |
| `do-feat`, `do-fix`, `do-refactor` | Implement. | You (in the worktree session) |
| `write-comments` | Cleans comments on changed functions so they state only the behavior each function is responsible for. | do-* |
| `check-diff` | Uses subagents to check spec conformance and unnecessary changes. | do-* |
| `write-pr` | Pushes and opens the pull request. | do-* |

The skills only you invoke (`butler`, `write-spec`, `do-*`) are kept from being invoked by the agent on its own through `disable-model-invocation` in Claude Code and `allow_implicit_invocation: false` in Codex.

### Graphify

- **Graphify:** build and query a knowledge graph of project content.

The Codex rules and Claude settings allow selected Git and GitHub operations, including staging, committing, switching branches, creating worktrees, pushing, and creating or viewing pull requests. They block force pushes, delete pushes, pushes to `main` or `master`, and merging pull requests. The rules compare command text only, so a command written another way, such as `git -C . push`, is not matched. They are not a security boundary. Codex rules match only a command prefix and cannot narrow arguments, so `git push` prompts for approval there. Review these permissions when adapting the scaffold.

## Conventions

- Write user-facing project documentation in Korean unless another language is explicitly requested. The default README is in Korean; `README.en.md` provides the English translation.
- Use a single-line Conventional Commit subject: `type(scope): description`, with a concise Korean description and no body.
- Keep changes focused on the requested work and verify results before reporting completion.

Example commit message:

```text
chore(scaffold): 에이전트 작업 지침과 스킬 및 개발 환경 설정 추가
```
