#!/usr/bin/env python3
"""Search FkCensorData lyric files for known lyric fragments within a duration window.

Standard library only. Does not use Yandex Music API or download audio.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import sys
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "fk-censor-catalog.json"
CANDIDATES = ROOT / "fk-censor-155s-candidates.json"
OUTPUT = ROOT / "fk-censor-lyrics-search.json"

DEFAULT_QUERIES = [
    "стены все в баллоне",
    "на районе гасится барыга",
    "нефильтрованное пиво",
    "пацаны собрали водник",
    "моя жизнь как треугольник",
    "понедельник или вторник",
]


def normalize(value: str) -> str:
    value = value.casefold().replace("ё", "е")
    return re.sub(r"[\W_]+", " ", value, flags=re.UNICODE).strip()


def fetch_lyrics(row: dict[str, Any]) -> dict[str, Any]:
    url = row.get("lyricsUrl")
    if not isinstance(url, str) or not url:
        return {"id": row.get("id"), "status": "no_lyrics"}
    if not url.startswith("https://"):
        url = "https://" + url.lstrip("/")
    request = urllib.request.Request(
        url, headers={"User-Agent": "FkCensorLyricsSearch/1.0"}
    )
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            lyrics = response.read().decode("utf-8", errors="replace")
        return {"id": row.get("id"), "status": "ok", "lyrics": lyrics}
    except Exception as exc:
        return {"id": row.get("id"), "status": "error", "error": f"{type(exc).__name__}: {exc}"}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", action="append", default=None, help="Lyric fragment; repeat for alternatives.")
    parser.add_argument("--duration-ms", type=int, default=155000)
    parser.add_argument("--tolerance-ms", type=int, default=5000)
    parser.add_argument("--all", action="store_true", help="Search every catalog entry that has a lyric file.")
    args = parser.parse_args()

    if not CATALOG.exists():
        raise FileNotFoundError(f"Missing {CATALOG.name}; run build_fk_censor_catalog.py first.")
    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    rows = [
        row for row in catalog.get("tracks", [])
        if row.get("lyricsUrl") and (
            args.all or (
                isinstance(row.get("durationMs"), (int, float))
                and abs(int(row["durationMs"]) - args.duration_ms) <= args.tolerance_ms
            )
        )
    ]
    queries = args.query or DEFAULT_QUERIES
    normalized_queries = {q: normalize(q) for q in queries if normalize(q)}
    print(f"Searching lyrics for {len(rows)} tracks; {len(normalized_queries)} query fragments.", flush=True)

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
        for item in pool.map(fetch_lyrics, rows):
            row = next((r for r in rows if r.get("id") == item.get("id")), {})
            if item["status"] != "ok":
                results.append({
                    "id": item.get("id"),
                    "status": item["status"],
                    "error": item.get("error"),
                })
                continue
            plain = re.sub(r"^\s*\[[^\]]+\]\s*", " ", item["lyrics"], flags=re.MULTILINE)
            normalized_lyrics = normalize(plain)
            matches = [q for q, nq in normalized_queries.items() if nq in normalized_lyrics]
            if matches:
                results.append({
                    "id": item["id"],
                    "status": "lyric_match",
                    "title": row.get("title"),
                    "artists": row.get("artists", []),
                    "durationMs": row.get("durationMs"),
                    "storage": row.get("storage"),
                    "audioUrl": row.get("audioUrl"),
                    "matchedQueries": matches,
                    "snippet": plain[:500].strip(),
                })

    output = {
        "schemaVersion": 1,
        "durationMs": None if args.all else args.duration_ms,
        "toleranceMs": None if args.all else args.tolerance_ms,
        "allCatalogLyrics": args.all,
        "queries": list(normalized_queries),
        "candidateCount": len(rows),
        "matches": [r for r in results if r["status"] == "lyric_match"],
        "withoutLyrics": sum(r["status"] == "no_lyrics" for r in results),
        "fetchErrors": [r for r in results if r["status"] == "error"],
    }
    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"Lyric matches: {len(output['matches'])}; "
        f"no lyric file: {output['withoutLyrics']}; "
        f"fetch errors: {len(output['fetchErrors'])}.",
        flush=True,
    )
    print(f"Wrote {OUTPUT.name}.", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
