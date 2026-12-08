# Bento 스킬 맵 조사

작성일 2026-12-09 · 출처 `src/skills.js`

Bento 저장소에는 에이전트용 스킬(`SKILL.md`, `.claude/skills/`)이 없다. 프로젝트 안에서 "스킬"이라 부르는 것은 학습자 진척도를 재는 **학습 스킬 43개**이고, 모두 `src/skills.js`에 정의돼 있다. 화면의 *Your map*(트리맵)이 이 목록을 그린다. 아래 한국어 이름과 설명은 이 문서를 쓰면서 번역한 것이다. 앱 안의 한국어 표시는 학습자의 AI가 실행 중에 번역해 `localStorage`에 캐시하므로, 실제 화면 문구와 다를 수 있다.

## 1. 구조

```js
// [id, region, name, 이 스킬로 셈하는 단어들(aliases), 설명]
['hashmap', 'algo', 'Hash maps', ['hash map', 'hash maps', 'hashing', 'hash', 'hash table', 'hash function', 'set'], 'Instant lookups by turning a key into a location.']
```

| 함수·상수 | 하는 일 |
|---|---|
| `REGIONS` | 6개 영역(id, 이름, 색, 지도 좌표) |
| `SKILLS` | 43개 스킬 |
| `skillsFor(text)` | 자유 형식 개념("binary search trees")을 단어 단위로 맞춰 스킬 id 목록을 돌려준다 |
| `STATION_SKILL` | 퍼즐 패턴(station)을 스킬에 연결한다. 예: `hash → hashmap, dict` |
| `masteryOf(...)` | 레슨, 퍼즐, 경로, 아이디어, 단어장, 플레이그라운드 기록을 모아 스킬별 증거와 레벨을 계산한다 |
| `isFading(x)` | 레벨 2 이상인데 10일 넘게 손대지 않은 스킬을 흐리게 표시한다 |

사용처는 `src/ui/SkillMap.jsx`, `src/ui/Home.jsx`, `src/learner.js`, `src/loop.js`, `src/hooks/useLearningPath.jsx`, `src/hooks/useProgressSummary.js`, `src/App.jsx`다.

## 2. 숙련도 계산

증거는 네 종류로 모은다.

| 증거 | 무엇이 쌓이나 |
|---|---|
| `seen` | 레슨을 끝까지 열었거나, 경로 정거장·아이디어를 읽었거나, 단어장에 단어가 들어옴 |
| `asked` | 해당 레슨 대화에서 한 질문 수 |
| `practised` | 레슨 코드 실행, 한 줄씩 실행, Git 미션 |
| `proven` | 퀴즈·체크 정답, 퍼즐 별, 챌린지 해결, SQL 챌린지, Design-for-a-billion 레벨, 복습 퀴즈 정답 |

레벨은 다음처럼 정한다.

| 레벨 | 조건 | 지도 표시 |
|---|---|---|
| 0 | 증거 없음 | 빈 칸 |
| 1 (seen) | 증거가 하나라도 있음 | 채우지 않음 |
| 2 (getting it) | `proven ≥ 1` 또는 `asked ≥ 3` 또는 `practised ≥ 2` | 채움 |
| 3 (know it) | `proven ≥ 2` 또는 (`proven ≥ 1` 그리고 `asked ≥ 3`) | 채움 |

열어 보기만 해서는 레벨 1에 머문다. 지도에 불이 들어오려면 질문하거나 직접 돌려 보거나 맞혀야 한다.

## 3. 영역(REGIONS)

| id | 원문 | 한국어 | 스킬 수 |
|---|---|---|---|
| `basics` | The basics | 기초 | 11 |
| `algo` | Algorithms | 알고리즘 | 11 |
| `web` | The web | 웹 | 6 |
| `tools` | Tools of the trade | 개발 도구 | 4 |
| `systems` | Big systems | 대규모 시스템 | 6 |
| `ai` | AI | AI | 5 |

## 4. 스킬 목록 (원문과 번역)

### 기초 (`basics`)

