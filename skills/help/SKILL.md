# Help Skill

> **유형**: Help (직결형)
> **목적**: 명령 목록·사용법·Quick Guide 제공

## 명령 목록

| 명령 | 유형 | 설명 |
|------|------|------|
| `/daily-brief:setup` | Setup | API 키 설정, 의존성 설치, GitHub Actions 구성 |
| `/daily-brief:help` | Help | 이 도움말 표시 |
| `/daily-brief:daily-brief` | Orchestrator | 일일 브리프 수동 실행 |
| `/daily-brief:weekly-brief` | Orchestrator | 위클리 브리프 수동 실행 |
| `/daily-brief:generate-pptx` | Orchestrator | 사내 발표 자료(PPT) 생성 |

## Quick Guide

### 처음 설치

```
/daily-brief:setup
```

### 일일 브리프 수동 실행

```
/daily-brief:daily-brief
# 또는 특정 날짜 지정
/daily-brief:daily-brief --date 2026-05-15
```

### 위클리 브리프 수동 실행

```
/daily-brief:weekly-brief
```

### 발표 자료 생성

```
/daily-brief:generate-pptx
# 특정 리포트를 기반으로 PPT 생성
/daily-brief:generate-pptx --source output/reports/20260515.md
```

## 자동화 스케줄

| 시각 (KST) | 동작 |
|-----------|------|
| 매일 08:00 | 일일 브리프 자동 수집·발송 |
| 금요일 17:00 | 위클리 브리프 자동 생성·발송 |

## 에이전트 구성

| 에이전트 | 역할 | 티어 |
|---------|------|------|
| collector | 멀티소스 수집 | MEDIUM |
| analyzer | LLM 분석·분류 | HIGH |
| reporter | 리포트·발송 | LOW |
| pptx-spec-writer | PPT 시각 명세 | MEDIUM |

## 환경 변수 확인

```
/daily-brief:setup
```

설정이 누락된 경우 `/daily-brief:setup`으로 재실행.
