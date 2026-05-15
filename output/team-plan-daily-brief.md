# 팀 기획서

## 기본 정보
- 플러그인명: daily-brief
- 목표: 대내외 주요 이슈(뉴스·공시·공고)를 매일 자동 수집·요약하여 매일 아침 8:30에 1페이지 리포트로 발송, 수작업 모니터링 시간을 125분→10분으로 단축
- 대상 도메인: IR/PR 업무 자동화
- 대상 사용자: IR/PR팀 인턴·담당자, 팀장·임원

## 핵심기능
- 멀티소스 크롤링: 네이버 뉴스 API, 구글 뉴스 RSS, DART OpenAPI, K-Startup·중기부 공고 페이지를 비동기 수집
- 중복 제거: URL 정규화 + 제목 유사도 기반으로 동일 사건의 복수 기사를 대표 1건으로 통합
- LLM 분석: Claude API로 본문 3~5줄 요약, 중요도 점수(1~5점) 부여, 카테고리 4분류(자사/경쟁사/정책/업계) 자동 태깅
- 리포트 빌드: 분석 결과를 카테고리별 Markdown 일일 리포트 및 금요일 위클리 브리프로 자동 생성
- 멀티채널 발송: Slack Webhook(#ir-daily), SMTP 이메일, Notion DB 적재, CSV 로그 기록
- 피드백 루프: Slack Interactive를 통한 "중요/무시" 클릭 → 다음날 스코어링 모델에 자동 반영

## 사용자 플로우

### 일일 브리프 자동화
- Step 1. cron 트리거: 매일 08:00 GitHub Actions schedule 발동, config.yaml(키워드·경쟁사·소스 목록) 로드
- Step 2. 멀티소스 수집: 네이버 뉴스 API, 구글 뉴스 RSS, DART OpenAPI, 공고 페이지 비동기 크롤링
- Step 3. 전처리: URL 정규화 + 제목 유사도 기반 중복 제거, 대표 기사 통합
- Step 4. LLM 처리: Claude API로 본문 요약·중요도 스코어링·카테고리 4분류
- Step 5. 리포트 빌드: 카테고리별 Markdown 리포트 생성
- Step 6. 멀티채널 발송: Slack Webhook, SMTP 메일, Notion DB, CSV 로그 일괄 발송

### 위클리 브리프
- Step 1. 주간 집계: 금요일 17:00 자동 트리거, 한 주치 일일 리포트 CSV 로그 집계
- Step 2. 위클리 리포트 생성: 카테고리별 통계 + Top 5 이슈 요약 Markdown 생성
- Step 3. 발송: Slack + Notion 발송 (위클리 회의 자료로 활용)

### 사내 발표 자료 제작
- Step 1. 명세 작성: pptx-spec-writer 에이전트가 발표 내용 시각 명세(슬라이드 구성·레이아웃·데이터) Markdown 작성
- Step 2. PPT 빌드: pptx-builder 스킬이 명세를 기반으로 pptxgenjs로 .pptx 파일 자동 생성

## 에이전트 구성

- **collector** (탐색 전문가 / MEDIUM): 멀티소스 데이터 수집 전담
  - **news-crawler**: 네이버 뉴스 API + 구글 뉴스 RSS 비동기 수집 — 키워드별 호출 제한 준수
  - **dart-crawler**: DART OpenAPI 공시 조회 (corp_code 기반 일별 공시 탐색)
  - **announcement-crawler**: K-Startup·중기부 공개 페이지 HTML 파싱 (robots.txt 준수)

- **analyzer** (분석 전문가 / HIGH): LLM 기반 정제·분류 전담
  - **deduplicator**: URL 정규화 + 제목 유사도(Levenshtein/TF-IDF) 기반 중복 제거
  - **llm-processor**: Claude API(Sonnet 4.6) 호출 — 요약·중요도 스코어링·카테고리 4분류, 환각 방지를 위해 원문 링크 병기

- **reporter** (리포트·발송 전문가 / LOW): 산출물 생성 및 채널 발송 전담
  - **report-builder**: 일일 Markdown 리포트 + 위클리 브리프 생성
  - **dispatcher**: Slack Webhook, SMTP 이메일(email_sender), Notion DB API, CSV 로그 적재

- **pptx-spec-writer** (PPT 시각 명세 작성 전문가 / MEDIUM): 사내 발표 자료의 슬라이드 구성·레이아웃·데이터를 시각 명세 Markdown으로 작성 (pptx 2단계 패턴 1단계 담당)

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
