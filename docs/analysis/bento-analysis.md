# Bento 프로젝트 분석

작성일 2026-12-09 · 기준 커밋 `ca20f3c` (v0.3.9)

Bento는 코딩을 처음 배우는 사람을 위한 Electron 데스크톱 앱이다. API 키를 따로 받지 않고, 사용자가 이미 로그인해 둔 AI CLI(`claude`, `codex`, `gemini`, `agy`, `copilot`)를 불러다 레슨을 만든다. 계정도 텔레메트리도 없다.

다이어그램 원본(HTML)은 `src/`에, 생성 스크립트는 `src/gen.py`에 있다. PNG는 `img/`에 있다.

---

## 1. 프로젝트 구성

| 폴더 | 내용 |
|---|---|
| `electron/` | 메인 프로세스(Node). AI CLI 실행, git/gh, 파일, 웹 fetch, MCP 서버 |
| `electron/ipc/*.cjs` | IPC 핸들러를 영역별로 나눈 모듈(`ask`, `atlas`, `connections`, `agent`, `store` 등). 모듈마다 `register(ctx)`를 내보낸다 |
| `src/` | 렌더러(React). 셸에는 직접 손대지 않는다 |
| `src/hooks/` | 상태와 동작을 맡는 훅. 훅 하나가 한 가지 일만 한다(`useLessons`, `useLibrary`, `useAgentBridge`…) |
| `src/runtime/` | 코드 실행 Worker(Pyodide Python, 계측된 JS, TS 체커) |
| `src/atlas/` | 저장소 분석(스택 감지, 도구 190여 개 카탈로그, 프롬프트) |
| `ios/` | 폰·iPad 컴패니언 앱 |
| `site/`, `src/web/` | 정적 설명 페이지와 브라우저 버전 `/try` |
| `test/`, `scripts/smoke-*.mjs` | 단위 테스트, 그리고 실제 앱을 숨김 창으로 돌리는 스모크 테스트 |

## 2. 제공 기능

전체 목록은 `docs/FEATURES.md`에 있다. 큰 덩어리로 묶으면 다음과 같다.

| 영역 | 무엇을 하나 |
|---|---|
| Learn | 질문하면 왼쪽에 설명, 오른쪽에 실행되는 코드가 스트리밍으로 채워진다. 보기 방식은 Code, Side by side, Plain words 세 가지. Run, Step(한 줄씩), Growth(Big-O 측정), Predict(실행 전 출력 맞히기)를 지원한다 |
| Atlas | GitHub 저장소를 분해한다. 전체 흐름도, 코드 시티, Toolbelt, Hot spots, 파일 트리맵, 커밋 히스토리 재생, good first issue 찾기. 웹사이트 URL도 같은 방식으로 분석한다 |
| Practice | LeetCode식 퍼즐 34개, 여러 파트로 된 인터뷰 라운드(Watch/Together/Solo), 시스템 디자인 깨뜨리기, 행동 면접 스토리와 모의 면접, 데일리 퍼즐 |
| Playgrounds | SQLite 카페 DB, 가짜 터미널과 Git, "Design for a billion" 트래픽 시뮬레이터 |
| Path · Map | 학습 경로 7개와 스킬 트리맵. 스킬은 증거(seen → practised → proven)가 쌓여야 채워진다. 스킬 목록은 [skills.md](skills.md) 참고 |
| Clever ideas | Bloom filter, PageRank 같은 엔지니어링 기법 32개를 실행 가능한 글로 미리 만들어 두었다 |
| 기타 | 22개 언어, 레슨 자동 검증(✓ Checked), AI 사용량·플랜 한도 표시, HTML 내보내기, GitHub Pages 게시, 콘텐츠 팩 |

## 3. 아키텍처

![Bento 전체 구조](img/architecture.png)