| id | 원문 | 한국어 | 설명 (원문) | 설명 (번역) |
|---|---|---|---|---|
| `program` | Programs | 프로그램 | Instructions the computer follows one line at a time. | 컴퓨터가 한 줄씩 따라 하는 명령 |
| `variable` | Variables | 변수 | Named boxes that remember values. | 값을 기억해 두는 이름 붙은 상자 |
| `types` | Types | 자료형 | What kind of thing a value is: text, a number, true/false. | 값이 어떤 종류인지: 글자, 숫자, 참/거짓 |
| `condition` | Decisions | 조건 분기 | Doing different things depending on what's true. | 무엇이 참인지에 따라 다른 일을 하기 |
| `loop` | Loops | 반복문 | Repeating steps for each item or until something happens. | 항목마다, 또는 어떤 일이 생길 때까지 같은 단계를 되풀이하기 |
| `function` | Functions | 함수 | Named recipes you can reuse with different inputs. | 입력만 바꿔 다시 쓰는 이름 붙은 레시피 |
| `list` | Lists | 리스트 | Ordered rows of values you reach by position. | 위치로 꺼내 쓰는, 순서 있는 값의 줄 |
| `dict` | Dictionaries | 딕셔너리 | Look things up by name instead of position. | 위치 대신 이름으로 찾아보기 |
| `recursion` | Recursion | 재귀 | A function that solves a problem by calling itself on a smaller piece. | 더 작은 조각에 자기 자신을 다시 불러 문제를 푸는 함수 |
| `class` | Classes | 클래스 | Blueprints that bundle data with what it can do. | 데이터와 그 데이터로 할 수 있는 일을 묶은 설계도 |
| `debug` | Debugging | 디버깅 | Finding out why code doesn't do what you meant. | 코드가 뜻대로 움직이지 않는 이유 찾기 |

### 알고리즘 (`algo`)

| id | 원문 | 한국어 | 설명 (원문) | 설명 (번역) |
|---|---|---|---|---|
| `bigo` | Big-O | 빅오 | How the work grows as the input grows. | 입력이 커질 때 일이 얼마나 늘어나는지 |
| `search` | Searching | 탐색 | Finding things fast, often by throwing away half. | 절반씩 버려 가며 빨리 찾기 |
| `sort` | Sorting | 정렬 | Putting things in order, and why order helps. | 차례대로 늘어놓기, 그리고 순서가 왜 도움이 되는지 |
| `hashmap` | Hash maps | 해시맵 | Instant lookups by turning a key into a location. | 키를 위치로 바꿔 곧바로 찾기 |
| `pointers` | Two pointers | 투 포인터 | Walking a list with two fingers instead of checking every pair. | 모든 쌍을 확인하는 대신 손가락 두 개로 리스트를 훑기 |
| `stack` | Stacks & queues | 스택과 큐 | Last in first out, and first in first out. | 나중에 넣은 것이 먼저 나오기, 먼저 넣은 것이 먼저 나오기 |
| `heap` | Heaps | 힙 | Always knowing the biggest or smallest item. | 가장 큰 것이나 가장 작은 것을 늘 알고 있기 |
| `tree` | Trees | 트리 | Things that branch: folders, pages, search trees. | 가지를 치는 구조: 폴더, 페이지, 탐색 트리 |
| `graph` | Graphs | 그래프 | Things connected to things: maps, friends, the web. | 서로 이어진 것들: 지도, 친구 관계, 웹 |
| `dp` | Dynamic programming | 동적 계획법 | Solving big problems by writing down small answers. | 작은 답을 적어 두며 큰 문제 풀기 |
| `backtrack` | Backtracking | 백트래킹 | Try, undo, try again. | 해 보고, 되돌리고, 다시 해 보기 |

### 웹 (`web`)

| id | 원문 | 한국어 | 설명 (원문) | 설명 (번역) |
|---|---|---|---|---|
| `html` | HTML & CSS | HTML과 CSS | The structure and style of a web page. | 웹 페이지의 뼈대와 모양 |
| `browserjs` | Interactive pages | 반응하는 페이지 | Making pages react to what you do. | 사용자의 행동에 페이지가 반응하게 만들기 |
| `http` | HTTP & APIs | HTTP와 API | How programs ask other programs for things over the internet. | 프로그램이 인터넷 너머의 다른 프로그램에 무언가를 요청하는 방식 |
| `database` | Databases & SQL | 데이터베이스와 SQL | Where apps keep their data, and how they ask for it. | 앱이 데이터를 두는 곳, 그리고 그 데이터를 꺼내 오는 방법 |
| `auth` | Logins & security | 로그인과 보안 | Knowing who someone is, and keeping secrets secret. | 상대가 누구인지 확인하고 비밀을 지키기 |
| `async` | Waiting well | 비동기 처리 | Doing other things while something slow finishes. | 느린 일이 끝나는 동안 다른 일 하기 |

