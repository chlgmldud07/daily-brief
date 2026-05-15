"""URL 정규화 + TF-IDF 유사도 기반 중복 제거"""

import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlparse, urlunparse

import yaml
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def normalize_url(url: str) -> str:
    parsed = urlparse(url)
    normalized = parsed._replace(query="", fragment="")
    return urlunparse(normalized).rstrip("/")


def load_all_items(input_files: list[str]) -> list[dict]:
    all_items = []
    for fpath in input_files:
        try:
            with open(fpath, encoding="utf-8") as f:
                data = json.load(f)
            for key in ("naver_news", "google_news", "dart", "announcements"):
                all_items.extend(data.get(key, []))
        except Exception as e:
            print(f"[WARN] {fpath} 로드 실패: {e}")
    return all_items


def deduplicate(items: list[dict], threshold: float = 0.85) -> list[dict]:
    if not items:
        return []

    # URL 정규화 기반 1차 중복 제거
    seen_urls: set[str] = set()
    url_deduped = []
    for item in items:
        norm = normalize_url(item.get("url", ""))
        if norm and norm not in seen_urls:
            seen_urls.add(norm)
            url_deduped.append(item)

    if len(url_deduped) <= 1:
        return url_deduped

    # TF-IDF 유사도 기반 2차 중복 제거
    titles = [item.get("title", "") for item in url_deduped]
    vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 3))
    try:
        tfidf_matrix = vectorizer.fit_transform(titles)
        sim_matrix = cosine_similarity(tfidf_matrix)
    except Exception:
        return url_deduped

    keep = [True] * len(url_deduped)
    for i in range(len(url_deduped)):
        if not keep[i]:
            continue
        for j in range(i + 1, len(url_deduped)):
            if keep[j] and sim_matrix[i][j] >= threshold:
                keep[j] = False

    return [item for item, k in zip(url_deduped, keep) if k]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", nargs="+", required=True, help="수집 결과 JSON 파일 경로 (공백 구분)")
    parser.add_argument("--config", default="gateway/tools/config.yaml")
    parser.add_argument("--output", required=True)
    args = parser.parse_args()

    with open(args.config) as f:
        config = yaml.safe_load(f)

    threshold = config.get("dedup", {}).get("similarity_threshold", 0.85)
    all_items = load_all_items(args.input)
    before = len(all_items)
    deduped = deduplicate(all_items, threshold)
    after = len(deduped)

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump({"items": deduped, "stats": {"before": before, "after": after}}, f, ensure_ascii=False, indent=2)

    print(f"[OK] 중복 제거 완료: {before}건 → {after}건 → {args.output}")


if __name__ == "__main__":
    main()
