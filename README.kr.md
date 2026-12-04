# agcoco (한국어)

> **agcoco** = **Ag**ent-**Co**ding-**Co**nfig — "AG-co-co" 라고 읽습니다.
> AI 에이전트 코딩을 위한 개인 dotfiles 레포 (Claude Code, Codex 등 멀티툴 지원).

`AGENTS.md` 컨벤션을 따르는 모든 CLI (Claude Code, Codex, 그리고 `tools/<name>.sh` 로 손쉽게 확장 가능한 Gemini / Cursor / Aider / Continue) 를 위한 커스텀 슬래시 커맨드, 서브 에이전트, 스킬, tool-별 심링크를 관리하는 dotfiles 저장소.

> English: [README.md](./README.md)

## 아키텍처

```
  agcoco 레포 — 하나의 원본
  ├── AGENTS.md — 에이전트 공용 메모리
  └── commands/ · agents/ · skills/ · hooks/ · settings.json
         │
         ▼
  ./install.sh — tools/*.sh 순회, 설치된 CLI 자동 감지
         │
  ┌──────┴──────┐
  ▼             ▼
  ~/.claude/    ~/.codex/     (심링크)
  └──────┬──────┘
         ▼
  ┌───▶ 에이전트 세션
  │      │  기록
  │      ▼
  │   .plans/ · .research/ · .handoffs/
  │   커밋 메시지 · PR 설명
  │      │
  └──────┘   다음 세션이 시작할 때 다시 읽음
```

## 빠른 시작

```bash
git clone <repo-url> ~/agcoco
cd ~/agcoco
./install.sh
```

## 동작 방식

워크플로우를 발화하는 세 가지 방식 — 사용자가 입력하는 슬래시 커맨드, 문구로 자동 발화되는 스킬, 또는 커맨드가 내부에서 spawn 하는 서브 에이전트. 코어 에이전트 루프가 컨텍스트를 읽고, 계획을 세우고, 전문 에이전트로 분산시킨 뒤, 결과를 하나의 답변으로 합칩니다.

- **Commands** (`/foo`) — 사용자가 명시 호출. 전체 워크플로우.
- **Skills** — 사용자 문구가 `description` 필드와 매치되면 자동 발화. 슬래시 불필요.
- **Agents** — Claude 가 커맨드 안에서 자동 spawn. 전문화된 단일 작업.

```
  사용자 메시지
      │
      ▼
  라우팅 — 이미 로드된 설정에 비춰 에이전트가 직접 판단
      │
      ├─▶ commands/*.md      명시: /research 를 직접 입력
      │                      완전히 스크립트된 워크플로우
      │
      ├─▶ skills/*/SKILL.md  암묵: 문구가 description 과 매치
      │                      슬래시 없이 자동 로드
      │
      ▼
  코어 루프 — 읽기 · 계획 · 위임 · 관찰 · 기록
      │
      ├─▶ agents/*.md        1..N 개 병렬 spawn
      │                      grep · 분석 · 웹 검색 · 문서 요약
      │◀─                    구조화된 결과를 다시 병합
      ▼
  하나로 합쳐진 답변 + 디스크에 기록된 파일
```

계획과 병합은 supervisor 하나가 맡고, 거기서 spawn 되는 서브 에이전트는 더 싼 모델에서 돕니다 — 12개 중 8개가 Sonnet, 3개가 Haiku, 1개가 Opus.

## 포함 내용

### Commands (17개)

| 카테고리 | 커맨드 |
|----------|--------|
| **계획 라이프사이클** | `/create-plan`, `/implement-plan`, `/iterate-plan`, `/validate-plan` |
| **리서치 & 디버그** | `/research`, `/debug`, `/ask-codex` |
| **세션** | `/export-context` |
| **테스트** | `/affected-endpoints` |
| **커밋 & PR** | `/workfinish`, `/commit-mailplug`, `/commit-suggest`, `/pr-description` |
| **Claude 사용량** | `/claude-usage-collect`, `/claude-usage-analyze`, `/claude-usage-report` |
| **Jira 자동화** | `/jira-daily` (+ 선택적 `scripts/jira-daily-setup.sh` launchd cron) |

### Agents (12개)

커맨드가 자동으로 호출 — 직접 부르지 않습니다.

| 에이전트 | 역할 |
|----------|------|
| `codebase-analyzer` | 코드 구현 분석 |
| `codebase-locator` | 파일/컴포넌트 위치 찾기 (Super Grep) |
| `codebase-pattern-finder` | 유사 패턴 + 코드 예제 |
| `docs-locator` | 과거 plans/research/handoffs 검색 |
| `docs-analyzer` | 과거 문서에서 인사이트 추출 |
| `web-search-researcher` | 최신 정보 웹 검색 |
| `architecture-review` | 아키텍처 리스크 분석 |
| `endpoint-analysis` | API 엔드포인트 동작 분석 |
| `pr-review-assistant` | PR 리스크 중심 리뷰 |
| `consistency-check` | 데이터 스냅샷 비교 |
| `document-summarizer` | 문서 요약 |
| `pr-description-generator` | PR 설명 생성 |

