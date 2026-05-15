"""Notion DB 적재"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
from notion_client import Client

load_dotenv()

NOTION_API_KEY = os.getenv("NOTION_API_KEY", "")
NOTION_DATABASE_ID = os.getenv("NOTION_DATABASE_ID", "")


def upload_report(report_path: str, date: str) -> bool:
    if not NOTION_API_KEY or not NOTION_DATABASE_ID:
        print("[WARN] NOTION_API_KEY/DATABASE_ID 미설정, 스킵")
        return False

    notion = Client(auth=NOTION_API_KEY)
    report_text = Path(report_path).read_text(encoding="utf-8")

    # 2000자 제한으로 분할
    chunks = [report_text[i:i+2000] for i in range(0, len(report_text), 2000)]
    children = [
        {
            "object": "block",
            "type": "paragraph",
            "paragraph": {
                "rich_text": [{"type": "text", "text": {"content": chunk}}]
            },
        }
        for chunk in chunks[:100]  # Notion API 블록 수 제한
    ]

    for attempt in range(3):
        try:
            notion.pages.create(
                parent={"database_id": NOTION_DATABASE_ID},
                properties={
                    "Name": {
                        "title": [{"text": {"content": f"일일 브리프 {date}"}}]
                    },
                    "Date": {"date": {"start": date}},
                },
                children=children,
            )
            print(f"[OK] Notion 업로드 완료: 일일 브리프 {date}")
            return True
        except Exception as e:
            if attempt == 2:
                print(f"[ERROR] Notion 업로드 실패: {e}")
    return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True)
    parser.add_argument("--date", default=datetime.today().strftime("%Y-%m-%d"))
    args = parser.parse_args()
    success = upload_report(args.report, args.date)
    exit(0 if success else 1)


if __name__ == "__main__":
    main()
