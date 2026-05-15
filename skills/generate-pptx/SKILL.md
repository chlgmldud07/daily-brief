# Generate-PPTX Skill

> **유형**: Orchestrator (위임형)
> **목적**: 일일/위클리 브리프 기반 사내 발표 자료(.pptx) 자동 생성

## 입력 파라미터

| 파라미터 | 설명 | 기본값 |
|---------|------|-------|
| `--source` | 기반 리포트 경로 | output/reports/{오늘날짜}.md |
| `--audience` | 대상 청중 | 팀장·임원 |
| `--slides` | 목표 슬라이드 수 | 10~15장 |
| `--output` | 출력 디렉토리 | output/pptx/{날짜}/ |

## 워크플로우

### Phase 1. 시각 명세 작성

`pptx-spec-writer` 에이전트에 위임:

```
Agent(
  subagent_type="daily-brief:pptx-spec-writer:pptx-spec-writer",
  prompt="""
    content_source_path: {source}
    guide_path: resources/guides/pptx-build-guide.md
    audience: {audience}
    slide_count: {slides}
    output_path: {output}/spec.md
  """
)
```

`spec.md` 파일 경로와 메타정보(슬라이드 수·패턴 분포)를 받는다.

### Phase 2. pptx-build-guide 로드

```
Read: resources/guides/pptx-build-guide.md
Read: resources/samples/office/pptx-build-sample.js
```

빌드 가이드의 컬러 팔레트·타이포그래피·레이아웃 규칙을 숙지한다.

### Phase 3. Build Script 작성

`spec.md`와 `pptx-build-guide.md`를 기반으로 `{output}/build.js`를 생성한다:

```
Write: {output}/build.js
```

pptxgenjs API를 사용하여 슬라이드를 생성하는 Node.js 스크립트.
출력 파일명: `{output}/daily-brief-{날짜}.pptx`

### Phase 4. Build 실행

```
Bash: node {output}/build.js
```

### Phase 5. 파일 검증

```
Bash: ls -lh {output}/*.pptx
```

- 파일 크기 > 0 확인
- 예상 슬라이드 수와 일치 여부 확인

### Phase 6. 결과 보고

사용자에게 다음을 보고:
- 생성된 .pptx 파일 경로
- 슬라이드 수
- 패턴 분포 (A~F)

## 완료 조건

- [ ] `spec.md` 생성 완료
- [ ] `build.js` 생성 완료
- [ ] `.pptx` 파일 생성 및 크기 > 0 확인
- [ ] 슬라이드 수가 목표 범위 내
