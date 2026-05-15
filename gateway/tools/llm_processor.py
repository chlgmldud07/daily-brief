"""Claude Sonnet 4.6 요약·스코어링·4분류"""

import argparse
import json
import os
import time
from datetime import datetime
from pathlib import Path

import anthropic
import yaml
from dotenv import load_dotenv

load_dotenv()

MODEL = "claude-sonnet-4-6"
client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY", ""))

SYSTEM_PROMPT = """당신은 IR/PR팀의 뉴스 분석 전문가입니다.
주어진 기사를 분석하여 JSON으로 응답하세요.

응답 형식 (JSON만, 설명 없이):
{
  "summary": "3~5줄 요약",
  "score": 1~5 (중요도: 1=낮음, 5=높음),
  "category": "자사|경쟁사|정책|업계"
}

카테고리 기준:
- 자사: 회사 자체 관련 기사
- 경쟁사: 경쟁사 관련 기사
- 정책: 정부 정책·규제·공고 관련
- 업계: 업계 전반·시장 트렌드 관련"""


def analyze_item(item: dict, company_name: str, competitors: list[str]) -> dict:
    title = item.get("title", "")
    summary = item.get("summary", "")
    url = item.get("url", "")

    user_prompt = f"""회사명: {company_name}
경쟁사: {', '.join(competitors)}

제목: {title}
내용: {summary[:500]}
원문: {url}

위 기사를 분석하세요."""

    for attempt in range(3):
        try:
            resp = client.messages.create(
                model=MODEL,
                max_tokens=300,
                system=SYSTEM_PROMPT,
                messages=[{"role": "user", "content": user_prompt}],
            )
            text = resp.content[0].text.strip()
            # JSON 블록 추출
            if "```" in text:
                text = text.split("```")[1].replace("json", "").strip()
            result = json.loads(text)
            return {
                **item,
                "summary": result.get("summary", summary),
                "score": int(result.get("score", 3)),
                "category": result.get("category", "업계"),
            }
        except Exception as e:
            if attempt == 2:
                print(f"[WARN] LLM 분석 실패 '{title[:30]}': {e}")
            time.sleep(2 ** attempt)

    return {**item, "summary": summary, "score": 3, "category": "업계", "llm_skipped": True}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", default="gateway/tools/config.yaml")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    with open(args.config) as f:
        config = yaml.safe_load(f)

    company_name = config.get("company", {}).get("self", "")
    competitors = config.get("company", {}).get("competitors", [])

    with open(args.input, encoding="utf-8") as f:
        data = json.load(f)

    items = data.get("items", [])
    analyzed = []
    skipped = 0

    for item in items:
        result = analyze_item(item, company_name, competitors)
        analyzed.append(result)
        if result.get("llm_skipped"):
            skipped += 1
        time.sleep(0.5)  # 비용 제어를 위한 딜레이

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(
            {
                "analyzed_at": datetime.now().isoformat(),
                "items": analyzed,
                "stats": {
                    "total": len(analyzed),
                    "skipped_llm": skipped,
                },
            },
            f,
            ensure_ascii=False,
            indent=2,
        )
    print(f"[OK] LLM 분석 완료: {len(analyzed)}건 (스킵 {skipped}건) → {args.output}")


if __name__ == "__main__":
    main()
