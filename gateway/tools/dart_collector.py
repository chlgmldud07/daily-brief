"""DART OpenAPI 공시 수집"""

import argparse
import json
import os
from datetime import datetime
from pathlib import Path

import requests
import yaml
from dotenv import load_dotenv

load_dotenv()

DART_API_KEY = os.getenv("DART_API_KEY", "")
DART_BASE_URL = "https://opendart.fss.or.kr/api"


def fetch_disclosures(corp_code: str, bgn_de: str, end_de: str) -> list[dict]:
    if not DART_API_KEY:
        print("[WARN] DART_API_KEY 미설정, 스킵")
        return []
    url = f"{DART_BASE_URL}/list.json"
    params = {
        "crtfc_key": DART_API_KEY,
        "corp_code": corp_code,
        "bgn_de": bgn_de,
        "end_de": end_de,
        "page_count": 40,
    }
    for attempt in range(3):
        try:
            resp = requests.get(url, params=params, timeout=15)
            resp.raise_for_status()
            data = resp.json()
            if data.get("status") != "000":
                return []
            return [
                {
                    "title": item.get("report_nm", ""),
                    "url": f"https://dart.fss.or.kr/dsaf001/main.do?rcpNo={item.get('rcept_no')}",
                    "summary": f"{item.get('corp_name', '')} - {item.get('report_nm', '')}",
                    "published_at": item.get("rcept_dt", ""),
                    "source": "dart",
                    "corp_code": corp_code,
                    "corp_name": item.get("corp_name", ""),
                }
                for item in data.get("list", [])
            ]
        except Exception as e:
            if attempt == 2:
                print(f"[ERROR] DART 수집 실패 (corp_code={corp_code}): {e}")
    return []


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", default=datetime.today().strftime("%Y-%m-%d"))
    parser.add_argument("--config", default="gateway/tools/config.yaml")
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    with open(args.config) as f:
        config = yaml.safe_load(f)

    corp_codes = config.get("dart", {}).get("corp_codes", [])
    date_nodash = args.date.replace("-", "")
    all_items = []
    for corp_code in corp_codes:
        items = fetch_disclosures(corp_code, date_nodash, date_nodash)
        all_items.extend(items)

    output_path = args.output or f"output/raw/{date_nodash}_dart.json"
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "collected_at": datetime.now().isoformat(),
                "target_date": args.date,
                "dart": all_items,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )
    print(f"[OK] DART 수집 완료: {len(all_items)}건 → {output_path}")


if __name__ == "__main__":
    main()
