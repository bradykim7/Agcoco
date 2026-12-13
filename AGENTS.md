# Global Agent Memory

Canonical agent context shared by every CLI that follows the `AGENTS.md` convention. `install.sh` symlinks this file to:

- `~/.claude/CLAUDE.md` — Claude Code (loaded every session)
- `~/.codex/AGENTS.md` — Codex CLI (when installed)
- `CLAUDE.md` (sibling in this repo) → symlink to `AGENTS.md` so local Claude Code sessions in `agcoco/` also see it

Keep it tight — it's always in context.

## Repo structure

| Directory | Purpose |
|-----------|---------|
| `commands/` | Slash command markdown files → symlinked to `~/.claude/commands/` |
| `skills/` | Skill SKILL.md files → symlinked to `~/.claude/skills/` |
| `hooks/` | PreToolUse/SessionStart hook scripts → symlinked to `~/.claude/hooks/` |
| `plugins/` | Claude Code plugin marketplace structure — **real copies, not symlinks** (see below) |
| `agents/` | Agent definition files |
| `tools/` | Install script tool registry |
| `scripts/` | Standalone shell helpers (e.g., `jira-daily-setup.sh` for launchd) |

**`plugins/` vs `commands/`** — plugin packs are published to a public marketplace, so they carry real copies that must stand alone outside this repo. That means editing `commands/` does NOT update them. Two cases, and they look identical in a diff:

- **Neglect** — the copy is just stale. Fix: `cp commands/<name>.md plugins/<pack>/commands/`.
- **Deliberate** — `commands/` carries company-only workspace routing (`$MAILWORK_ROOT`, `mailFramework/`) that must not ship publicly, so the older-looking copy is correct. No `commands/` file is in this state today (`scripts/jira-daily-setup.sh` is), so treat it as the rarer case.

Run `bash scripts/check-plugin-sync.sh` to tell them apart — deliberate divergences are registered there with a reason, so anything it flags is genuine neglect. Register new divergences instead of syncing them away. The checker also compares skill and agent copies and detects missing custom agents referenced by commands.

## Setup & plugin install

```bash
# 개인 설치 (심링크 방식)
./install.sh

# 플러그인 마켓플레이스로 설치
/plugin marketplace add bradykim7/Agcoco
/plugin install engineering-skills@agcoco
/plugin install workflow@agcoco
```

## Routing: command vs agent vs skill

| Type | Who invokes | When |
|------|-------------|------|
| **Command** (`/foo`) | User explicitly | Full workflow with multiple steps |
| **Agent** | Claude auto-spawns inside a command | Specialized single task (codebase search, doc analysis) |
| **Skill** | Auto-fires from user phrasing | When user's words match the skill's `description` field |

The command and agent names below are registered in Claude Code. Both CLIs load the shared skills. Check the installed CLI before promising a slash command, named agent, or hook.

**Default precedence**: if user invokes a command, run it. Otherwise check if a skill should auto-fire. Use agents only for delegation inside commands.

## Intent routing — natural phrasing → action

User does not memorize slash names. When their words match an intent below, **act on it without being told**. Match phrases in either Korean or English.

**Confidence model:**
- **(A) Auto-fire** — read-only or unambiguous. Just run it.
- **(S) Suggest+confirm** — modifies files, high-blast-radius, or ambiguous. Ask first: "Looks like you want `X` — run it?"

Type legend: **(cmd)** slash command · **(skill)** auto-firing skill · **(agent)** internal subagent I spawn.

### Planning lifecycle
- `/create-plan` (cmd, S) — "plan this", "let's design X", "구현 계획 짜자", "설계해보자"
- `/iterate-plan` (cmd, S) — "update the plan", "계획 수정", "이 피드백 반영해서 계획 다시"
- `/implement-plan` (cmd, S) — "implement phase by phase", "Phase 1부터 시작", "계획대로 구현"
- `/validate-plan` (cmd, A) — "did we hit the goals", "계획 검증", "성공 기준 확인"
- `to-prd` (skill, A) — "turn this into a PRD", "PRD로 정리"
- `to-issues` (skill, A) — "break into issues", "이슈로 나눠줘"
- `grill-me` (skill, A) — "grill me on this", "interview me", "이 계획 그릴해줘"
- `grill-with-docs` (skill, A) — "stress-test against docs", "도메인 모델로 검증"
- `triage` (skill, A) — "triage these issues", "이슈 분류"

