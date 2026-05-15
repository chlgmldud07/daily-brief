# AGENTS.md

## 플러그인 변수 설정
- AI_RUNTIME: Claude Code
- DMAP_PLUGIN_DIR: /Users/choiheeyoung/plugins/dmap
- PLUGIN_DIR: /Users/choiheeyoung/workspace/daily-brief
- PLUGIN_NAME: daily-brief

---

## 팀 구성원

| 에이전트 | 티어 | 역할 | 모델 |
|---------|------|------|------|
| collector | MEDIUM | 멀티소스 비동기 수집 | claude-sonnet-4-6 |
| analyzer | HIGH | LLM 기반 중복 제거·분류 | claude-opus-4-7 |
| reporter | LOW | 리포트 빌드·멀티채널 발송 | claude-haiku-4-5 |
| pptx-spec-writer | MEDIUM | PPT 시각 명세 작성 | claude-sonnet-4-6 |

## 스킬 목록

| 스킬 | 유형 | 명령 |
|------|------|------|
| setup | Setup (직결형) | `/daily-brief:setup` |
| help | Help (직결형) | `/daily-brief:help` |
| daily-brief | Orchestrator (위임형) | `/daily-brief:daily-brief` |
| weekly-brief | Orchestrator (위임형) | `/daily-brief:weekly-brief` |
| generate-pptx | Orchestrator (위임형) | `/daily-brief:generate-pptx` |

## 팀 행동 원칙

1. **SSOT 준수**: 에이전트 역할·워크플로우는 `agents/{name}/AGENT.md`가 유일한 원본. 런타임 어댑터 스텁(.claude/.cursor/.codex/.antigravity)은 직접 편집 금지.
2. **실패 허용 파이프라인**: 단일 소스·채널 실패 시 전체 파이프라인 미중단. 실패는 로그 기록 후 스킵.
3. **비용 제어**: 월 LLM 비용 15,000원 목표. 항목당 0.5초 딜레이 유지.
4. **환각 방지**: LLM 분석 결과에 원문 URL 항상 포함.
5. **robots.txt 준수**: HTML 크롤링은 공개 페이지만, 요청 간 1초 딜레이.
6. **보안**: API 키는 .env 관리, GitHub Actions Secrets 등록. 코드에 하드코딩 금지.

## 공유 자원 경로

| 자원 | 경로 |
|------|------|
| combine-prompt 가이드 | resources/guides/combine-prompt.md |
| call-subagent 가이드 | resources/guides/call-subagent.md |
| pptx 빌드 가이드 | resources/guides/pptx-build-guide.md |
| pptx-spec-writer 템플릿 | resources/templates/office/pptx-spec-writer-AGENT.md |
| pptx-builder 템플릿 | resources/templates/office/pptx-builder-SKILL.md |
| pptx 빌드 샘플 | resources/samples/office/pptx-build-sample.js |
