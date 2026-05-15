"""네이버 뉴스 API + 구글 뉴스 RSS 비동기 수집"""

import argparse
import asyncio
import json
import os
import urllib.parse
from datetime import datetime
from pathlib import Path

import feedparser
import requests
import yaml
from dotenv import load_dotenv

load_dotenv()

NAVER_CLIENT_ID = os.getenv("NAVER_CLIENT_ID", "")
NAVER_CLIENT_SECRET = os.getenv("NAVER_CLIENT_SECRET", "")


def fetch_naver_news(keyword: str, display: int = 10) -> list[dict]:
    if not NAVER_CLIENT_ID or not NAVER_CLIENT_SECRET:
        print("[WARN] NAVER_CLIENT_ID/SECRET 미설정, 스킵")
        return []
    url = "https://openapi.naver.com/v1/search/news.json"
    headers = {
        "X-Naver-Client-Id": NAVER_CLIENT_ID,
        "X-Naver-Client-Secret": NAVER_CLIENT_SECRET,
    }
    params = {"query": keyword, "display": display, "sort": "date"}
    for attempt in range(3):
        try:
            resp = requests.get(url, headers=headers, params=params, timeout=10)
            resp.raise_for_status()
            items = resp.json().get("items", [])
            return [
                {
                    "title": i["title"].replace("<b>", "").replace("</b>", ""),
                    "url": i["originallink"] or i["link"],
                    "summary": i.get("description", ""),
                    "published_at": i.get("pubDate", ""),
                    "source": "naver_news",
                    "keyword": keyword,
                }
                for i in items
            ]
        except Exception as e:
            if attempt == 2:
                print(f"[ERROR] 네이버 뉴스 '{keyword}' 수집 실패: {e}")
    return []


def fetch_google_news(keyword: str) -> list[dict]:
    encoded = urllib.parse.quote(keyword)
    url = f"https://news.google.com/rss/search?q={encoded}&hl=ko&gl=KR&ceid=KR:ko"
    for attempt in range(3):
        try:
            feed = feedparser.parse(url)
            return [
                {
                    "title": entry.get("title", ""),
                    "url": entry.get("link", ""),
                    "summary": entry.get("summary", ""),
                    "published_at": entry.get("published", ""),
                    "source": "google_news",
                    "keyword": keyword,
                }
                for entry in feed.entries[:10]
            ]
        except Exception as e:
            if attempt == 2:
                print(f"[ERROR] 구글 뉴스 '{keyword}' 수집 실패: {e}")
    return []


async def collect_all(keywords: list[str]) -> dict:
    loop = asyncio.get_event_loop()
    naver_tasks = [loop.run_in_executor(None, fetch_naver_news, kw) for kw in keywords]
    google_tasks = [loop.run_in_executor(None, fetch_google_news, kw) for kw in keywords]
    naver_results = await asyncio.gather(*naver_tasks)
    google_results = await asyncio.gather(*google_tasks)
    naver_items = [item for sublist in naver_results for item in sublist]
    google_items = [item for sublist in google_results for item in sublist]
    return {"naver_news": naver_items, "google_news": google_items}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", default=datetime.today().strftime("%Y-%m-%d"))
    parser.add_argument("--config", default="gateway/tools/config.yaml")
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    with open(args.config) as f:
        config = yaml.safe_load(f)

    keywords = config.get("keywords", [])
    company = config.get("company", {})
    all_keywords = keywords + [company.get("self", "")] + company.get("competitors", [])
    all_keywords = [k for k in all_keywords if k]

    results = asyncio.run(collect_all(all_keywords))

    output_path = args.output or f"output/raw/{args.date.replace('-', '')}_news.json"
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "collected_at": datetime.now().isoformat(),
                "target_date": args.date,
                "naver_news": results["naver_news"],
                "google_news": results["google_news"],
            },
            f,
            ensure_ascii=False,
            indent=2,
        )
    print(f"[OK] 뉴스 수집 완료: 네이버 {len(results['naver_news'])}건, 구글 {len(results['google_news'])}건 → {output_path}")


if __name__ == "__main__":
    main()
