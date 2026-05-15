# 개발 계획서 — daily-brief

## 기본 정보
- 플러그인명: daily-brief
- 작성자: choiheeyoung
- 목표: 대내외 주요 이슈(뉴스·공시·공고)를 매일 자동 수집·요약하여 08:30 리포트 발송, 수작업 125분→10분 단축
- 대상 도메인: IR/PR 업무 자동화
- 대상 사용자: IR/PR팀 인턴·담당자, 팀장·임원

---

## 핵심기능

- **멀티소스 크롤링**: 네이버 뉴스 API(인증: NAVER_CLIENT_ID/SECRET), 구글 뉴스 RSS(무인증), DART OpenAPI(인증: DART_API_KEY), K-Startup·중기부 공고 HTML 파싱(robots.txt 준수)을 비동기 수집. config.yaml로 키워드·경쟁사·소스 목록 관리
- **중복 제거 및 전처리**: URL 정규화(쿼리스트링 제거) + 제목 유사도(TF-IDF/Levenshtein)로 동일 사건 기사를 대표 1건으로 통합
- **LLM 분석**: Claude Sonnet 4.6으로 본문 3~5줄 요약, 중요도 점수(1~5점), 카테고리 4분류(자사/경쟁사/정책/업계) 자동 태깅. 원문 링크 항상 병기
- **리포트 빌드**: 카테고리별 Markdown 일일 리포트(매일 08:30) + 금요일 17:00 위클리 브리프 자동 생성
- **멀티채널 발송**: Slack Webhook(#ir-daily), SMTP 이메일(HTML), Notion DB 적재(아카이브), CSV 로그 기록
- **사내 발표 자료 제작**: pptx-spec-writer 에이전트(시각 명세 Markdown) + pptxgenjs 빌더 스킬(.pptx 자동 생성)

---

## 업무 플로우

### 일일 브리프 자동화 (GitHub Actions 매일 08:00 KST = UTC 23:00)
- Step 1. cron 트리거: `.github/workflows/daily-brief.yml` schedule 발동, config.yaml 로드
- Step 2. 멀티소스 수집: `collector` 에이전트가 news_collector.py / dart_collector.py / announcement_crawler.py 호출하여 비동기 수집
- Step 3. 전처리: `analyzer` 에이전트가 deduplicator.py 호출하여 URL 정규화 + 유사도 기반 중복 제거
- Step 4. LLM 처리: `analyzer` 에이전트가 llm_processor.py 호출하여 요약·스코어링·4분류
- Step 5. 리포트 빌드: `reporter` 에이전트가 report_builder.py로 Markdown 리포트 생성
- Step 6. 멀티채널 발송: `reporter` 에이전트가 slack_sender.py / email_sender.py / notion_uploader.py 호출

### 위클리 브리프 (GitHub Actions 금요일 17:00 KST)
- Step 1. 주간 집계: `reporter` 에이전트가 주간 CSV 로그 집계
- Step 2. 위클리 리포트 생성: 카테고리별 통계 + Top 5 이슈 요약 Markdown
- Step 3. 발송: Slack + Notion 발송

### 사내 발표 자료 제작 (수동 트리거)
- Step 1. 시각 명세 작성: `pptx-spec-writer` 에이전트가 슬라이드 구성·레이아웃·데이터 명세 Markdown 작성
- Step 2. PPT 빌드: `generate-pptx` 스킬이 pptxgenjs로 .pptx 파일 생성 및 검증

---

## 기술 요구사항

### 기술 스택
| 분류 | 선택 | 비고 |
|------|------|------|
| 언어 | Python 3.11 | 크롤링·API·LLM 연동 |
| 주요 패키지 | requests, feedparser, pyyaml, anthropic, python-dotenv, notion-client, scikit-learn | pip 설치 |
| PPT 빌드 | pptxgenjs (Node.js) | npm 설치 |
| 스케줄러 | GitHub Actions schedule | KST 08:00 = UTC 23:00 |
| LLM | Claude API (claude-sonnet-4-6) | |
| DART | dart-mcp MCP 서버 | 에이전트가 직접 활용 |

### 환경 변수 (.env)
| 변수명 | 필수 |
|--------|:----:|
| NAVER_CLIENT_ID / NAVER_CLIENT_SECRET | 필수 |
| DART_API_KEY | 필수 |
| ANTHROPIC_API_KEY | 필수 |
| SLACK_WEBHOOK_URL | 필수 |
| NOTION_API_KEY / NOTION_DATABASE_ID | 필수 |
| SMTP_SERVER / SMTP_PORT / SMTP_USER / SMTP_PASSWORD | 필수 |
| MAIL_TO | 필수 |

---

## 공유자원
| 자원 유형 | 자원명 | 자원 경로 |
|----------|--------|-----------|
| 가이드 | combine-prompt | /Users/choiheeyoung/plugins/dmap/resources/guides/combine-prompt.md |
| 가이드 | call-subagent | /Users/choiheeyoung/plugins/dmap/resources/guides/call-subagent.md |
| 도구 | email_sender | /Users/choiheeyoung/plugins/dmap/resources/tools/customs/general/email_sender.py |
| 가이드 | pptx-build-guide | /Users/choiheeyoung/plugins/dmap/resources/guides/office/pptx-build-guide.md |
| 템플릿 | pptx-spec-writer-AGENT | /Users/choiheeyoung/plugins/dmap/resources/templates/office/pptx-spec-writer-AGENT.md |
| 템플릿 | pptx-builder-SKILL | /Users/choiheeyoung/plugins/dmap/resources/templates/office/pptx-builder-SKILL.md |
| 샘플 | pptx-build-sample | /Users/choiheeyoung/plugins/dmap/resources/samples/office/pptx-build-sample.js |
| 샘플 | README | /Users/choiheeyoung/plugins/dmap/resources/samples/plugin/README.md |

### 커스텀 도구 개발 계획
| 도구명 | 경로 | 설명 |
|--------|------|------|
| news_collector.py | gateway/tools/news_collector.py | 네이버 뉴스 API + 구글 뉴스 RSS 비동기 수집 |
| dart_collector.py | gateway/tools/dart_collector.py | DART OpenAPI 공시 수집 |
| announcement_crawler.py | gateway/tools/announcement_crawler.py | K-Startup·중기부 공고 HTML 파싱 |
| deduplicator.py | gateway/tools/deduplicator.py | URL 정규화 + TF-IDF 유사도 기반 중복 제거 |
| llm_processor.py | gateway/tools/llm_processor.py | Claude Sonnet 4.6 요약·스코어링·4분류 |
| report_builder.py | gateway/tools/report_builder.py | Markdown 일일·위클리 리포트 생성 |
| slack_sender.py | gateway/tools/slack_sender.py | Slack Webhook 발송 |
| notion_uploader.py | gateway/tools/notion_uploader.py | Notion DB 적재 |
| daily_runner.py | gateway/tools/daily_runner.py | 전체 파이프라인 진입점 (GitHub Actions 호출용) |
| config.yaml | gateway/tools/config.yaml | 키워드·경쟁사·소스 목록 설정 |

---

## 플러그인 구조 설계

### 에이전트 구성 설계

#### 에이전트 목록 및 역할
| 에이전트 | 티어 | 역할 | 책임 |
|---------|------|------|------|
| collector | MEDIUM | 탐색 전문가 | 멀티소스 비동기 수집 (news-crawler / dart-crawler / announcement-crawler) |
| analyzer | HIGH | 분석 전문가 | 중복 제거 + LLM 분석 (deduplicator / llm-processor) |
| reporter | LOW | 리포트·발송 전문가 | 리포트 빌드 + 멀티채널 발송 (report-builder / dispatcher) |
| pptx-spec-writer | MEDIUM | PPT 시각 명세 전문가 | 슬라이드 구성·레이아웃·데이터 시각 명세 Markdown 작성 |

#### 에이전트 간 의존성
```
daily-brief 스킬
  → collector (수집)
      → analyzer (분석)
          → reporter (발송)

generate-pptx 스킬
  → pptx-spec-writer (명세)
      → pptxgenjs Build (빌드)
```

---

#### 스킬 목록
| 스킬명 | 유형 | 필수 | 설명 |
|--------|------|:----:|------|
| setup | Setup (직결형) | 필수 | API 키 설정, 의존성 설치, GitHub Actions 구성 |
| help | Help (직결형) | 권장 | 명령 목록·자동 라우팅·Quick Guide |
| daily-brief | Orchestrator (위임형) | 필수 | 일일 브리프 파이프라인 수동 실행·모니터링 |
| weekly-brief | Orchestrator (위임형) | 필수 | 위클리 브리프 수동 실행 |
| generate-pptx | Orchestrator (위임형) | 필수 | PPT 발표 자료 생성 (pptx 2단계 패턴) |

---

#### 스킬 워크플로우

**daily-brief 스킬 (Orchestrator)**
```
Phase 0: 환경변수 로드 + 실행 파라미터 확인
Phase 1: 멀티소스 수집 → Agent: collector
Phase 2: 전처리·LLM 분석 → Agent: analyzer  
Phase 3: 리포트 빌드·발송 → Agent: reporter
Phase 4: 결과 요약 보고
```

**weekly-brief 스킬 (Orchestrator)**
```
Phase 0: 환경변수 로드
Phase 1: 주간 데이터 집계 → Agent: reporter (sub_role=report-builder)
Phase 2: 위클리 발송 → Agent: reporter (sub_role=dispatcher)
```

**generate-pptx 스킬 (Orchestrator)**
```
Phase 1: 시각 명세 작성 → Agent: pptx-spec-writer
Phase 2: pptx-build-guide 로드
Phase 3: Build script 작성 (Write)
Phase 4: Build 실행 (Bash: node build.js)
Phase 5: 파일 존재·크기 검증
Phase 6: PowerShell COM 시각적 검토 (슬라이드별 PNG 추출 → 확인)
Phase 7: 사용자 보고
```

---

### Gateway 설정 설계

#### install.yaml (설치 매니페스트)
```yaml
mcp_servers:
  - name: dart-mcp
    description: DART 공시 + KRX 주가 데이터 조회
    config: mcp/dart-mcp.json
    scope: user
    required: true

custom_tools:
  - name: news_collector     → gateway/tools/news_collector.py
  - name: dart_collector     → gateway/tools/dart_collector.py
  - name: announcement_crawler → gateway/tools/announcement_crawler.py
  - name: deduplicator       → gateway/tools/deduplicator.py
  - name: llm_processor      → gateway/tools/llm_processor.py
  - name: report_builder     → gateway/tools/report_builder.py
  - name: slack_sender       → gateway/tools/slack_sender.py
  - name: email_sender       → gateway/tools/email_sender.py  (공유자원 복사)
  - name: notion_uploader    → gateway/tools/notion_uploader.py
  - name: daily_runner       → gateway/tools/daily_runner.py

runtime_dependencies:
  - name: pptxgenjs     / runtime: node   / install: npm install pptxgenjs
  - name: requests      / runtime: python / install: pip install requests
  - name: feedparser    / runtime: python / install: pip install feedparser
  - name: anthropic     / runtime: python / install: pip install anthropic
  - name: python-dotenv / runtime: python / install: pip install python-dotenv
  - name: notion-client / runtime: python / install: pip install notion-client
  - name: scikit-learn  / runtime: python / install: pip install scikit-learn
  - name: pyyaml        / runtime: python / install: pip install pyyaml
```

#### runtime-mapping.yaml (추상 → 구체 매핑)
```yaml
tier_mapping:
  default:  # 4런타임 공통 기본값 (claude-code / cursor / antigravity)
    HEAVY:  claude-opus-4-7
    HIGH:   claude-opus-4-7
    MEDIUM: claude-sonnet-4-6
    LOW:    claude-haiku-4-5
  codex:    # Codex(OpenAI) 전용
    HEAVY:  gpt-5.4
    HIGH:   gpt-5.4
    MEDIUM: gpt-5.4-mini
    LOW:    gpt-5.4-mini

tool_mapping:
  dart_disclosure_search: dart-mcp → get_disclosure_list, get_corp_code
  dart_financial_data:    dart-mcp → get_financial_statement
  news_collect:           custom → tools/news_collector.py
  dart_collect:           custom → tools/dart_collector.py
  announcement_collect:   custom → tools/announcement_crawler.py
  deduplicate:            custom → tools/deduplicator.py
  llm_analyze:            custom → tools/llm_processor.py
  build_report:           custom → tools/report_builder.py
  send_slack:             custom → tools/slack_sender.py
  send_email:             custom → tools/email_sender.py
  upload_notion:          custom → tools/notion_uploader.py
  run_pipeline:           custom → tools/daily_runner.py

action_mapping:
  file_write: ["Write", "Edit"]
  file_delete: ["Bash"]
  code_execute: ["Bash"]
  network_access: ["WebFetch", "WebSearch"]
  user_interact: ["AskUserQuestion"]
  agent_delegate: ["Agent"]
```

---

### 디렉토리 구조 설계
```
daily-brief/
├── .claude-plugin/
│   ├── plugin.json
│   └── marketplace.json
├── skills/
│   ├── setup/SKILL.md
│   ├── help/SKILL.md
│   ├── daily-brief/SKILL.md
│   ├── weekly-brief/SKILL.md
│   └── generate-pptx/SKILL.md
├── agents/
│   ├── collector/
│   │   ├── AGENT.md
│   │   ├── agentcard.yaml
│   │   └── tools.yaml
│   ├── analyzer/
│   │   ├── AGENT.md
│   │   ├── agentcard.yaml
│   │   └── tools.yaml
│   ├── reporter/
│   │   ├── AGENT.md
│   │   ├── agentcard.yaml
│   │   └── tools.yaml
│   └── pptx-spec-writer/
│       ├── AGENT.md
│       └── agentcard.yaml
├── .claude/agents/          # 런타임 어댑터 스텁 (Step 4-A 자동 생성)
├── .cursor/agents/
├── .codex/agents/
├── .antigravity/agents/
├── gateway/
│   ├── install.yaml
│   ├── runtime-mapping.yaml
│   ├── mcp/
│   │   └── dart-mcp.json
│   └── tools/
│       ├── .env               # 환경변수 (공유, .gitignore 대상)
│       ├── config.yaml        # 키워드·경쟁사·소스 설정
│       ├── news_collector.py
│       ├── dart_collector.py
│       ├── announcement_crawler.py
│       ├── deduplicator.py
│       ├── llm_processor.py
│       ├── report_builder.py
│       ├── slack_sender.py
│       ├── email_sender.py    # 공유자원 복사
│       ├── notion_uploader.py
│       └── daily_runner.py
├── commands/
│   ├── setup.md
│   ├── help.md
│   ├── daily-brief.md
│   ├── weekly-brief.md
│   └── generate-pptx.md
├── resources/
│   ├── guides/
│   │   ├── combine-prompt.md
│   │   ├── call-subagent.md
│   │   └── pptx-build-guide.md
│   ├── templates/
│   │   └── office/
│   │       ├── pptx-spec-writer-AGENT.md
│   │       └── pptx-builder-SKILL.md
│   └── samples/
│       ├── plugin/README.md
│       └── office/pptx-build-sample.js
├── .github/workflows/
│   └── daily-brief.yml       # GitHub Actions 스케줄 워크플로우
├── output/
│   ├── requirements.md
│   ├── team-plan-daily-brief.md
│   └── develop-plan.md
├── AGENTS.md
├── CLAUDE.md
├── README.md
└── .gitignore
```

---

## 개발 계획

### 3.1 개발 순서 (순차적)
| 순번 | 단계 | 파일/디렉토리 | 예상 시간 | 검증 방법 |
|------|------|-------------|---------|---------|
| 1 | 스켈레톤 생성 | .claude-plugin/, .gitignore | 10분 | 디렉토리 구조 확인 |
| 2 | 공유자원 복사 | resources/ | 10분 | 파일 존재 확인 |
| 3 | Gateway 설정 | gateway/install.yaml, runtime-mapping.yaml, mcp/dart-mcp.json | 20분 | YAML 구문 검증 |
| 4 | 에이전트 개발 | agents/collector, analyzer, reporter, pptx-spec-writer | 60분 | AGENT.md·agentcard.yaml 쌍 확인 |
| 5 | 런타임 어댑터 | .claude/.cursor/.codex/.antigravity/agents/ | 15분 | 파일 4×4=16개 확인 |
| 6 | 커스텀 도구 개발 | gateway/tools/*.py | 90분 | 단위 테스트 실행 |
| 7 | GitHub Actions | .github/workflows/daily-brief.yml | 20분 | 워크플로우 문법 확인 |
| 8 | 스킬 개발 | skills/*/SKILL.md | 60분 | 섹션 체크리스트 검증 |
| 9 | commands/ 생성 | commands/*.md | 10분 | 5개 파일 확인 |
| 10 | AGENTS.md·CLAUDE.md | AGENTS.md, CLAUDE.md | 15분 | 멤버·스킬 목록 확인 |
| 11 | README.md | README.md | 20분 | 6섹션 포함 확인 |
| 12 | 최종 검증 | 전체 | 20분 | 검증 체크리스트 통과 |

### 3.2 병렬 가능 단계
- 순번 4 (에이전트 개발) 중 4개 에이전트는 병렬 작성 가능
- 순번 6 (커스텀 도구) 중 수집 도구(news/dart/announcement)는 병렬 개발 가능

### 3.3 공유 자원 활용 계획
| 자원 | 활용 위치 |
|------|---------|
| combine-prompt.md | daily-brief, weekly-brief, generate-pptx 스킬의 에이전트 호출 규칙 |
| call-subagent.md | 위임형 스킬 3종의 서브 에이전트 호출 |
| email_sender.py | gateway/tools/email_sender.py 복사 후 .env 로드 패턴 적용 |
| pptx-spec-writer-AGENT.md | agents/pptx-spec-writer/AGENT.md 시작점 |
| pptx-builder-SKILL.md | skills/generate-pptx/SKILL.md 시작점 |
| pptx-build-guide.md | resources/guides/pptx-build-guide.md 복사 |
| pptx-build-sample.js | resources/samples/office/ 복사 |

### 3.4 기술 요구사항 확인

#### Python 라이브러리
```
requests>=2.31.0       # HTTP 요청
feedparser>=6.0.0      # RSS 파싱
pyyaml>=6.0            # config.yaml 로드
anthropic>=0.50.0      # Claude API
python-dotenv>=1.0.0   # .env 로드
notion-client>=2.2.0   # Notion DB 적재
scikit-learn>=1.3.0    # TF-IDF 유사도 (중복 제거)
```

#### 환경 변수 (.env)
```
# 뉴스 수집
NAVER_CLIENT_ID=
NAVER_CLIENT_SECRET=

# DART 공시
DART_API_KEY=

# LLM
ANTHROPIC_API_KEY=

# Slack
SLACK_WEBHOOK_URL=

# Notion
NOTION_API_KEY=
NOTION_DATABASE_ID=

# SMTP 이메일
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=
SMTP_PASSWORD=
MAIL_TO=

# 플러그인 설정
PLUGIN_DIR=
DMAP_PLUGIN_DIR=
```
