# Setup Skill

> **유형**: Setup (직결형)
> **목적**: API 키 설정, Python 의존성 설치, GitHub Actions Secrets 등록 안내

## 워크플로우

### STEP 1. 환경 진단

```
Read: gateway/tools/.env.example
Bash: python --version
Bash: node --version
```

환경 변수 파일이 없으면 `.env.example`을 복사하여 `gateway/tools/.env`를 생성한다.

### STEP 2. .env 파일 설정 안내

사용자에게 다음 변수를 입력하도록 안내한다:

| 변수명 | 획득 방법 |
|--------|---------|
| NAVER_CLIENT_ID / SECRET | [네이버 개발자센터](https://developers.naver.com) → 애플리케이션 등록 |
| DART_API_KEY | [DART 개발자센터](https://opendart.fss.or.kr) → API 신청 |
| ANTHROPIC_API_KEY | [Anthropic Console](https://console.anthropic.com) |
| SLACK_WEBHOOK_URL | Slack 워크스페이스 → 앱 → Incoming Webhooks |
| NOTION_API_KEY | [Notion Integrations](https://www.notion.so/my-integrations) |
| NOTION_DATABASE_ID | Notion DB 페이지 URL에서 추출 |
| SMTP_USER / PASSWORD | Gmail: 앱 비밀번호 생성 필요 |
| MAIL_TO | 수신자 이메일 (쉼표 구분) |

### STEP 3. Python 의존성 설치

```
Bash: pip install requests feedparser pyyaml anthropic python-dotenv notion-client scikit-learn
```

### STEP 4. Node.js 의존성 설치 (PPT 기능 사용 시)

```
Bash: npm install pptxgenjs
```

### STEP 5. DART 기업코드 설정

config.yaml의 `dart.corp_codes`에 모니터링할 기업코드를 등록한다.
dart-mcp MCP 서버의 `get_corp_code` 도구로 기업코드를 조회할 수 있다.

### STEP 6. GitHub Actions Secrets 등록 안내

GitHub 저장소 → Settings → Secrets and variables → Actions에
`.env` 파일의 모든 변수를 동일한 이름으로 등록한다.

### STEP 7. 파이프라인 테스트 실행

```
Bash: python gateway/tools/daily_runner.py --mode daily
```

오류 없이 완료되면 설정 성공이다.

## 완료 조건

- [ ] `gateway/tools/.env` 파일 생성 완료
- [ ] Python 의존성 설치 완료
- [ ] `gateway/tools/config.yaml`의 키워드·경쟁사·corp_codes 설정
- [ ] 테스트 실행 성공
