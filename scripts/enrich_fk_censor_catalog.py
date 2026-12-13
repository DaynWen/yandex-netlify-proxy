#!/usr/bin/env python3
"""Fetch public Yandex Music metadata for FkCensorData IDs from the local machine.

Uses only Python's standard library. No OAuth token, server, or audio downloads.
Run locally: python3 scripts/enrich_fk_censor_catalog.py
"""
from __future__ import annotations

import argparse
import json
import sys
import time
import urllib.error
import urllib.request
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "fk-censor-catalog.json"
OUTPUT = ROOT / "fk-censor-yandex-metadata.json"
API_URL = "https://api.music.yandex.ru/tracks"


def names(value: Any) -> list[str]:
    result: list[str] = []
    if isinstance(value, str):
        if value.strip():
            result.append(value.strip())
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, str) and item.strip():
                result.append(item.strip())
            elif isinstance(item, dict):
                name = item.get("name") or item.get("title")
                if isinstance(name, str) and name.strip():
                    result.append(name.strip())
    return list(dict.fromkeys(result))


def multipart_body(ids: list[str], boundary: str) -> bytes:
    chunks: list[bytes] = []
    for track_id in ids:
        chunks.extend([
            f"--{boundary}\r\n".encode(),
            b'Content-Disposition: form-data; name="trackIds"\r\n\r\n',
            track_id.encode("ascii"),
            b"\r\n",
        ])
    chunks.append(f"--{boundary}--\r\n".encode())
    return b"".join(chunks)


def fetch_batch(ids: list[str], timeout: int) -> list[dict[str, Any]]:
    boundary = "----FkCensorMetadata" + uuid.uuid4().hex
    body = multipart_body(ids, boundary)
    request = urllib.request.Request(
        API_URL,
        data=body,
        method="POST",
        headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
            "Accept": "application/json",
            "Content-Type": f"multipart/form-data; boundary={boundary}",
            "Origin": "https://music.yandex.ru",
            "Referer": "https://music.yandex.ru/",
            "X-Requested-With": "XMLHttpRequest",
            "X-Retpath-Y": "https://music.yandex.ru/",
            "x-request-id": str(uuid.uuid4()),
            "x-yandex-music-client": "YandexMusicWebNext/1.0.0",
            "x-yandex-music-without-invocation-info": "1",
            "Accept-Language": "ru",
        },
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        payload = json.loads(response.read().decode("utf-8"))
    if isinstance(payload, list):
        return [x for x in payload if isinstance(x, dict)]
    if isinstance(payload, dict):
        result = payload.get("result")
        if isinstance(result, list):
            return [x for x in result if isinstance(x, dict)]
        if isinstance(result, dict):
            tracks = result.get("tracks")
            if isinstance(tracks, list):
                return [x for x in tracks if isinstance(x, dict)]
    raise ValueError(f"Unexpected Yandex API response: {type(payload).__name__}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch-size", type=int, default=40)
    parser.add_argument("--limit", type=int, default=0, help="Test only the first N IDs; 0 means all.")
    parser.add_argument("--timeout", type=int, default=20)
    parser.add_argument("--delay", type=float, default=0.4)
    args = parser.parse_args()

    if not CATALOG.exists():
        raise FileNotFoundError("fk-censor-catalog.json is missing. Run the catalog builder first.")
    if not 1 <= args.batch_size <= 50:
        raise ValueError("--batch-size must be between 1 and 50.")

    catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
    ids = [str(row["id"]) for row in catalog.get("tracks", []) if str(row.get("id", "")).isdigit()]
    if args.limit > 0:
        ids = ids[:args.limit]

    existing: dict[str, Any] = {}
    if OUTPUT.exists():
        old = json.loads(OUTPUT.read_text(encoding="utf-8"))
        if isinstance(old.get("tracks"), dict):
            existing.update(old["tracks"])

    stats = {
        "requestedIds": len(ids),
        "successfulBatches": 0,
        "failedBatches": 0,
        "returnedTracks": 0,
        "filledTitles": 0,
        "filledArtists": 0,
        "filledAlbums": 0,
        "errors": [],
    }
    print(f"Requesting metadata for {len(ids)} Yandex track IDs from this computer.", flush=True)

    for offset in range(0, len(ids), args.batch_size):
        batch = ids[offset:offset + args.batch_size]
        try:
            tracks = fetch_batch(batch, args.timeout)
            stats["successfulBatches"] += 1
            stats["returnedTracks"] += len(tracks)
            for track in tracks:
                track_id = str(track.get("id", ""))
                if not track_id.isdigit():
                    continue
                item = existing.setdefault(track_id, {
                    "title": None, "artists": [], "albumTitles": [], "albumIds": [],
                    "durationMs": None, "source": "yandex_music_public_api",
                })
                title = track.get("title")
                if isinstance(title, str) and title.strip() and not item.get("title"):
                    item["title"] = title.strip()
                    stats["filledTitles"] += 1

                artist_names = names(track.get("artists"))
                if artist_names and not item.get("artists"):
                    item["artists"] = artist_names
                    stats["filledArtists"] += 1

                albums = track.get("albums", [])
                if not albums and isinstance(track.get("album"), dict):
                    albums = [track["album"]]
                if isinstance(albums, list):
                    for album in albums:
                        if not isinstance(album, dict):
                            continue
                        album_id = str(album.get("id", ""))
                        album_title = album.get("title") or album.get("name")
                        added_album = False
                        if album_id.isdigit() and album_id not in item["albumIds"]:
                            item["albumIds"].append(album_id)
                            added_album = True
                        if isinstance(album_title, str) and album_title.strip() and album_title.strip() not in item["albumTitles"]:
                            item["albumTitles"].append(album_title.strip())
                            added_album = True
                        if added_album:
                            stats["filledAlbums"] += 1
                duration = track.get("durationMs")
                if isinstance(duration, (int, float)) and duration > 0:
                    item["durationMs"] = int(duration)
            print(f"{min(offset + len(batch), len(ids))}/{len(ids)} IDs processed; API returned {len(tracks)} tracks.", flush=True)
        except urllib.error.HTTPError as exc:
            detail = exc.read(300).decode("utf-8", errors="replace")
            stats["failedBatches"] += 1
            stats["errors"].append({"offset": offset, "http": exc.code, "detail": detail})
            if exc.code == 451:
                raise RuntimeError(
                    "Yandex returned HTTP 451 from this network too. The endpoint is region-blocked; "
                    "no metadata file was written."
                ) from exc
            print(f"Batch at {offset} failed: HTTP {exc.code} {detail}", file=sys.stderr)
        except Exception as exc:
            stats["failedBatches"] += 1
            stats["errors"].append({"offset": offset, "error": f"{type(exc).__name__}: {exc}"})
            print(f"Batch at {offset} failed: {type(exc).__name__}: {exc}", file=sys.stderr)
        if offset + args.batch_size < len(ids) and args.delay > 0:
            time.sleep(args.delay)

    if stats["successfulBatches"] == 0:
        raise RuntimeError("No metadata batches succeeded. Existing metadata file was left untouched.")

    output = {
        "schemaVersion": 1,
        "source": API_URL,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "stats": stats,
        "tracks": existing,
    }
    OUTPUT.write_text(json.dumps(output, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"Saved {len(existing)} metadata records to {OUTPUT.name}. "
        f"Titles: +{stats['filledTitles']}, artists: +{stats['filledArtists']}, "
        f"albums returned: +{stats['filledAlbums']}.",
        flush=True,
    )


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
