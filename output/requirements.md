# 요구사항 정의서 — daily-brief

## 기본 정보
- 플러그인명: daily-brief
- 작성자: choiheeyoung
- 목표: 대내외 주요 이슈(뉴스·공시·공고)를 매일 자동 수집·요약하여 08:30에 1페이지 리포트 발송, 수작업 125분→10분 단축
- 대상 도메인: IR/PR 업무 자동화
- 대상 사용자: IR/PR팀 인턴·담당자, 팀장·임원

---

## 핵심기능 상세

### 1. 멀티소스 크롤링
- 네이버 뉴스 검색 API (인증: API Key, 무료 25,000건/일)
- 구글 뉴스 RSS 파싱 (인증 불필요)
- DART OpenAPI 공시 조회 (인증: API Key, 완전 무료)
- K-Startup·중기부 공고 HTML 파싱 (공개 페이지, robots.txt 준수)
- config.yaml로 키워드·경쟁사·소스 목록 관리

### 2. 중복 제거 및 전처리
- URL 정규화 (쿼리스트링 제거, 표준화)
- 제목 유사도 기반 동일 사건 기사 통합 (대표 기사 1건 선택)

### 3. LLM 분석 (Claude API)
- 모델: Claude Sonnet 4.6
- 본문 3~5줄 요약
- 중요도 점수 1~5점 부여
- 카테고리 4분류: 자사 / 경쟁사 / 정책 / 업계
- 환각 방지: 원문 링크 항상 병기

### 4. 리포트 빌드
- 일일 Markdown 리포트 (카테고리별 구성)
- 금요일 17:00 위클리 브리프 자동 생성

### 5. 멀티채널 발송
- Slack Webhook (#ir-daily 채널)
- SMTP 이메일 (HTML 형식)
- Notion DB 적재 (과거 이슈 아카이브)
- CSV 로그 기록

### 6. 사내 발표 자료 제작 (PPT)
- pptx-spec-writer 에이전트: 슬라이드 시각 명세 Markdown 작성
- pptx-builder 스킬: pptxgenjs로 .pptx 파일 자동 생성

---

## 사용자 플로우 상세

### 일일 브리프 자동화
- Step 1. cron 트리거: GitHub Actions schedule (KST 08:00, UTC -9h)로 발동, config.yaml 로드
- Step 2. 멀티소스 수집: 네이버 API, 구글 RSS, DART API, 공고 페이지 비동기 크롤링
- Step 3. 전처리: URL 정규화 + 제목 유사도 기반 중복 제거
- Step 4. LLM 처리: Claude Sonnet 4.6으로 요약·스코어링·분류
- Step 5. 리포트 빌드: 카테고리별 Markdown 리포트 생성
- Step 6. 멀티채널 발송: Slack Webhook, SMTP 이메일, Notion DB, CSV 로그 일괄 발송

### 위클리 브리프
- Step 1. 주간 집계: 금요일 17:00(KST) 자동 트리거, 주간 CSV 로그 집계
- Step 2. 위클리 리포트 생성: 카테고리별 통계 + Top 5 이슈 요약
- Step 3. 발송: Slack + Notion 발송

### 사내 발표 자료 제작
- Step 1. 시각 명세 작성: pptx-spec-writer 에이전트가 슬라이드 구성·데이터 명세 Markdown 작성
- Step 2. PPT 빌드: pptx-builder 스킬이 pptxgenjs로 .pptx 자동 생성 및 검증

---

## 기술 요구사항

### 기술 스택
| 분류 | 선택 | 비고 |
|------|------|------|
| 언어 | Python 3.11 | 크롤링·API 호출·LLM 연동 |
| 주요 패키지 | requests, feedparser, pyyaml, anthropic, python-dotenv, notion-client | pip 설치 |
| PPT 빌드 | pptxgenjs (Node.js) | npm 설치 |
| 스케줄러 | GitHub Actions schedule | KST 08:00 = UTC 23:00 (전날) |
| LLM | Claude API (Sonnet 4.6) | claude-sonnet-4-6 |
| 발송 채널 | Slack Webhook + SMTP + Notion API | 무료 한도 내 운영 |

### 환경 변수 (.env)
| 변수명 | 설명 | 필수 |
|--------|------|:----:|
| NAVER_CLIENT_ID | 네이버 개발자센터 클라이언트 ID | 필수 |
| NAVER_CLIENT_SECRET | 네이버 개발자센터 클라이언트 시크릿 | 필수 |
| DART_API_KEY | DART OpenAPI 키 | 필수 |
| ANTHROPIC_API_KEY | Claude API 키 | 필수 |
| SLACK_WEBHOOK_URL | Slack Incoming Webhook URL | 필수 |
| NOTION_API_KEY | Notion Integration 토큰 | 필수 |
| NOTION_DATABASE_ID | Notion DB 페이지 ID | 필수 |
| SMTP_SERVER | SMTP 서버 주소 (예: smtp.gmail.com) | 필수 |
| SMTP_PORT | SMTP 포트 (기본 587) | 선택 |
| SMTP_USER | 발신자 이메일 | 필수 |
| SMTP_PASSWORD | SMTP 앱 비밀번호 | 필수 |
| MAIL_TO | 수신자 이메일 주소 (쉼표 구분) | 필수 |

### 인증·보안 요건
- 공개 데이터만 수집 (사내 ERP·재무 DB 미사용)
- API Key는 모두 .env로 관리, GitHub Actions Secrets에 등록
- HTML 크롤링은 robots.txt 준수, 공개 페이지만 파싱

### 성능·비용 요건
- 월 LLM API 비용 목표: 15,000원 이하
- API 호출 실패 시 재시도 3회 후 스킵 (전체 실행 중단 없음)
- 월 비용 한도 알람 설정 권장 (3만원)

### MVP 제외 항목 (후속 버전)
- Slack Interactive 피드백 버튼 ("중요/무시" → 스코어링 모델 반영)

---

## 공유자원
| 자원 유형 | 자원명 | 자원 경로 |
|----------|--------|-----------|
| 가이드 | combine-prompt | /Users/choiheeyoung/plugins/dmap/resources/guides/combine-prompt.md |
| 도구 | dart-mcp | /Users/choiheeyoung/plugins/dmap/resources/tools/dart-mcp.md |
| 도구 | email_sender | /Users/choiheeyoung/plugins/dmap/resources/tools/customs/general/email_sender.py |
| 가이드 | pptx-build-guide | /Users/choiheeyoung/plugins/dmap/resources/guides/office/pptx-build-guide.md |
| 템플릿 | pptx-spec-writer-AGENT | /Users/choiheeyoung/plugins/dmap/resources/templates/office/pptx-spec-writer-AGENT.md |
| 템플릿 | pptx-builder-SKILL | /Users/choiheeyoung/plugins/dmap/resources/templates/office/pptx-builder-SKILL.md |
| 샘플 | pptx-build-sample | /Users/choiheeyoung/plugins/dmap/resources/samples/office/pptx-build-sample.js |
| 샘플 | README | /Users/choiheeyoung/plugins/dmap/resources/samples/plugin/README.md |