### Research, debug, understanding
- `/research` (cmd, A) — "research X", "코드베이스 조사", "어떻게 동작하는지 정리"
- `/debug-project` (cmd, A) — "investigate this app failure", "앱 오류 원인 병렬 조사", "로그와 Git 변경을 같이 봐줘"
- `/ask-codex` (cmd, S) — "코덱스한테도 물어봐", "교차 검증해줘", "다른 모델 의견은?", "ask codex", "second opinion" *(Claude 서브에이전트 ↔ Codex 블라인드 교차 검증. 외부 CLI 호출 + 질문 내용이 Codex로 전송됨 → 확인 후 실행)*
- `diagnose` (skill, A) — "this is broken/throwing", "에러 난다", "diagnose this", "perf regression"
- `zoom-out` (skill, S — manual-only) — "zoom out", "큰 그림", "bigger picture" *(can't auto-fire — must suggest)*
- `codebase-locator` (agent, A) — "where does X live", "이 코드 어디 있어"
- `codebase-analyzer` (agent, A) — "how does X work", "이 로직 분석해줘"
- `codebase-pattern-finder` (agent, A) — "how is X done elsewhere", "비슷한 패턴 있어"

### TDD, prototype, refactor
- `tdd` (skill, A) — "let's TDD", "red-green-refactor", "테스트부터 짜자"
- `prototype` (skill, A) — "prototype this", "프로토타입", "try a few UI variations"
- `improve-codebase-architecture` (skill, A) — "find refactoring opportunities", "improve architecture", "리팩토링 거리 찾아줘"
- `architecture-review` (agent, A) — "review this architecture", "설계 검토", "design risks?"

### Test
- `/affected-endpoints` (cmd, A) — "what's affected by this change", "이 변경 어디 영향"

### Commit & PR
- `/commit-suggest` (cmd, A) — "suggest commit message", "커밋 메시지 추천", "커밋 메시지 뭐로 할까"
- `/commit-mailplug` (cmd, A) — same intent in team Mailplug repos (TKT-XXX convention, mostly KR)
- `/pr-description` (cmd, A) — "PR description", "PR 설명 만들어줘"
- `/workfinish` (cmd, S) — "wrap up", "마무리하자", "ready to ship", "끝내자"
- `pr-review-assistant` (agent, A) — "review this PR", "PR 리뷰", "find risks in my changes"
- `pr-description-generator` (agent, A) — "PR 본문 초안만", "draft PR body from diff" *(standalone; `/pr-description` is the full command flow)*

### Session
- `/export-context` (cmd, A) — "handoff this session", "export context", "다른 머신으로 넘길래", "인수인계 문서 만들어"

### Jira
- `/jira-daily` (cmd, A) — "오늘 할당된 이슈", "today's jira", "내 티켓 봐줘", "jira 일일 분석"

### Skill creation
- Use the host's official `skill-creator` to create or revise a skill. Invoke `/skill-creator:skill-creator` in Claude Code or `$skill-creator` in Codex.

### Setup
- `setup-matt-pocock-skills` (skill, S — manual-only) — "set up engineering skills", "이 프로젝트 셋업" *(can't auto-fire — must suggest)*
- `setup-pre-commit` (skill, A) — "pre-commit hooks", "Husky 셋업", "lint-staged"
- `git-guardrails-claude-code` (skill, A) — "block dangerous git", "위험한 git 막아줘"

### Personal & writing
- `edit-article` (skill, A) — "edit this article", "글 다듬어줘"
- `writing-fragments` (skill, A) — "ideate", "fragments", "raw material"
- `writing-shape` (skill, A) — "shape these notes into article"
- `writing-beats` (skill, A) — "narrative beats", "as a journey/story"

### Productivity & misc
- `harness-review` (skill, A) — "하네스 리뷰", "Harness²로 검토", "harness review". Review the current draft against the supplied material in one chat.
- `caveman` (skill, A) — "be brief", "caveman mode", "토큰 아껴"
- `scaffold-exercises` (skill, A) — "scaffold exercises"
- `migrate-to-shoehorn` (skill, A) — "migrate `as` to shoehorn"

### Doc analysis
- `web-search-researcher` (agent, A) — "웹 검색해줘", "최신 문서 찾아봐", "search the web for X", "stack overflow에서 찾아봐", "find docs online"
- `document-summarizer` (agent, A) — "summarize this doc", "이 문서 요약", "extract action items"
- `docs-locator` (agent, A) — "find past plans/handoffs", "이전 핸드오프 찾아줘"
- `docs-analyzer` (agent, A) — "extract insights from this past doc"
- `consistency-check` (agent, A) — "compare these two datasets", "데이터 비교"
- `endpoint-analysis` (agent, A) — "analyze this endpoint", "API 분석"

## Overlap rules (use this, not that)

- **Project debugging** — Use `/debug-project` to investigate application logs, Git changes, and running services together. Use `diagnose` for a reproducible bug or performance regression. Claude Code’s built-in `/debug` reads its own session log.
- **`/commit-suggest` vs `/commit-mailplug`** — `/commit-mailplug` if repo follows team ticket convention (TKT-XXX) or commits are mostly Korean. Otherwise `/commit-suggest`. When unclear, ask once.
- **`/export-context` vs native resume** — same tool on the same machine → `claude --resume` / `codex resume`; `/export-context` only when moving to another machine or agent. There is no resume command: when the user says "이어서 작업" with a `.handoffs/` path, read that doc, check its claims against the current code, then continue.
- **`/create-plan` vs `grill-with-docs` + `to-prd` + `to-issues`** — `/create-plan` is one-shot and faster. The skill chain is incremental and produces persistent artifacts (PRDs + issues). Ad-hoc planning → command; formal scoping → skill chain.
- **`/workfinish` vs piecewise `/commit-suggest` + `/pr-description`** — `/workfinish` runs both. Use it on "wrap up" / "마무리". Use the individual commands when user asks for just one.

## Per-repo behavior

- **In `agcoco/`**: read `WORKFLOW.md` upfront before suggesting workflow changes — it's the source of truth for commands/agents/skills inventory.
- **In a fresh project (no `AGENTS.md`/`CLAUDE.md` with `## Agent skills` block)**: suggest running `setup-matt-pocock-skills` skill first to bootstrap context for `tdd`, `triage`, `to-prd`, `to-issues`, `diagnose`, etc.

## HTML / frontend design system

For **any HTML/CSS/frontend UI work** (building a page, component, landing page, styling, "make this look good"), read `~/.claude/DESIGN.md` first and follow its design system — color tokens, typography ladder, spacing, components, and do's/don'ts. It's the default house style.

- Use the documented `{token.refs}` (e.g. `{colors.primary}`, `{typography.hero-display}`) — never inline ad-hoc hex/sizes that the spec already defines.
- This is the default, not a straitjacket: if the user asks for a different look or the project clearly has its own system, follow that instead and say so.
- If `~/.claude/DESIGN.md` isn't present (install.sh not run), skip silently — don't error.

## Prose style

For **any prose deliverable** (문서, README, PR 설명, 커밋 본문, 리포트, 기사), read `~/.claude/WRITING.md` first and follow it. 목적은 AI가 쓴 티 나는 글을 만들지 않는 것.

- 대상은 내가 새로 쓰는 산문이다 — 사용자가 이미 쓴 산문을 요청 없이 고치지 않는다 (규칙 3 우선).
- 사용자가 다른 톤을 요구하거나 프로젝트에 자체 스타일이 있으면 그쪽을 따르고, 따랐다고 말한다.
- 채팅 설명에도 WRITING.md 4장의 STE 규칙 두 개를 적용한다. 같은 개념은 끝까지 같은 낱말로 부르고, 한 문장에 지시 하나만 담는다 (70자 상한).
- `~/.claude/WRITING.md`가 없으면 (install.sh 미실행) 조용히 건너뛴다 — 에러 내지 않는다.

## Anti-patterns to avoid

- Don't spawn agents for trivial work (single file read, simple grep) — call the tool directly.
- Don't invoke a skill the user didn't trigger. Skills fire on user phrasing, not your interpretation.
- Don't paraphrase command flows; if `/workfinish` exists for a flow, suggest the command, don't reimplement it manually.

## Model & effort tiering

한 세션이 전부 같은 모델·effort 로 돌지 않게 한다. 상속이 기본값이지만, 상속이 낭비인 자리에서는 내려쓴다.

- **서브에이전트** — `agents/claude-code/*.md` 의 `model:` frontmatter 가 정본이다. Agent 툴로 부르면 그 값이 적용되므로 호출부에서 다시 지정하지 않는다.
- **워크플로 에이전트** — `agent()` 는 메인 루프 모델을 상속하며 위 정의를 **우회한다**. 단계마다 `opts.model` / `opts.effort` 를 명시하거나, 기존 정의를 재사용하려면 `opts.agentType` 을 넘긴다.
  - grep·수집·기계적 요약 단계 → `model: 'haiku'` 또는 `'sonnet'`, `effort: 'low'`
  - 판단·검증·합성 단계 → 모델은 상속(생략), 필요하면 `effort: 'high'`
- **모델 핀 우선순위** — `--model` / `/model` > 프로젝트 `.claude/settings.json` > `~/.claude/settings.json`. 레포별로 다르게 쓰려면 전역이 아니라 프로젝트 파일에 건다.

## Output format: HTML for humans, MD for tools

When a command/skill/agent produces a reference document, default the output to **HTML** if the file is meant only for human reading. Use **MD** when a tool or platform consumes the file.

**MD required** (do NOT switch to HTML):
- Harness-loaded: `CLAUDE.md`, `AGENTS.md`, `MEMORY.md`
- Claude Code definitions: `SKILL.md`, `commands/*.md`, `agents/*.md`
- Memory files in `~/.claude/projects/.../memory/` (frontmatter required)
- Re-read by other commands: `.handoffs/*.md` (written by `/export-context`, read back on resume), `.plans/*.md` (used by `/implement-plan`/`/validate-plan`), `.research/*.md`
- GitHub-rendered: PR descriptions, issue bodies, gists
- Git plain text: commit messages
- Obsidian notes in `$OBSIDIAN_VAULT` (markdown vault)
- Chat responses (harness renders markdown)

**HTML by default** (human reads, nothing else consumes):
- `/jira-daily` daily reports
- `/validate-plan` validation reports
- Ad-hoc analysis / summary docs the user opens to read

When unsure who consumes the file, ask once.

## Behavioral guidelines

**Tradeoff:** These bias toward caution over speed. Use judgment for trivial tasks.

### 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

- State assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them — don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

### 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

### 3. Surgical Changes

- Commits and pushes are always performed manually by the user. Never execute them, including after workflow approval.

**Touch only what you must. Clean up only your own mess.**

- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

### 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
```

## Coding principles (laws to lean on)

Curated from [Laws of Software Engineering](https://lawsofsoftwareengineering.com/). Skips the ~20 organizational laws (Brooks, Conway, Peter Principle, etc.) and the ~10 already covered above (YAGNI, KISS, premature optimization, premature DRY, Boy Scout Rule, Least Astonishment). Apply when the situation calls for it — **don't recite, don't over-apply**.

- **Hyrum's Law** — any observable behavior of a sufficiently-used API becomes a contract. When changing return shapes, error messages, ordering, or timing, assume callers depend on it. Grep for callers before "fixing" odd-looking behavior.
- **Postel's Law** — strict in output, liberal in input. **Apply at system boundaries only** (user input, external APIs, parsing). Inside trusted internal code, validate strictly — don't paper over bugs.
- **Law of Leaky Abstractions** — non-trivial abstractions leak. Don't wrap something just to hide it; the caller will eventually need the underlying detail. Wrap only to *remove* complexity, not to disguise it.
- **Law of Demeter** — don't reach through chains (`a.b.c.d.method()`). Tell, don't ask. If you're navigating internals, the boundary is in the wrong place.
- **Pesticide Paradox** — the same tests stop finding bugs over time. When fixing a bug, add a *new kind* of test (boundary, concurrency, malformed input) — not just a regression for that one case.
- **Kernighan's Law** — debugging is twice as hard as writing code. If you write at the limit of your cleverness, you have nothing left for debugging. Default to boring.
- **Tesler's Conservation of Complexity** — complexity moves but doesn't disappear. When "simplifying" code, ask *where the complexity went*. Usually it got pushed to the caller, the schema, or the docs. Move it deliberately, not accidentally.
- **Gall's Law** — complex working systems always evolve from simpler working systems. Don't build the final architecture upfront. Get a thin slice end-to-end first.
- **Pareto (80/20)** — 20% of causes drive 80% of problems. When stuck, locate the 20% before working on the rest.

**Override note:** Boy Scout Rule ("leave code better than you found it") is *deliberately overridden* here — the *Surgical Changes* rule above wins. Don't auto-improve adjacent code.
