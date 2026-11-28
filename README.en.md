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

   Ensure `graphify` is on the PATH available to your agent. The included Claude settings invoke `graphify hook-guard` before search and file-reading tools. See the [Graphify skill](.agents/skills/graphify/SKILL.md) for setup and usage details. This skill is not part of the plugin and is installed by Graphify itself.

5. Install the `stupid-rabbit` plugin, then start code work with `/stupid-rabbit:butler` in Claude Code or the `stupid-rabbit:butler` skill in Codex. On first use the project settings document `docs/workflow.md` does not exist, so butler tells you, and `write-profile` creates it from the repository after you approve. See [Code work workflow](#code-work-workflow) for the full flow.
6. Adapt the instructions and permissions to your project. Delete `README.md` and `README.en.md`, or replace their contents with your project's documentation. Then add your application code and commit and push to your new repository when ready.

## Install as a plugin

The twelve workflow skills and the Graphify setup skill are distributed as the `stupid-rabbit` plugin. Install it into your tool instead of copying skills into each project.

Claude Code:

```sh
/plugin marketplace add sehako/agent-project-scaffold
/plugin install stupid-rabbit@stupid-rabbit-market
```

Codex:

```sh
codex plugin marketplace add sehako/agent-project-scaffold
```

Then install `stupid-rabbit` from `/plugin` (Claude Code) or `/plugins` (Codex). In both Claude Code and Codex, installed skills carry the plugin name prefix, such as `stupid-rabbit:butler`; in Claude Code you invoke it as `/stupid-rabbit:butler`.

- Permission rules (`git switch`, `git config branch.*`, `git push`, `gh pr create`, and so on) are not distributed by plugins. Merge this repository's settings into the target project's `.claude/settings.json` and `.codex/rules/` yourself.
- The Graphify skill is not part of the plugin. If Graphify is missing, invoke `stupid-rabbit:setup-graphify` (`/stupid-rabbit:setup-graphify` in Claude Code). It installs the CLI, runs `graphify install`, and checks the hook settings in order. You still merge the hook settings yourself.

## Repository contents

| Path | Purpose |
| --- | --- |
| `AGENTS.md` | Project instructions and communication guidelines for agents |
| `CLAUDE.md` | Project instructions for Claude Code |
| `skills/` | Thirteen code work workflow skills, `setup-graphify`, and `setup-agent-environment`, distributed as a plugin |
| `.claude-plugin/` | Claude Code plugin manifest and marketplace |
| `plugin.json` | Codex plugin manifest |
| `.agents/plugins/marketplace.json` | Codex marketplace |
| `.agents/skills/`, `.claude/skills/` | Graphify skill installed by Graphify |
| `.claude/settings.json` | Graphify hooks and Git and GitHub command permissions |
| `.claude/output-styles/` | Claude communication style instructions |
| `.codex/rules/project.rules` | Codex approval rules for selected Git and GitHub commands |
| `skills-lock.json` | Source and hash metadata for external skills recorded by the installer. It is empty because no external skills are included. |

## Included workflows

### Code work workflow

Code requests are split into feature (feat), bug fix (fix), and refactor, and you step in only where a person can judge: spec approval, decision questions, and PR review. The agent owns implementation details, and no further human-read documents are produced after the spec.

```text
butler (entry point)
├─ feat      write-spec (approval) → create-worktree → [new session] do-feat
├─ fix       confirm request and goal → create-worktree → [new session] do-fix
└─ refactor  confirm request and goal → create-worktree → [new session] do-refactor
Every path ends the same way: write-comments → check-diff → fix commits → deliver-work
```

- feat also covers changes to existing features and refactors that need a spec change. Its target is one independent implementation unit (one backend API, one frontend screen, or one batch step). `feat-ticket` splits larger requests and advises in chat.
- `create-worktree` only creates the branch and worktree, then stops. butler leaves a recommended prompt with what was agreed, and you start a new session at that path, invoke a `do-*` skill yourself, and paste the recommended prompt.
- Project-specific information (what counts as one independent feature per target, required spec items, documents to read, verification commands, and common principles) lives in `docs/workflow.md`, which the skills read.
- The workflow follows `.agent-workflow.json`: `pr` (default), `local-merge`, or `pr-merge`.

| Skill | What it does | Invoked by |
| --- | --- | --- |
| `butler` | Judges the target and type of a request and points to the next skill. | You |
| `write-profile` | Creates or updates `docs/workflow.md`. | butler (after approval) or you |
| `write-spec` | Writes or edits the spec for one independent unit, without implementation details. | butler or you |
| `write-mockup` | Builds a mockup HTML before the spec without asking when the screen changes, and reports the behaviors and states it assumed. | write-spec |
| `feat-ticket` | Splits a large request into independent units and advises in chat. | butler |
| `create-worktree` | Creates the feature branch (with the spec commit) and worktree, then stops. | butler (after spec approval or goal confirmation) |
| `do-feat`, `do-fix`, `do-refactor` | Implement. | You (in the worktree session) |
| `write-comments` | Cleans comments on changed functions so they state only the behavior each function is responsible for. Removes only the comments inside functions that this branch added and keeps the ones that were already there. | do-* |
| `check-diff` | Uses subagents to check spec conformance and unnecessary changes. | do-* |
| `write-pr` | Pushes and opens the pull request. | do-* |
| `setup-graphify` | Installs the Graphify CLI and skill and checks the hook settings. | you |
| `setup-agent-environment` | Installs AGENTS.md, CLAUDE.md, the attention-kind output style, and the permission rules (Claude Code, Codex), confirming each item. | butler (after approval) or you |

The skills only you invoke (`butler`, `do-*`, `setup-graphify`) are kept from being invoked by the agent on its own through `disable-model-invocation` in Claude Code and `allow_implicit_invocation: false` in Codex.

### Graphify

- **Graphify:** build and query a knowledge graph of project content.

The Codex rules and Claude settings preapprove staging, commits, branch switches, worktree creation, origin pushes, and PR creation and viewing. The Claude settings also preapprove `git config branch.*` for recording the base branch. Force pushes, delete pushes, and pushes to `main` or `master` remain prohibited; PR merges are prohibited in the default `pr` mode. Codex does not preapprove `git config --local`: prefix rules cannot limit it to `branch.*` keys, and allowing all of it would let settings such as `core.fsmonitor` or aliases run arbitrary commands. Worktree creation therefore asks for approval once. Prefix rules check standard command forms but cannot block every option order or refspec. Skills must also check push arguments and destinations. These rules are not a security boundary.

`setup-agent-environment` also installs `.codex/config.toml` with `workspace-write`, `on-request`, and `network_access = true`. Project file operations and network-dependent commands run without repeated approval. Protected `.git`, `.agents`, and `.codex` paths and files outside the workspace may still require approval. Start a new session in each worktree. Existing approved installation scope does not require another confirmation. Settings apply to new sessions and remain subject to runtime overrides and managed policy. See the [official approval documentation](https://learn.chatgpt.com/docs/agent-approvals-security).

## Conventions

- Write user-facing project documentation in Korean unless another language is explicitly requested. The default README is in Korean; `README.en.md` provides the English translation.
- Use a single-line Conventional Commit subject: `type(scope): description`, with a concise Korean description and no body.
- Keep changes focused on the requested work and verify results before reporting completion.

Example commit message:

```text
chore(scaffold): 에이전트 작업 지침과 스킬 및 개발 환경 설정 추가
```

## Role models

The main session starts with Codex `codex -m gpt-6.1-sol` or Claude Code `claude --model sonnet`. Design and independent review are delegated to Astra or Opus, while the main session handles implementation, tests, fixes, and PRs. The main model is never switched automatically.

Claude uses the plugin's planner and reviewer. For Codex, install the two role templates into the project's `.codex/agents/` with `setup-agent-environment`, then start a new session. Change models in the role definitions.

Design skills delegate to the planner even when called directly. The main session relays questions and approvals. check-diff runs two reviewers for the spec and slop axes and checks again after fixes. If a role or its assigned model is unavailable, the main session explains why and asks once per session whether to run it with the main model instead. If approved, a new-context agent inheriting the main model runs with the same role instructions, and the step's report records the role, the cause, and the inherited model. Fallbacks in the session that creates the PR (do-*) are also recorded in the PR's verification section. If declined, the step stops and reports. Check the actual model in the run output.

`setup-agent-environment` creates `.agent-workflow.json` and confirms permissions for the selected mode. `mergeMethod` supports `squash` (default) and `merge`. Existing deny rules require approval before removal. Auto-merge scheduling is reported separately from completed merging.
