# Daily-Brief Skill

> **유형**: Orchestrator (위임형)
> **목적**: 일일 브리프 파이프라인 수동 실행·모니터링

## 입력 파라미터

| 파라미터 | 설명 | 기본값 |
|---------|------|-------|
| `--date` | 수집 대상 날짜 (YYYY-MM-DD) | 오늘 |
| `--config` | config.yaml 경로 | gateway/tools/config.yaml |

## 워크플로우

### Phase 0. 환경 확인

```
Read: gateway/tools/config.yaml
Read: gateway/tools/.env (존재 여부 확인)
```

환경 변수 미설정 시 사용자에게 `/daily-brief:setup` 실행을 안내하고 중단.

### Phase 1. 멀티소스 수집

`collector` 에이전트에 위임:

```
Agent(
  subagent_type="daily-brief:collector:collector",
  prompt="[config_path, target_date, output_path] 전달하여 수집 실행"
)
```

수집 결과 raw JSON 파일 경로를 받는다.

### Phase 2. 전처리·LLM 분석

`analyzer` 에이전트에 위임:

```
Agent(
  subagent_type="daily-brief:analyzer:analyzer",
  prompt="[raw_data_path, config_path, output_path] 전달하여 분석 실행"
)
```

분석 결과 JSON 파일 경로와 통계를 받는다.

### Phase 3. 리포트 빌드·발송

`reporter` 에이전트에 위임:

```
Agent(
  subagent_type="daily-brief:reporter:reporter",
  prompt="[analyzed_data_path, config_path, report_date, mode=daily] 전달하여 발송 실행"
)
```

### Phase 4. 결과 요약 보고

사용자에게 다음을 보고:
- 수집 건수 (소스별)
- 분석 완료 건수 (카테고리별)
- 발송 채널별 성공/실패
- 리포트 파일 경로

## 대안 실행 (에이전트 없이)

에이전트 호출이 불가한 환경:

```
Bash: python gateway/tools/daily_runner.py --mode daily --date {date}
```

## 완료 조건

- [ ] raw JSON 수집 완료
- [ ] dedup·LLM 분석 완료
- [ ] Markdown 리포트 생성
- [ ] 최소 1개 채널 발송 성공
