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

5. Adapt the instructions and permissions to your project. Delete `README.md` and `README.en.md`, or replace their contents with your project's documentation. Then add your application code and commit and push to your new repository when ready.

## Repository contents

| Path | Purpose |
| --- | --- |
| `AGENTS.md` | Project instructions and communication guidelines for agents |
| `CLAUDE.md` | Project instructions for Claude Code |
| `.agents/skills/` | Code review, Graphify, grilling, and verification skills |
| `.claude/skills/` | Claude skill entries, including links to shared skills |
| `.claude/settings.json` | Graphify hooks and Git command permissions |
| `.claude/output-styles/` | Claude communication style instructions |
| `.codex/rules/project.rules` | Codex approval rules for selected Git commands |
| `skills-lock.json` | Source and hash metadata for skills recorded by the installer |

## Included workflows

- **Code review:** compare changes against repository standards and the originating specification. Configure the issue tracker in `docs/agents/issue-tracker.md` before using this workflow; that file is not included yet.
- **Graphify:** build and query a knowledge graph of project content.
- **Grilling:** examine a plan or idea through structured questions.
- **Verification before completion:** require fresh verification evidence before claiming success.

The Codex rules and Claude settings allow selected Git operations, including staging, committing, and creating worktrees. Review these permissions when adapting the scaffold.

## Conventions

- Write user-facing project documentation in Korean unless another language is explicitly requested. The default README is in Korean; `README.en.md` provides the English translation.
- Use a single-line Conventional Commit subject: `type(scope): description`, with a concise Korean description and no body.
- Keep changes focused on the requested work and verify results before reporting completion.

Example commit message:

```text
chore(scaffold): 에이전트 작업 지침과 스킬 및 개발 환경 설정 추가
```
