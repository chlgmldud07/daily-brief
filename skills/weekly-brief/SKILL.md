# Weekly-Brief Skill

> **유형**: Orchestrator (위임형)
> **목적**: 위클리 브리프 수동 실행 (금요일 17:00 KST 자동 트리거 또는 수동)

## 입력 파라미터

| 파라미터 | 설명 | 기본값 |
|---------|------|-------|
| `--date` | 기준 날짜 (YYYY-MM-DD, 해당 주 금요일) | 오늘 |
| `--config` | config.yaml 경로 | gateway/tools/config.yaml |

## 워크플로우

### Phase 0. 환경 확인

```
Read: gateway/tools/config.yaml
```

### Phase 1. 주간 데이터 집계

`reporter` 에이전트에 위임 (sub_role: report-builder, mode: weekly):

```
Agent(
  subagent_type="daily-brief:reporter:reporter",
  prompt="[mode=weekly, report_date, config_path] 전달하여 주간 집계 실행"
)
```

`output/logs/YYYYMM.csv`에서 해당 주 7일치 데이터를 집계한다.

### Phase 2. 위클리 리포트 생성·발송

위클리 Markdown 리포트를 생성하고 Slack·Notion으로 발송한다.

### Phase 3. 결과 보고

사용자에게 다음을 보고:
- 주간 카테고리별 건수
- Top 5 이슈 요약
- 발송 결과

## 대안 실행

```
Bash: python gateway/tools/daily_runner.py --mode weekly
```

## 완료 조건

- [ ] 주간 CSV 로그 집계 완료
- [ ] 위클리 Markdown 리포트 생성
- [ ] Slack 또는 Notion 발송 성공