- 렌더러는 `contextIsolation`과 `sandbox`가 켜져 있어 Node에 접근하지 못한다. 권한이 필요한 일은 `electron/preload.cjs`에 적힌 IPC 목록만 거치고, 메인 쪽은 호출한 쪽의 origin(`app://bento`)을 확인한다.
- `main.cjs`가 getter로 이뤄진 `ctx` 객체를 만들어 각 `ipc/*.cjs`의 `register(ctx)`에 넘긴다. 모듈끼리 공유하는 건 이 객체 하나뿐이다.
- 저장소 분석(`electron/atlas.cjs`, `atlas-core.cjs`)은 AI 없이 정적으로 한다. 레이어, import, 스택을 정규식과 파일 읽기로 뽑고 AI는 그 사실을 해설만 한다. 클론한 코드는 절대 실행하지 않는다.
- 레슨 코드는 렌더러의 Web Worker에서 돈다. Python은 Pyodide, JS는 acorn으로 계측, TS는 Sucrase로 변환한 뒤 실행하고 타입 검사는 별도 worker가 맡는다.
- 데이터는 전부 로컬에 남는다. `localStorage`와 디스크 미러(`bento-store.json`)를 함께 쓰고, 하루 단위 백업을 7개까지 보관한다.

## 4. 주요 프롬프트

시스템 프롬프트 4개는 `electron/prompts.cjs` 한 파일에 있다.

| 상수 | 용도 | 출력 형식 |
|---|---|---|
| `SYSTEM` | 레슨 작성 | NDJSON 블록 스트림 |
| `QUICK_SYSTEM` | 짧은 요청(토큰 설명, 코드 수리 등) | 요청한 JSON 하나 |
| `ATLAS_SYSTEM` | 저장소 해설 | NDJSON(`gist`, `flow`, `layer`, `stack`, `file`, `hot`, `tour`…) |
| `SITE_SYSTEM` | 웹사이트 해설 | NDJSON |

`SYSTEM`이 가장 중요하다. 모델은 **한 줄에 JSON 객체 하나(NDJSON)**만 출력해야 하고, 블록 순서도 정해져 있다.

`title → p → code → pseudo → notes → p → [growth] → [tests/hints] → quiz → try → next`

처음 나온 용어에는 `term` 블록, 시스템 동작을 묻는 질문에는 `diagram` 블록을 붙인다. 코드는 8~28줄, `show()`로 반드시 시각화하고, `[[4-6|the loop]]` 같은 줄 링크를 2~4개 넣는다. 설명 순서는 일상 비유 → 굵게 표시한 용어 → 세부 내용이다.

사용자 프롬프트는 렌더러에서 만든다.

| 함수 | 위치 | 내용 |
|---|---|---|
| `buildPrompt()` | `src/lesson.js:239` | `MODE / LANGUAGE / LEVEL` 헤더에 학습자 정보(`learnerText`)를 더한다. 모드: `explain`, `code`(REPO MODE면 파일 원문 발췌), `compare`, `build`, `idea`(사실 밖으로 벗어나지 않는 CASE STUDY), `challenge`(버그 하나 심기), `feature`(step 블록으로 diff) |
| `quickPrompts` | `src/lesson.js` | `repair`, `change`, `token`, `pseudo`, `twin`, `error` 등 단발 JSON 요청 |
| `buildAtlasPrompt()` | `src/atlas/analyze.js:420` | 정적 분석 결과를 사실로 넘긴다 |
| `checkPrompt()` | `src/verify.js:204` | 실제 실행 결과와 레슨 내용을 대조한다 |

메인 프로세스의 `withVoice()`는 모든 시스템 프롬프트 끝에 학습자가 고른 언어 지시를 붙인다.

## 5. 에이전트와 통신하는 방식

방향이 둘이다.

### (A) Bento가 AI를 부른다: CLI 서브프로세스

![레슨이 스트리밍되는 순서](img/lesson-sequence.png)

