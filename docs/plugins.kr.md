# Plugins (한국어)

[`plugins/`](../plugins/) 의 Claude Code 플러그인 마켓플레이스 번들. 각 하위 디렉터리는 독립 플러그인 — `.claude-plugin/plugin.json` 매니페스트 + `commands/`, `agents/`, `skills/` 묶음.

마켓플레이스 UI 로 설치:

```bash
/plugin marketplace add bradykim7/Agcoco
/plugin install <플러그인명>@agcoco
```

최상위 [`.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json) 이 디렉터리의 모든 플러그인을 광고합니다.

> English: [plugins.en.md](./plugins.en.md)

## 목록

| 플러그인 | 구성 | 용도 |
|----------|------|------|
| [`planning`](../plugins/planning/) | commands + agents | 계획 라이프사이클 — `create-plan`, `implement-plan`, `iterate-plan`, `validate-plan` + 서브에이전트 8개 동봉 |
| [`workflow`](../plugins/workflow/) | commands + agents + skill | 핵심 커맨드 `workfinish`, `debug-project`, `research`, `ask-codex`, `export-context`와 서브에이전트 5개, 초안 검토 스킬 `harness-review` |
| [`testing`](../plugins/testing/) | commands | 영향 엔드포인트 추적 — `affected-endpoints` |
| [`git-tools`](../plugins/git-tools/) | commands + skills | 커밋 & PR — `commit-mailplug`, `commit-suggest`, `pr-description` + `git-guardrails-claude-code`, `setup-pre-commit` |
| [`engineering-skills`](../plugins/engineering-skills/) | skills | 엔지니어링 워크플로우 스킬 (11개) — `setup-matt-pocock-skills`, `diagnose`, `tdd`, `triage`, `to-prd`, `to-issues`, `zoom-out`, `improve-codebase-architecture`, `prototype`, `grill-with-docs`, `grill-me` |

## 두 CLI에서 쓸 수 있는 기능

2026-12-11에 Claude Code 2.1.332와 Codex CLI 0.175.0에서 확인했다. 아래 표는 각 CLI가 읽은 항목이다. 실제 Jira 조회, PR 작성, 모델 응답 품질은 이 검사에서 다루지 않았다.

| 마켓플레이스 팩 | Claude Code에서 등록 | Codex에서 읽은 스킬 |
|---|---|---|
| `planning` | 커맨드 4개, 에이전트 8개 | 0개 |
| `workflow` | 커맨드 5개, 에이전트 5개, 스킬 1개 | `harness-review` |
| `testing` | 커맨드 1개 | 0개 |
| `git-tools` | 커맨드 3개, 스킬 2개 | `git-guardrails-claude-code`, `setup-pre-commit` |
| `engineering-skills` | 스킬 11개 | 스킬 11개 전체 |

Claude에서는 위의 `/plugin install`로 팩을 설치한다. 예를 들어 `/planning:create-plan`은 계획을 만든다. Codex에서 같은 마켓플레이스의 스킬 팩을 설치하려면 셸에서 다음을 실행한다.

```bash
codex plugin marketplace add bradykim7/Agcoco
codex plugin add engineering-skills@agcoco
```

설치 후 새 Codex 세션에서 `/skills`를 열어 스킬을 고른다. `planning`과 `testing`은 현재 Codex에서 카탈로그에만 표시된다. [Codex 플러그인 문서](https://learn.chatgpt.com/docs/plugins)

## 개인 설치

| `./install.sh`로 연결하는 항목 | Claude Code | Codex CLI |
|---|---|---|
| 공통 지침과 저장소 스킬 | 지침 + 스킬 21개 | 지침 + 스킬 21개 |
| 개인 커맨드 14개 | 모두 등록. `jira-daily`는 Jira MCP 필요 | 커맨드 등록 없음 |
| 커스텀 에이전트 12개 | 모두 등록 | 역할 등록 없음 |
| 세션 시작·Git 검사 훅 2개 | Claude 설정에 등록 | 훅 등록 없음 |
| 스킬 만들기 | Anthropic 플러그인 설치 후 `/skill-creator:skill-creator` | 기본 제공 `$skill-creator` |

`skill-creator`는 두 CLI가 따로 제공한다. Claude에서 개별 설치하려면 `claude plugin install skill-creator@claude-plugins-official --scope user`를 실행한다. 두 제공자의 호출 방법은 공식 문서에서 확인할 수 있다. [Claude Code](https://code.claude.com/docs/en/skills#run-evals-with-skill-creator) · [Codex CLI](https://learn.chatgpt.com/docs/build-skills)

`git-guardrails-claude-code`는 어느 CLI로 실행해도 Claude 설정에 훅을 설치한다. `zoom-out`과 `setup-matt-pocock-skills`는 직접 호출한다. 개인 설치에서 Claude 스킬이 보이지 않으면 설치에 사용한 체크아웃에서 `./install.sh`를 다시 실행하고 새 세션을 연다. [전체 기능 안내](harness-features.kr.html)

공식 스킬 검증기 두 개에 같은 예제를 넣어 통과와 거부를 확인했다. 검증 스크립트를 별도로 실행하려면 Python에 PyYAML이 필요하다. 저장소 스킬 21개 중 19개는 양쪽 검증기를 통과했다. 나머지 두 개는 두 CLI 모두 읽지만, 검증기가 Claude의 수동 호출 필드 `disable-model-invocation`을 허용하지 않는다.

## 플러그인 레이아웃

```
plugins/<이름>/
├── .claude-plugin/
│   └── plugin.json          ← name, description, version
├── commands/                ← (선택) 플러그인이 제공하는 슬래시 커맨드
│   └── *.md
├── agents/                  ← (선택) 플러그인이 제공하는 서브에이전트
│   └── *.md
└── skills/                  ← (선택) 플러그인이 제공하는 스킬
    └── <스킬명>/
        └── SKILL.md
```

## 새 플러그인 추가

1. `plugins/your-plugin/.claude-plugin/plugin.json` 생성:
   ```json
   {
     "name": "your-plugin",
     "description": "한 줄 요약",
     "version": "1.0.0"
   }
   ```
2. 매니페스트 옆에 `commands/` 또는 `skills/` 배치. 참조하는 커스텀 에이전트는 `agents/`에 동봉하고, 재배포하는 스킬의 원본 라이선스 고지도 포함한다.
3. [`.claude-plugin/marketplace.json`](../.claude-plugin/marketplace.json) 에 플러그인 등록.
4. 사용자는 `/plugin install your-plugin@agcoco` 로 설치.

배포 전에 `bash scripts/check-plugin-sync.sh`로 커맨드·스킬·에이전트 사본과 에이전트 의존성 누락을 확인한다.

변경한 팩은 배포 전에 `.claude-plugin/plugin.json`의 `version`을 올린다. 저장소에 새 커밋이 있어도 버전이 같으면 기존 설치는 캐시된 사본을 유지한다. [공식 버전 결정 문서](https://code.claude.com/docs/en/plugin-marketplaces#version-resolution-and-release-channels) 참고.
