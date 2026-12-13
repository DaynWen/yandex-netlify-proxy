#!/usr/bin/env python3
"""Build a static Yandex metadata index for IDs already present in FkCensorData."""
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

DB_URL = "https://raw.githubusercontent.com/fcensor-data/FkCensorData/main/list_v2.json"
API_URL = "https://api.music.yandex.ru/tracks"
OUT = Path("yandex-index.json")
BATCH_SIZE = 80

HEADERS = {
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0 Safari/537.36",
    "Accept": "application/json",
    "Origin": "https://music.yandex.ru",
    "Referer": "https://music.yandex.ru/",
    "X-Requested-With": "XMLHttpRequest",
    "x-yandex-music-client": "YandexMusicWebNext/1.0.0",
    "X-Retpath-Y": "https://music.yandex.ru/",
    "x-yandex-music-without-invocation-info": "1",
}


def extract_ids(database):
    ids = set()
    for source in database.get("sources", []):
        storages = source.get("tracksStorages", [])
        if isinstance(storages, dict):
            storages = list(storages.values())
        for storage in storages:
            tracks = storage.get("tracks", {})
            if isinstance(tracks, dict):
                ids.update(str(k) for k in tracks.keys() if str(k).isdigit())
            for item in storage.get("trackIds", []) or []:
                value = item.get("id") if isinstance(item, dict) else item
                if value is not None and str(value).isdigit():
                    ids.add(str(value))
    return sorted(ids)


def artist_names(track):
    result = []
    for artist in track.get("artists", []) or []:
        if isinstance(artist, str):
            name = artist
        elif isinstance(artist, dict):
            name = artist.get("name") or artist.get("title") or ""
        else:
            name = ""
        if name and name not in result:
            result.append(name)
    return result


def fetch_batch(session, ids):
    files = [("trackIds", (None, track_id)) for track_id in ids]
    for attempt in range(4):
        try:
            response = session.post(API_URL, headers=HEADERS, files=files, timeout=30)
            if response.status_code in (429, 500, 502, 503, 504):
                raise requests.HTTPError(f"HTTP {response.status_code}")
            response.raise_for_status()
            payload = response.json()
            if isinstance(payload, dict):
                payload = payload.get("result", payload.get("tracks", []))
            if not isinstance(payload, list):
                raise ValueError(f"Unexpected /tracks response: {type(payload).__name__}")
            return payload
        except Exception as exc:
            if attempt == 3:
                raise
            wait = 2 ** attempt
            print(f"Batch failed ({exc}); retrying in {wait}s", flush=True)
            time.sleep(wait)


def main():
    session = requests.Session()
    print("Downloading FkCensorData index…", flush=True)
    response = session.get(DB_URL, timeout=60)
    response.raise_for_status()
    database = response.json()
    ids = extract_ids(database)
    print(f"Found {len(ids)} audio IDs in FkCensorData", flush=True)

    records = {}
    for offset in range(0, len(ids), BATCH_SIZE):
        batch = ids[offset:offset + BATCH_SIZE]
        tracks = fetch_batch(session, batch)
        for track in tracks:
            if not isinstance(track, dict) or track.get("id") is None:
                continue
            track_id = str(track["id"])
            if track_id not in ids:
                continue
            title = track.get("title") or track.get("name")
            artists = artist_names(track)
            if not title or not artists:
                continue
            records[track_id] = {
                "id": track_id,
                "title": str(title),
                "artists": artists,
                "durationMs": int(track.get("durationMs") or 0),
                "album": (track.get("albums") or [{}])[0].get("title", "") if isinstance(track.get("albums"), list) else "",
            }
        done = min(offset + len(batch), len(ids))
        print(f"Processed {done}/{len(ids)} IDs; metadata records: {len(records)}", flush=True)
        time.sleep(0.15)

    if not records:
        raise RuntimeError("Yandex returned zero usable metadata records; refusing to overwrite the previous index")

    output = {
        "schemaVersion": 1,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "source": "Yandex Music metadata for IDs present in FkCensorData",
        "trackCount": len(records),
        "tracks": list(records.values()),
    }
    OUT.write_text(json.dumps(output, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(f"Wrote {OUT} with {len(records)} metadata records", flush=True)


if __name__ == "__main__":
    main()