- 렌더러의 `useLessons`가 `window.bento.ask()`를 부르면 preload가 `ask:start`를 보내고, `electron/ipc/ask.cjs`의 `runModel()`이 CLI를 띄운다. 시스템 프롬프트는 임시 파일로, 요청은 stdin으로 넘긴다. 명령줄에 넣지 않는 이유는 다른 프로세스가 읽을 수 있고 Windows에서는 잘리기 때문이다.
- CLI의 stream-json 출력을 줄 단위로 읽어 `ask:chunk`(본문)와 `ask:think`(생각 진행)로 보낸다. 렌더러는 `ndjsonParser()`와 `applyBlock()`으로 블록이 오는 대로 화면에 붙인다. 끝나면 `ask:done`, 실패하면 `humanize()`로 풀어 쓴 `ask:error`가 온다.
- CLI마다 `electron/providers.cjs`에 어댑터가 하나씩 있다(`ADAPTERS = { claude, codex, antigravity, gemini, copilot }`). 이름, 모델, 설치·로그인 명령은 `electron/ai-catalog.json`에 있다.
- AI는 글만 쓸 수 있다. 도구를 모두 끄고 개인 설정도 무시한다. Claude는 `claude -p --output-format stream-json --tools "" --strict-mcp-config --setting-sources "" --no-session-persistence --system-prompt-file …` 형태로 실행된다. Antigravity는 도구를 끌 방법이 없어서, 스트림에 도구 호출이 보이면 그 자리에서 실행을 멈춘다.
- CLI의 `--help`에 어댑터가 쓰는 플래그(`compat.flags`)가 모두 있는지 확인한다. 한도 초과나 로그아웃 같은 계정 오류가 나면 카탈로그 순서대로 다음 AI로 넘어간다.
- 단발 요청은 `quick` 핸들러가 받는다. 결과는 `quick-cache.json`에 14일 동안 캐시하고, 사용량은 `usage.json`에 쌓는다.

### (B) 외부 에이전트가 Bento를 부른다: MCP

![외부 에이전트가 Bento를 쓰는 길](img/mcp-bridge.png)

- 에이전트가 `Bento --mcp`를 stdio MCP 서버로 실행한다. 이 프로세스는 창과 Dock 아이콘 없이 뜨는 두 번째 Bento이고, `electron/agent.cjs`의 `bridge()`가 `initialize`, `tools/list`, `tools/call`만 처리한다.
- 실행 중인 Bento는 데이터 폴더에 `agent.sock`(권한 0600, Windows는 named pipe)을 열어 둔다. 브리지는 호출을 이 소켓으로 넘기고, `ipc/agent.cjs`가 `agent:call` IPC로 창에 전달한다. 창의 `useAgentBridge.js`가 처리한 뒤 `agent:reply`로 답한다.
- 도구는 네 가지다.

| 도구 | 하는 일 |
|---|---|
| `show_lesson` | 에이전트가 쓴 레슨을 Bento 블록으로 바꿔 띄우고, 첫 실행 결과를 돌려준다 |
| `get_learner_view` | 지금 화면과 에디터 코드를 줄 번호와 함께 설명한다 |
| `highlight_code` | 줄 범위를 강조하고 노트를 고정한다 |
| `run_code` | 데스크에서 코드를 돌리고 로그, 그림, 에러 줄을 알려 준다 |

- 인자는 창에 닿기 전에 `checkArgs()`에서 검증한다.
- 에이전트가 보낸 레슨에는 Bento 자체 AI(쉬운 말 채우기, 수리, 재검증)를 돌리지 않는다. 생각하는 비용은 에이전트의 플랜이 내고, Bento는 그리기와 실행만 맡는다.

## 6. 안전장치 요약

| 대상 | 장치 |
|---|---|
| AI | 도구·플러그인·MCP를 끄고 개인 설정 없이 실행. 글만 쓴다 |
| 클론한 저장소 | 읽기만 하고 실행하지 않는다 |
| 레슨 코드 | Worker 안에서 단계·시간 제한. 웹 페이지는 `play://` 별도 origin의 샌드박스 iframe |
| 레슨 코드의 네트워크 | `/__net` 경유. http(s)만, 사설·루프백 주소 거부, 연결 시점 재검사(DNS rebinding 방지), 15초·5MB 제한 |
| 테스트 | `BENTO_PRETEND_MISSING`, `BENTO_FAKE_AI`로 실제 플랜을 절대 쓰지 않는다 |
| 파일 저장 | `safewrite.cjs`가 새 파일을 쓴 뒤 바꿔 끼워 반쯤 쓴 파일이 남지 않는다 |
