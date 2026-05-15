"""K-Startup·중기부 공고 HTML 파싱 (robots.txt 준수, 공개 페이지만)"""

import argparse
import json
import os
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin

import requests
import yaml
from dotenv import load_dotenv

load_dotenv()

HEADERS = {"User-Agent": "daily-brief-bot/1.0 (+https://github.com/choiheeyoung/daily-brief)"}


def check_robots(base_url: str, path: str) -> bool:
    try:
        robots_url = urljoin(base_url, "/robots.txt")
        resp = requests.get(robots_url, headers=HEADERS, timeout=5)
        if resp.status_code == 200 and "Disallow: " + path in resp.text:
            return False
    except Exception:
        pass
    return True


def fetch_k_startup(url: str) -> list[dict]:
    if not check_robots("https://www.k-startup.go.kr", "/web/contents/bizpbanc-ongoing.do"):
        print("[WARN] K-Startup robots.txt 차단, 스킵")
        return []
    for attempt in range(3):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            # 텍스트 기반 간단 파싱 (BeautifulSoup 의존성 없이)
            items = []
            lines = resp.text.split("\n")
            for line in lines:
                if "bizpbanc" in line.lower() and "title" in line.lower():
                    title = line.strip()[:100]
                    if title:
                        items.append({
                            "title": title,
                            "url": url,
                            "summary": "K-Startup 공고",
                            "published_at": datetime.today().strftime("%Y-%m-%d"),
                            "source": "announcement",
                            "provider": "k-startup",
                        })
            return items[:10]
        except Exception as e:
            if attempt == 2:
                print(f"[ERROR] K-Startup 크롤링 실패: {e}")
            time.sleep(1)
    return []


def fetch_mss(url: str) -> list[dict]:
    if not check_robots("https://www.mss.go.kr", "/site/smba"):
        print("[WARN] 중기부 robots.txt 차단, 스킵")
        return []
    for attempt in range(3):
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            items = []
            lines = resp.text.split("\n")
            for line in lines:
                if "공고" in line and len(line.strip()) > 5:
                    title = line.strip()[:100]
                    if title:
                        items.append({
                            "title": title,
                            "url": url,
                            "summary": "중기부 공고",
                            "published_at": datetime.today().strftime("%Y-%m-%d"),
                            "source": "announcement",
                            "provider": "mss",
                        })
            return items[:10]
        except Exception as e:
            if attempt == 2:
                print(f"[ERROR] 중기부 크롤링 실패: {e}")
            time.sleep(1)
    return []


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", default=datetime.today().strftime("%Y-%m-%d"))
    parser.add_argument("--config", default="gateway/tools/config.yaml")
    parser.add_argument("--output", default=None)
    args = parser.parse_args()

    with open(args.config) as f:
        config = yaml.safe_load(f)

    ann_config = config.get("announcements", {})
    all_items = []

    if ann_config.get("k_startup", {}).get("enabled", True):
        url = ann_config["k_startup"]["url"]
        all_items.extend(fetch_k_startup(url))
        time.sleep(1)  # 폴라이트 딜레이

    if ann_config.get("mss", {}).get("enabled", True):
        url = ann_config["mss"]["url"]
        all_items.extend(fetch_mss(url))

    date_nodash = args.date.replace("-", "")
    output_path = args.output or f"output/raw/{date_nodash}_announcements.json"
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "collected_at": datetime.now().isoformat(),
                "target_date": args.date,
                "announcements": all_items,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )
    print(f"[OK] 공고 수집 완료: {len(all_items)}건 → {output_path}")


if __name__ == "__main__":
    main()