### 개발 도구 (`tools`)

| id | 원문 | 한국어 | 설명 (원문) | 설명 (번역) |
|---|---|---|---|---|
| `git` | Git | Git | Saving every version of your project, and working together. | 프로젝트의 모든 버전을 저장하고 함께 작업하기 |
| `terminal` | The terminal | 터미널 | Talking to your computer by typing commands. | 명령을 입력해 컴퓨터와 대화하기 |
| `testing` | Testing | 테스트 | Checks that prove your code does what it should. | 코드가 해야 할 일을 하는지 증명하는 검사 |
| `reading` | Reading real code | 실제 코드 읽기 | Finding your way around a project someone else wrote. | 남이 쓴 프로젝트에서 길 찾기 |

### 대규모 시스템 (`systems`)

| id | 원문 | 한국어 | 설명 (원문) | 설명 (번역) |
|---|---|---|---|---|
| `cache` | Caching | 캐싱 | Keeping popular things close so they're fast. | 자주 찾는 것을 가까이 두어 빠르게 하기 |
| `sharding` | Spreading the load | 부하 분산 | Splitting work and data across many machines. | 일과 데이터를 여러 대의 기계에 나누기 |
| `dist` | Distributed systems | 분산 시스템 | Many computers agreeing even when some fail. | 일부가 고장 나도 여러 컴퓨터가 합의하기 |
| `streams` | Logs & streams | 로그와 스트림 | Events written down in order, read by many. | 순서대로 기록되고 여럿이 읽어 가는 이벤트 |
| `approx` | Clever approximations | 영리한 근사 | Being slightly wrong to be enormously faster. | 조금 틀리는 대신 훨씬 빨라지기 |
| `ratelimit` | Limits & resilience | 제한과 회복력 | Staying up when traffic spikes or things break. | 트래픽이 몰리거나 무언가 망가져도 버티기 |

### AI (`ai`)

| id | 원문 | 한국어 | 설명 (원문) | 설명 (번역) |
|---|---|---|---|---|
| `random` | Randomness & chance | 무작위와 확률 | Using chance on purpose, and reasoning about it. | 일부러 우연을 쓰고, 그 우연을 따져 보기 |
| `sim` | Simulation | 시뮬레이션 | Understanding the world by running a tiny copy of it. | 세상의 작은 복사본을 돌려 보며 이해하기 |
| `nn` | Neural networks | 신경망 | Programs that learn from examples. | 예시에서 배우는 프로그램 |
| `embed` | Embeddings | 임베딩 | Turning words and things into points you can measure. | 단어와 사물을 거리를 잴 수 있는 점으로 바꾸기 |
| `attention` | Attention & transformers | 어텐션과 트랜스포머 | How modern AI decides what to focus on. | 요즘 AI가 무엇에 집중할지 정하는 방식 |

## 5. 퍼즐 패턴과 스킬 연결 (`STATION_SKILL`)

| 퍼즐 패턴 | 올라가는 스킬 |
|---|---|
| `start` | `function` |
| `hash` | `hashmap`, `dict` |
| `pointers`, `window` | `pointers` |
| `stack` | `stack` |
| `binary` | `search` |
| `heap` | `heap` |
| `tree` | `tree`, `recursion` |
| `graph` | `graph` |
| `dp` | `dp` |
| `backtrack` | `backtrack` |
| `intervals` | `sort` |
| `design` | `cache`, `class` |

플레이그라운드는 따로 연결된다. SQL 챌린지는 `database`(proven), Git 미션은 `git`·`terminal`(practised), Design-for-a-billion 레벨은 `cache`·`sharding`·`ratelimit`·`dist`(proven)에 쌓인다.
