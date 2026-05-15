"""Slack Webhook 발송"""

import argparse
import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")


def send_slack(report_path: str) -> bool:
    if not SLACK_WEBHOOK_URL:
        print("[WARN] SLACK_WEBHOOK_URL 미설정, 스킵")
        return False

    report_text = Path(report_path).read_text(encoding="utf-8")
    # Slack 메시지 길이 제한(3000자)에 맞게 자름
    if len(report_text) > 2800:
        report_text = report_text[:2800] + "\n\n_... (전체 리포트는 Notion 참조)_"

    payload = {
        "text": report_text,
        "mrkdwn": True,
    }
    for attempt in range(3):
        try:
            resp = requests.post(SLACK_WEBHOOK_URL, json=payload, timeout=10)
            resp.raise_for_status()
            print(f"[OK] Slack 발송 완료")
            return True
        except Exception as e:
            if attempt == 2:
                print(f"[ERROR] Slack 발송 실패: {e}")
    return False


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--report", required=True)
    args = parser.parse_args()
    success = send_slack(args.report)
    exit(0 if success else 1)


if __name__ == "__main__":
    main()
