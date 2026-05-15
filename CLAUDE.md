# CLAUDE.md — daily-brief

## 플러그인 개요

IR/PR팀 대내외 주요 이슈(뉴스·공시·공고)를 매일 자동 수집·요약하여 08:30에 1페이지 리포트를 발송하는 자동화 플러그인.

- **수작업 시간**: 125분 → 10분 단축
- **대상**: IR/PR팀 인턴·담당자, 팀장·임원

## 빠른 시작

```bash
# 1. 의존성 설치 및 환경 설정
/daily-brief:setup

# 2. 일일 브리프 수동 실행
/daily-brief:daily-brief

# 3. 도움말
/daily-brief:help
```

## 스킬 명령

| 명령 | 설명 |
|------|------|
| `/daily-brief:setup` | 초기 설정 (API 키, 의존성 설치) |
| `/daily-brief:help` | 명령 목록·사용법 |
| `/daily-brief:daily-brief` | 일일 브리프 수동 실행 |
| `/daily-brief:weekly-brief` | 위클리 브리프 수동 실행 |
| `/daily-brief:generate-pptx` | 발표 자료 PPT 생성 |

## 자동 스케줄 (GitHub Actions)

| 시각 (KST) | 동작 |
|-----------|------|
| 매일 08:00 | 일일 브리프 자동 실행 |
| 금요일 17:00 | 위클리 브리프 자동 실행 |

## 주요 파일

| 파일 | 설명 |
|------|------|
| `gateway/tools/config.yaml` | 키워드·경쟁사·소스 설정 |
| `gateway/tools/.env` | API 키 환경 변수 |
| `gateway/tools/daily_runner.py` | 파이프라인 진입점 |
| `.github/workflows/daily-brief.yml` | GitHub Actions 워크플로우 |
| `output/reports/` | 생성된 일일 리포트 |
| `output/logs/` | CSV 로그 |

## 에이전트 파이프라인

```
daily-brief 스킬
  → collector  (네이버·구글·DART·공고 수집)
      → analyzer  (중복 제거 + LLM 분석)
          → reporter  (리포트 생성 + Slack/이메일/Notion 발송)

generate-pptx 스킬
  → pptx-spec-writer  (슬라이드 명세 작성)
      → pptxgenjs Build  (.pptx 생성)
```

## 환경 변수 필수 항목

`gateway/tools/.env.example` 참조. 11개 변수 모두 설정 필요.

## 비용 안내

- LLM API: 월 15,000원 이하 목표 (claude-sonnet-4-6 기준 일 ~500원)
- 나머지 API(네이버·DART·Notion): 무료 한도 내 운영
