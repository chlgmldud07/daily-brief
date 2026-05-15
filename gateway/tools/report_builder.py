"""Markdown 일일·위클리 리포트 생성 및 CSV 로그 기록"""

import argparse
import csv
import json
from datetime import datetime, timedelta
from pathlib import Path

import yaml


CATEGORIES = ["자사", "경쟁사", "정책", "업계"]


def build_daily_report(items: list[dict], date: str) -> str:
    categorized: dict[str, list[dict]] = {cat: [] for cat in CATEGORIES}
    for item in items:
        cat = item.get("category", "업계")
        if cat in categorized:
            categorized[cat].append(item)

    lines = [f"# 일일 브리프 {date}\n"]
    lines.append(f"> 수집: {len(items)}건 | 생성: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n")

    for cat in CATEGORIES:
        cat_items = sorted(categorized[cat], key=lambda x: x.get("score", 0), reverse=True)
        lines.append(f"\n## {cat} ({len(cat_items)}건)\n")
        if not cat_items:
            lines.append("_해당 없음_\n")
            continue
        for item in cat_items:
            score = item.get("score", 3)
            title = item.get("title", "")
            url = item.get("url", "")
            summary = item.get("summary", "")
            lines.append(f"- **[{score}점]** [{title}]({url})\n  {summary}\n")

    return "\n".join(lines)


def build_weekly_report(daily_dir: str, date: str) -> str:
    date_obj = datetime.strptime(date, "%Y-%m-%d")
    week_items = []
    for i in range(7):
        d = (date_obj - timedelta(days=i)).strftime("%Y%m%d")
        fpath = Path(daily_dir) / f"{d}.md"
        # CSV 로그에서 주간 데이터 집계
        log_path = Path("output/logs") / f"{date_obj.strftime('%Y%m')}.csv"
        if log_path.exists():
            with open(log_path, encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    if row.get("date", "").replace("-", "") in [
                        (date_obj - timedelta(days=j)).strftime("%Y%m%d") for j in range(7)
                    ]:
                        week_items.append(row)

    categorized: dict[str, int] = {cat: 0 for cat in CATEGORIES}
    for row in week_items:
        cat = row.get("category", "업계")
        if cat in categorized:
            categorized[cat] += 1

    lines = [f"# 위클리 브리프 {date}\n"]
    lines.append(f"> 집계 기간: {(date_obj - timedelta(days=6)).strftime('%Y-%m-%d')} ~ {date}\n")
    lines.append("\n## 카테고리별 건수\n")
    for cat, count in categorized.items():
        lines.append(f"- {cat}: {count}건")
    lines.append("\n## Top 5 이슈\n")
    lines.append("_주간 CSV 로그를 집계하여 생성됩니다._\n")
    return "\n".join(lines)


def append_csv_log(items: list[dict], date: str):
    log_dir = Path("output/logs")
    log_dir.mkdir(parents=True, exist_ok=True)
    month = date[:7].replace("-", "")
    log_path = log_dir / f"{month}.csv"
    fieldnames = ["date", "title", "url", "source", "score", "category", "summary"]
    file_exists = log_path.exists()
    with open(log_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        for item in items:
            writer.writerow({
                "date": date,
                "title": item.get("title", "")[:100],
                "url": item.get("url", ""),
                "source": item.get("source", ""),
                "score": item.get("score", 3),
                "category": item.get("category", "업계"),
                "summary": item.get("summary", "")[:200],
            })


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--date", default=datetime.today().strftime("%Y-%m-%d"))
    parser.add_argument("--mode", default="daily", choices=["daily", "weekly"])
    parser.add_argument("--config", default="gateway/tools/config.yaml")
    args = parser.parse_args()

    with open(args.config) as f:
        config = yaml.safe_load(f)

    report_dir = Path(config.get("report", {}).get("output_dir", "output/reports"))
    report_dir.mkdir(parents=True, exist_ok=True)

    if args.mode == "daily":
        with open(args.input, encoding="utf-8") as f:
            data = json.load(f)
        items = data.get("items", [])
        report_md = build_daily_report(items, args.date)
        append_csv_log(items, args.date)
    else:
        daily_dir = str(report_dir)
        report_md = build_weekly_report(daily_dir, args.date)
        items = []

    output_path = report_dir / f"{args.date.replace('-', '')}.md"
    output_path.write_text(report_md, encoding="utf-8")
    print(f"[OK] 리포트 생성 완료: {output_path}")
    print(output_path)


if __name__ == "__main__":
    main()