### Skills (22개)

Agcoco에서 작성한 `harness-review`와 [mattpocock/skills](https://github.com/mattpocock/skills) (MIT)에서 가져온 스킬을 제공한다. 요청이 스킬의 `description`과 일치하면 실행한다.

| 카테고리 | 스킬 | 발화 문구 |
|----------|------|-----------|
| **engineering** | `setup-matt-pocock-skills` | "set up the engineering skills for this repo" — 새 프로젝트에서 먼저 실행 |
| | `grill-with-docs` | "stress-test this plan against our domain model" |
| | `to-prd` | "turn this conversation into a PRD" |
| | `to-issues` | "break this plan into issues" |
| | `triage` | "triage these incoming issues" |
| | `tdd` | "let's TDD this", "red-green-refactor" |
| | `diagnose` | "diagnose this bug", "this is broken/throwing/failing" |
| | `improve-codebase-architecture` | "find refactoring opportunities", "improve architecture" |
| | `prototype` | "let me prototype this", "try a few UI variations" |
| | `zoom-out` | "zoom out", "give me the bigger picture" |
| **productivity** | `grill-me` | "grill me on this plan", "interview me" |
| | `harness-review` | "앞에서 읽은 자료로 방금 쓴 초안을 하네스 리뷰해 줘" |
| | `caveman` | (간결 출력 모드) |
| | `write-a-skill` | "create a new skill" |
| **misc** | `git-guardrails-claude-code` | "block dangerous git commands", "add git safety hooks" |
| | `setup-pre-commit` | "set up pre-commit hooks", "add Husky + lint-staged" |
| | `migrate-to-shoehorn` | "replace `as` with shoehorn in tests" |
| | `scaffold-exercises` | "scaffold an exercise structure" |
| **personal** | `edit-article` | "edit/revise this article" |
| **in-progress** | `writing-fragments` | "ideate", "fragments", "raw material" |
| | `writing-shape` | "shape these notes into an article" |
| | `writing-beats` | "assemble this as a narrative" |

### Plugins (6개)

`claude-usage` 팩에는 collect/analyze만 포함합니다. 팀 보고서와 Jira 커맨드는 개인 설치용입니다.

커맨드와 스킬은 `plugins/` 내 설치 가능한 플러그인 팩으로도 제공. 원하는 팩만 선택 가능 — 전체 config 채택 불필요.

```bash
/plugin marketplace add bradykim7/Agcoco
/plugin install engineering-skills@agcoco
/plugin install workflow@agcoco
```

### Hooks (2개)

도구 호출 또는 세션 이벤트에서 실행되는 비-LLM 스크립트. 에이전트가 무시할 수 없음 — 런타임이 강제.

| Hook | 이벤트 | 용도 |
|------|--------|------|
| `block-dangerous-git.sh` | PreToolUse: Bash | `git commit/push/filter-repo/reset --hard` 차단 — 커밋·푸시는 승인 여부와 관계없이 사용자 직접 실행 |
| `session-start-ticket-context.sh` | SessionStart | JIRA 티켓 브랜치에서 해당 티켓 문서 자동 로드 — 공용 티켓 문서 루트(`$TICKET_DOCS_ROOT`)가 있으면 거기서, 없으면 `.plans/`, `.handoffs/`, `.research/` 에서 |

Git 차단기는 Bash, jq, Python 3, [shfmt 3](https://github.com/mvdan/sh#shfmt)가 필요합니다(macOS: `brew install shfmt`). 입력을 실행하지 않고 셸 구문을 분석하며, 수동 복사 시 `git-command-guard.py`를 셸 훅과 같은 디렉터리에 둡니다.

## 멀티 툴 지원 (`tools/` 레지스트리)

도구 종속이 없는 — `install.sh` 가 `tools/*.sh` 를 일반 루프로 순회하며 설치된 CLI 자동 감지 후 선언된 심링크 생성. `AGENTS.md` 가 **표준 (canonical)** 에이전트 컨텍스트 (openclaw 패턴); 각 도구의 메모리 파일명은 이 파일을 가리키는 심링크.

**기본 제공 (검증됨):**

| 파일 | 도구 | 감지 | 생성 심링크 |
|------|------|------|-------------|
| `tools/claude.sh` | Claude Code | `command -v claude` | `~/.claude/CLAUDE.md` → `AGENTS.md`, `DESIGN.md`, `WRITING.md`, `commands`, `agents`, `skills`, `hooks`, `settings.json` |
| `tools/codex.sh` | Codex CLI | `command -v codex` | `~/.codex/AGENTS.md` → `AGENTS.md`, `skills`, `~/.agents/skills` (동일 SKILL.md 포맷) |
| `tools/codegraph.sh` | CodeGraph MCP | `command -v codegraph` | 없음 — 어댑터의 `TOOL_SETUP` 훅으로 부트스트랩 |
| `tools/ponytail.sh` | Ponytail 플러그인 | `command -v claude` | 없음 — `TOOL_SETUP` 이 플러그인 마켓플레이스로 설치 |

**다른 도구 추가** — Gemini, Cursor agent, Aider, Continue 등:

```bash
cp tools/_template.sh tools/<your-tool>.sh
$EDITOR tools/<your-tool>.sh    # 4개 변수 입력: TOOL_NAME, TOOL_CMD, TOOL_DIR, TOOL_SYMLINKS
./install.sh                    # 다음 실행부터 자동 감지
```

`_template.sh` 에 Gemini, Cursor, Aider, Continue 예제 정의가 주석 처리되어 있음. 컨벤션 상세는 `tools/README.md` 참조. CLI 가 설치되지 않은 도구는 "건너뛴 툴" 에 표시되고 조용히 스킵.

## 메모리 & 상태

디스크 위의 플레인 마크다운이 메모리. 계획서, 리서치 노트, 핸드오프가 파일로 존재해 다음 세션, 다음 브랜치, 다른 머신에서도 에이전트가 읽을 수 있음 — 컨텍스트가 채팅 윈도우를 넘어 생존.

```
  세션 1 — /research → /create-plan → /export-context
      │
      ▼ 기록
  .research/*.md · .plans/*.md · .handoffs/*.md
      │
      ▼ docs-locator · SessionStart 훅
  세션 2 — 새 대화 · 새 브랜치 · 다른 머신
      │
      └─▶ 같은 파일에 이어서 기록 (맨 위로 순환)
```

### 프로젝트 초기화

```bash
./install.sh init /path/to/project
```

대상 프로젝트에 `CLAUDE.md`를 만들고, `.gitignore`가 이미 있을 때만 `.handoffs/`, `.plans/`, `.research/` 패턴을 추가합니다. `.gitignore`가 없으면 직접 만들고, 주석에만 패턴이 있어 중복으로 판단되는 경우도 실제 제외 여부를 확인하세요. 디렉터리 자체는 `/export-context`·`/research`·`/create-plan` 이 쓸 때 만들어집니다.

## 검증

저장소 루트에서 실행합니다(Python 3.10+, Bash, Git, jq, shfmt 3 필요).

```bash
python3 -B scripts/check-agent-regressions.py
python3 -B scripts/check-shell-regressions.py
bash scripts/check-plugin-sync.sh
```

API 호출이나 launchd 등록은 하지 않습니다. 검사 범위는 [Scripts](docs/scripts.kr.md)를 참고하세요.

## 출력

모든 워크플로우는 채팅 답변이 아닌 구체적인 파일 또는 메시지를 생성. 커밋 메시지는 팀 컨벤션을 따르고, PR 설명은 자동 생성되며, 리포트는 다음 세션이 읽을 수 있도록 로컬 파일로 남습니다. 커밋·푸시는 항상 사용자가 직접 실행합니다.

## 문서

### 컴포넌트 레퍼런스
- [슬래시 커맨드](docs/commands.kr.md) ([EN](docs/commands.en.md)) — 카테고리별 17개 커맨드
- [서브 에이전트](docs/agents.kr.md) ([EN](docs/agents.en.md)) — Claude 가 spawn 하는 12개 전문 에이전트
- [Hooks](docs/hooks.kr.md) ([EN](docs/hooks.en.md)) — 2개 라이프사이클 hook 스크립트
- [Scripts](docs/scripts.kr.md) ([EN](docs/scripts.en.md)) — 독립 실행 셸·Python 헬퍼
- [Plugins](docs/plugins.kr.md) ([EN](docs/plugins.en.md)) — 6개 플러그인 마켓플레이스 번들

### 가이드
- [Onboarding Guide](docs/onboarding.md) — 처음 사용자를 위한 소개
- [Workflow Reference](WORKFLOW.md) — 전체 커맨드 & 워크플로우 상세
- [Submodule Approach](docs/approach-a-submodule.md) — 팀 공유 시 대안 구조

## 영감받은 곳

- [humanlayer/humanlayer](https://github.com/humanlayer/humanlayer) `.claude/` 구조
