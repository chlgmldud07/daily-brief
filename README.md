# daily-brief

> IR/PR팀 대내외 주요 이슈를 매일 자동 수집·요약하여 08:30에 1페이지 리포트로 발송하는 DMAP 플러그인

수작업 모니터링 125분 → 10분 단축. 네이버 뉴스·구글 뉴스·DART 공시·정부 공고를 비동기 수집하고,
Claude AI로 요약·중요도 스코어링·카테고리 분류 후 Slack·이메일·Notion으로 멀티채널 발송.

---

## 개요

**주요 기능:**
- 멀티소스 수집: 네이버 뉴스 API, 구글 뉴스 RSS, DART OpenAPI, K-Startup·중기부 공고
- LLM 분석: Claude Sonnet 4.6으로 3~5줄 요약, 중요도 1~5점, 카테고리 4분류(자사/경쟁사/정책/업계)
- 멀티채널 발송: Slack Webhook, SMTP 이메일, Notion DB 적재, CSV 로그
- 자동 스케줄: GitHub Actions (매일 08:00 KST 일일, 금요일 17:00 KST 위클리)
- PPT 생성: 브리프 리포트 기반 사내 발표 자료 자동 생성

---

## 설치

### 사전 요구사항

- [Claude Code](https://claude.com/claude-code) CLI 설치
- Python 3.11+
- Node.js 18+ (PPT 생성 기능 사용 시)

### 플러그인 설치

**방법 1: 마켓플레이스 — GitHub (권장)**

```bash
claude plugin marketplace add choiheeyoung/daily-brief
claude plugin install daily-brief@daily-brief
claude plugin list
```

**방법 2: 로컬 디렉토리**

```bash
claude plugin marketplace add /Users/choiheeyoung/workspace/daily-brief
claude plugin install daily-brief@daily-brief
```

**방법 3: 프로젝트 디렉토리에서만 사용**

```bash
cd /Users/choiheeyoung/workspace/daily-brief
claude --plugin-dir .
```

---

## 사용법

### 초기 설정

```bash
/daily-brief:setup
```

API 키 발급 안내, Python 의존성 설치, config.yaml 설정, GitHub Actions Secrets 등록 안내.

### 일일 브리프 수동 실행

```bash
/daily-brief:daily-brief

# 특정 날짜 지정
/daily-brief:daily-brief --date 2026-05-15
```

### 위클리 브리프 수동 실행

```bash
/daily-brief:weekly-brief
```

### 발표 자료(PPT) 생성

```bash
/daily-brief:generate-pptx

# 특정 리포트 기반
/daily-brief:generate-pptx --source output/reports/20260515.md
```

### 도움말

```bash
/daily-brief:help
```

---

## 설정

### 환경 변수 (.env)

`gateway/tools/.env.example`을 복사하여 `gateway/tools/.env`로 저장 후 입력:

| 변수명 | 설명 | 필수 |
|--------|------|:----:|
| NAVER_CLIENT_ID | 네이버 개발자센터 클라이언트 ID | ✓ |
| NAVER_CLIENT_SECRET | 네이버 개발자센터 시크릿 | ✓ |
| DART_API_KEY | DART OpenAPI 키 | ✓ |
| ANTHROPIC_API_KEY | Claude API 키 | ✓ |
| SLACK_WEBHOOK_URL | Slack Incoming Webhook URL | ✓ |
| NOTION_API_KEY | Notion Integration 토큰 | ✓ |
| NOTION_DATABASE_ID | Notion DB 페이지 ID | ✓ |
| SMTP_SERVER | SMTP 서버 주소 | ✓ |
| SMTP_USER | 발신자 이메일 | ✓ |
| SMTP_PASSWORD | SMTP 앱 비밀번호 | ✓ |
| MAIL_TO | 수신자 이메일 (쉼표 구분) | ✓ |

### 키워드·경쟁사 설정

`gateway/tools/config.yaml`에서 모니터링 대상을 설정:

```yaml
keywords:
  - AI
  - 스타트업

company:
  self: "자사명"
  competitors:
    - "경쟁사A"

dart:
  corp_codes: ["00000000"]  # DART 기업코드
```

---

## 에이전트 구성

```
daily-brief 스킬
  → collector  (MEDIUM) — 네이버·구글·DART·공고 비동기 수집
      → analyzer  (HIGH)  — TF-IDF 중복 제거 + Claude LLM 분석
          → reporter  (LOW)   — Markdown 리포트 생성 + 멀티채널 발송

generate-pptx 스킬
  → pptx-spec-writer  (MEDIUM) — 슬라이드 시각 명세 작성
      → pptxgenjs Build         — .pptx 파일 생성
```

| 에이전트 | 모델 | 역할 |
|---------|------|------|
| collector | claude-sonnet-4-6 | 멀티소스 수집 |
| analyzer | claude-opus-4-7 | LLM 분석·분류 |
| reporter | claude-haiku-4-5 | 리포트·발송 |
| pptx-spec-writer | claude-sonnet-4-6 | PPT 명세 |

---

## 비용 안내

| 항목 | 비용 |
|------|------|
| Claude API (LLM 분석) | 월 ~15,000원 이하 (일 ~500원) |
| 네이버 뉴스 API | 무료 (25,000건/일) |
| DART OpenAPI | 완전 무료 |
| Notion API | 무료 |

---

## 라이선스

MIT © choiheeyoung
