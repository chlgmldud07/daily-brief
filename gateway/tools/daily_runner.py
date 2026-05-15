"""전체 파이프라인 진입점 — GitHub Actions 및 수동 실행 공용"""

import argparse
import json
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def run(cmd: list[str], label: str) -> tuple[bool, str]:
    """명령을 실행하고 (성공여부, 출력) 반환. 실패해도 예외 미발생."""
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
        if result.returncode == 0:
            print(f"[OK] {label}")
            return True, result.stdout.strip()
        else:
            print(f"[WARN] {label} 실패 (rc={result.returncode}): {result.stderr[:200]}")
            return False, ""
    except Exception as e:
        print(f"[ERROR] {label} 예외: {e}")
        return False, ""


def get_last_output_line(output: str) -> str:
    lines = [l for l in output.strip().split("\n") if l]
    return lines[-1] if lines else ""


def main():
    parser = argparse.ArgumentParser(description="daily-brief 전체 파이프라인 실행")
    parser.add_argument("--date", default=datetime.today().strftime("%Y-%m-%d"))
    parser.add_argument("--mode", default="daily", choices=["daily", "weekly"])
    parser.add_argument("--config", default="gateway/tools/config.yaml")
    args = parser.parse_args()

    date = args.date
    date_nodash = date.replace("-", "")
    config = args.config
    mode = args.mode

    print(f"=== daily-brief 파이프라인 시작: {date} ({mode}) ===")
    results = {"date": date, "mode": mode, "steps": {}}

    # Step 1: 멀티소스 수집
    raw_files = []
    ok1, out1 = run(["python", "gateway/tools/news_collector.py", "--date", date, "--config", config,
                     "--output", f"output/raw/{date_nodash}_news.json"], "뉴스 수집")
    if ok1:
        raw_files.append(f"output/raw/{date_nodash}_news.json")

    ok2, out2 = run(["python", "gateway/tools/dart_collector.py", "--date", date, "--config", config,
                     "--output", f"output/raw/{date_nodash}_dart.json"], "DART 수집")
    if ok2:
        raw_files.append(f"output/raw/{date_nodash}_dart.json")

    ok3, out3 = run(["python", "gateway/tools/announcement_crawler.py", "--date", date, "--config", config,
                     "--output", f"output/raw/{date_nodash}_announcements.json"], "공고 수집")
    if ok3:
        raw_files.append(f"output/raw/{date_nodash}_announcements.json")

    results["steps"]["collect"] = {"ok": bool(raw_files), "files": raw_files}
    if not raw_files:
        print("[FATAL] 수집된 데이터 없음. 파이프라인 중단.")
        sys.exit(1)

    # Step 2: 중복 제거
    dedup_path = f"output/raw/{date_nodash}_deduped.json"
    ok4, _ = run(["python", "gateway/tools/deduplicator.py",
                  "--input"] + raw_files + ["--config", config, "--output", dedup_path], "중복 제거")
    results["steps"]["dedup"] = {"ok": ok4}
    if not ok4:
        print("[FATAL] 중복 제거 실패. 파이프라인 중단.")
        sys.exit(1)

    # Step 3: LLM 분석
    analyzed_path = f"output/raw/{date_nodash}_analyzed.json"
    ok5, _ = run(["python", "gateway/tools/llm_processor.py",
                  "--input", dedup_path, "--config", config, "--output", analyzed_path], "LLM 분석")
    results["steps"]["analyze"] = {"ok": ok5}
    if not ok5:
        print("[FATAL] LLM 분석 실패. 파이프라인 중단.")
        sys.exit(1)

    # Step 4: 리포트 빌드
    ok6, report_out = run(["python", "gateway/tools/report_builder.py",
                           "--input", analyzed_path, "--date", date,
                           "--mode", mode, "--config", config], "리포트 빌드")
    report_path = get_last_output_line(report_out) if ok6 else f"output/reports/{date_nodash}.md"
    results["steps"]["report"] = {"ok": ok6, "path": report_path}

    if ok6 and Path(report_path).exists():
        # Step 5: 멀티채널 발송 (실패해도 계속)
        ok7, _ = run(["python", "gateway/tools/slack_sender.py", "--report", report_path], "Slack 발송")
        ok8, _ = run(["python", "gateway/tools/email_sender.py", "--report", report_path], "이메일 발송")
        ok9, _ = run(["python", "gateway/tools/notion_uploader.py", "--report", report_path,
                      "--date", date], "Notion 업로드")
        results["steps"]["dispatch"] = {"slack": ok7, "email": ok8, "notion": ok9}
    else:
        print("[WARN] 리포트 파일 없음, 발송 스킵")
        results["steps"]["dispatch"] = {"slack": False, "email": False, "notion": False}

    # 결과 저장
    Path("output").mkdir(exist_ok=True)
    summary_path = f"output/{date_nodash}_run_summary.json"
    with open(summary_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)

    print(f"=== 파이프라인 완료: {summary_path} ===")


if __name__ == "__main__":
    main()
