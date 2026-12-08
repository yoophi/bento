# ACP 대신 agent CLI를 직접 쓰는 것의 장단점

작성일 2026-12-09 · 기준 커밋 `ca20f3c` (v0.3.9)

Bento는 레슨 요청마다 CLI를 한 번씩 새로 띄우고 결과를 받으면 끝낸다(`claude -p --output-format stream-json ... --no-session-persistence`, `codex exec --json --ephemeral`). ACP(Agent Client Protocol)는 에이전트 프로세스를 띄워 둔 채 JSON-RPC로 세션을 이어 가는 프로토콜이다. 저장소에는 ACP를 검토한 흔적이 없다. 아래 비교는 코드와 `docs/ARCHITECTURE.md`에 적힌 Bento의 요구 사항을 기준으로 했다.

호출 흐름은 [bento-analysis.md](bento-analysis.md)의 5장을 참고한다.

## 지금 방식(CLI 직접 호출)의 장점

| 장점 | 근거 |
|---|---|
| AI를 "글만 쓰는 도구"로 묶기 쉽다 | `--tools ""`, `--strict-mcp-config`, `--setting-sources ""`, Codex는 `--disable` 플래그로 도구를 끈다. ACP는 에이전트가 파일·터미널을 쓰는 것을 전제로 만든 프로토콜이라, 핵심 기능(도구 호출, 권한 요청, fs/terminal 위임)을 Bento는 쓸 일이 없다 |
| 별도 설치가 없다 | 사용자가 이미 깔고 로그인한 `claude`, `codex`, `gemini`, `agy`, `copilot`을 그대로 쓴다. ACP로 가면 Claude·Codex는 별도 어댑터 패키지가 필요하고, `agy`처럼 ACP를 지원하지 않는 CLI도 있다. 코딩을 처음 하는 사람 대상 앱에서 설치 단계가 하나 느는 건 비용이 크다 |
| 요청마다 완전히 격리된다 | 프로세스를 매번 새로 띄우고 세션도 저장하지 않는다. 앞 레슨 맥락이 섞이거나 사용자 CLI 기록에 남지 않는다. Copilot은 홈 폴더까지 따로 준다 |
| 테스트가 단순하다 | `test/fixtures/fake-ai.mjs`가 CLI 하나만 흉내 내면 된다. `--help`에 필요한 플래그가 있는지 보는 호환성 검사(`compat.flags`)도 단순하다 |
| 실패 처리가 단순하다 | 종료 코드와 stderr만 보면 된다. 한도 초과나 로그아웃은 `humanize()`로 안내하고 다음 AI로 넘긴다. 장기 연결의 재접속이나 상태 복구를 신경 쓸 필요가 없다 |

## 지금 방식의 단점

| 단점 | 구체적으로 |
|---|---|
| CLI마다 어댑터를 따로 짠다 | `providers.cjs`가 789줄이다. 출력 형식(stream-json, JSON 이벤트, Gemini stream-json, Copilot json)과 플래그가 CLI마다 달라 파서가 제각각이다. ACP라면 `session/update` 하나로 통일된다 |
| CLI 업데이트에 약하다 | 플래그 이름이 바뀌면 바로 깨진다. 그래서 `--help` 검사와 "outdated" 처리가 생겼고, Antigravity는 도구를 끌 수 없어 스트림을 감시하다 중단하는 우회까지 들어갔다 |
| 매 요청마다 시작 비용이 든다 | 프로세스 기동, 인증 확인, 시스템 프롬프트 로딩을 매번 되풀이한다. 후속 질문이 잦으면 지연이 쌓인다. 상주 세션이면 첫 토큰이 더 빨리 온다 |
| 대화 맥락을 Bento가 직접 관리한다 | 후속 질문은 이전 레슨 코드와 대화를 프롬프트에 다시 넣는다(`buildPrompt`의 `prev`). 같은 토큰을 거듭 보내고, 프롬프트 캐시를 살리기도 어렵다 |
| 취소와 진행 상태가 거칠다 | 취소는 프로세스를 죽이는 것이고, "생각 중" 표시는 CLI마다 다른 이벤트를 짜맞춰 추정한다(`ask:think`). ACP에는 `session/cancel`과 구조화된 진행 이벤트가 있다 |
| 플랜 한도 읽기가 제각각이다 | Claude는 `rate_limit_event`, Codex는 `app-server`의 `account/rateLimits/read`를 따로 부른다. 다만 ACP에도 한도 조회 표준은 없어서, 바꿔도 이 부분은 남는다 |

## 판단

지금 Bento에는 CLI 직접 호출이 맞다. ACP의 핵심 가치는 에이전트가 도구를 쓰고 클라이언트가 그 도구를 대신 실행하고 허가하는 데 있는데, Bento는 반대로 도구를 전부 끄는 앱이다. 바꿔서 얻는 건 출력 형식 통일과 세션 재사용 정도이고, 그 대가로 어댑터 설치 부담과 일부 CLI 미지원을 떠안는다.

다시 검토할 시점은 두 가지다. 레슨 안 대화가 길어져 맥락을 매번 다시 보내는 비용이 문제가 될 때, 그리고 주요 CLI가 어댑터 없이 ACP를 기본 지원하게 될 때다. 그때도 전부 갈아엎기보다 `ADAPTERS`에 `acp` 어댑터 하나를 더해 지원하는 CLI에만 쓰는 편이 안전하다. 지금 구조가 그런 확장을 받아 줄 수 있다.

## 확인하지 않은 것

ACP 쪽 내용(어댑터 필요 여부, CLI별 지원 현황)은 작성 시점의 일반 지식 기준이고, 최신 현황을 따로 조사하지 않았다. 도입을 검토할 때는 CLI별로 다시 확인해야 한다.
