#!/usr/bin/env python3
"""Build a complete metadata catalog from FkCensorData/list_v2.json.

Standard library only. Does not call Yandex or any music API.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
import urllib.request
from collections import Counter
from pathlib import Path
from typing import Any

SOURCE_URL = "https://raw.githubusercontent.com/fcensor-data/FkCensorData/main/list_v2.json"
MIN_AUDIO_IDS = 3000
ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = ROOT / "fk-censor-catalog.json"
OUT_REPORT = ROOT / "fk-censor-report.md"
OUT_UNRESOLVED = ROOT / "fk-censor-unresolved.json"
OUT_CANDIDATES = ROOT / "fk-censor-155s-candidates.json"
TARGET_DURATION_MS = 155000
TARGET_TOLERANCE_MS = 5000


def download_index() -> dict[str, Any]:
    request = urllib.request.Request(
        SOURCE_URL, headers={"User-Agent": "FkCensorCatalogBuilder/1.0"}
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        data = json.loads(response.read().decode("utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("sources"), list):
        raise ValueError("Unexpected list_v2.json format: expected root.sources array")
    return data


def id_string(value: Any) -> str | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (str, int)):
        value = str(value).strip()
        return value if value.isdigit() else None
    return None


def clean_names(value: Any) -> list[str]:
    names: list[str] = []
    if isinstance(value, str):
        if value.strip():
            names.append(value.strip())
    elif isinstance(value, list):
        for item in value:
            if isinstance(item, str) and item.strip():
                names.append(item.strip())
            elif isinstance(item, dict):
                name = item.get("name") or item.get("title")
                if isinstance(name, str) and name.strip():
                    names.append(name.strip())
    elif isinstance(value, dict):
        name = value.get("name") or value.get("title")
        if isinstance(name, str) and name.strip():
            names.append(name.strip())
    return list(dict.fromkeys(names))


def storage_groups(source: dict[str, Any]) -> list[dict[str, Any]]:
    groups = source.get("tracksStorages", [])
    if not isinstance(groups, list):
        return []
    return [
        group for group in groups
        if isinstance(group, dict)
        and isinstance(group.get("trackIds"), list)
        and isinstance(group.get("urlTemplate"), str)
        and "%%" in group["urlTemplate"]
    ]


def extract_track_meta(source: dict[str, Any]) -> dict[str, dict[str, Any]]:
    raw_tracks = source.get("tracks", {})
    result: dict[str, dict[str, Any]] = {}
    if not isinstance(raw_tracks, dict):
        return result
    for raw_id, meta in raw_tracks.items():
        track_id = id_string(raw_id)
        if not track_id or not isinstance(meta, dict):
            continue
        title = meta.get("title") or meta.get("name")
        title = title.strip() if isinstance(title, str) else None
        fck = meta.get("__fckCensor", {})
        lyrics = fck.get("lyrics") if isinstance(fck, dict) else None
        if isinstance(lyrics, str) and lyrics and not lyrics.startswith("http"):
            lyrics = "https://" + lyrics
        result[track_id] = {
            "title": title or None,
            "artists": clean_names(meta.get("artists")),
            "lyricsUrl": lyrics if isinstance(lyrics, str) else None,
        }
    return result


def extract_album_membership(source: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
    albums_raw = source.get("albums", {})
    membership: dict[str, list[dict[str, Any]]] = {}
    if not isinstance(albums_raw, dict):
        return membership

    for raw_album_id, album in albums_raw.items():
        album_id = id_string(raw_album_id)
        if not album_id or not isinstance(album, dict):
            continue
        title = album.get("title") or album.get("name")
        title = title.strip() if isinstance(title, str) else None
        artists = clean_names(album.get("artists"))
        volumes = album.get("volumes", [])
        if not isinstance(volumes, list):
            continue

        for volume_index, volume in enumerate(volumes):
            if not isinstance(volume, list):
                continue
            for position, item in enumerate(volume):
                audio_id = id_string(item.get("id")) if isinstance(item, dict) else id_string(item)
                if not audio_id:
                    continue
                membership.setdefault(audio_id, []).append({
                    "albumId": album_id,
                    "albumTitle": title or None,
                    "albumArtists": artists,
                    "volume": volume_index + 1,
                    "position": position + 1,
                })
    return membership


def build_catalog(data: dict[str, Any]) -> tuple[list[dict[str, Any]], int]:
    by_id: dict[str, dict[str, Any]] = {}
    storage_group_count = 0

    for source in data["sources"]:
        if not isinstance(source, dict):
            continue
        groups = storage_groups(source)
        storage_group_count += len(groups)
        track_meta = extract_track_meta(source)
        album_membership = extract_album_membership(source)

        for group in groups:
            template = group["urlTemplate"]
            match = re.search(r"FkCensorData_(\d+)", template)
            storage = f"FkCensorData_{match.group(1)}" if match else None

            for entry in group["trackIds"]:
                if isinstance(entry, dict):
                    audio_id = id_string(entry.get("id"))
                    duration = entry.get("durationMs")
                    version = entry.get("v")
                else:
                    audio_id = id_string(entry)
                    duration = None
                    version = None
                if not audio_id:
                    continue

                row = by_id.setdefault(audio_id, {
                    "id": audio_id,
                    "storage": storage,
                    "urlTemplate": template,
                    "durationMs": None,
                    "version": None,
                    "title": None,
                    "artists": [],
                    "albumTitles": [],
                    "albumIds": [],
                    "albumPositions": [],
                    "audioUrl": None,
                    "metadataSource": [],
                })

                if row["storage"] != storage and storage:
                    row.setdefault("storageAlternatives", [])
                    if storage not in row["storageAlternatives"]:
                        row["storageAlternatives"].append(storage)

                if isinstance(duration, (int, float)) and duration > 0:
                    row["durationMs"] = int(duration)
                if version is not None:
                    row["version"] = version

                meta = track_meta.get(audio_id, {})
                if meta.get("title"):
                    row["title"] = meta["title"]
                    row["metadataSource"].append("tracks.title")
                if meta.get("artists"):
                    row["artists"] = meta["artists"]
                    row["metadataSource"].append("tracks.artists")
                if meta.get("lyricsUrl"):
                    row["lyricsUrl"] = meta["lyricsUrl"]

                for album in album_membership.get(audio_id, []):
                    if album["albumTitle"] and album["albumTitle"] not in row["albumTitles"]:
                        row["albumTitles"].append(album["albumTitle"])
                    if album["albumId"] not in row["albumIds"]:
                        row["albumIds"].append(album["albumId"])
                    position = {
                        "albumId": album["albumId"],
                        "volume": album["volume"],
                        "position": album["position"],
                    }
                    if position not in row["albumPositions"]:
                        row["albumPositions"].append(position)

                    # Album artist is inherited only when explicitly named in the source.
                    if not row["artists"] and album["albumArtists"]:
                        row["artists"] = album["albumArtists"]
                        row["metadataSource"].append("album.artists")
                    if "album.volumes" not in row["metadataSource"]:
                        row["metadataSource"].append("album.volumes")

                row["metadataSource"] = list(dict.fromkeys(row["metadataSource"]))
                audio_url = template.replace("%%", audio_id)
                if version is not None:
                    audio_url += ("&" if "?" in audio_url else "?") + "v=" + str(version)
                row["audioUrl"] = (
                    audio_url if audio_url.startswith(("http://", "https://"))
                    else "https://" + audio_url
                )

    rows = sorted(by_id.values(), key=lambda row: (len(row["id"]), row["id"]))
    return rows, storage_group_count


def make_report(rows: list[dict[str, Any]], group_count: int, source_fingerprint: str) -> str:
    total = len(rows)
    title_count = sum(bool(row["title"]) for row in rows)
    artist_count = sum(bool(row["artists"]) for row in rows)
    album_count = sum(bool(row["albumTitles"] or row["albumIds"]) for row in rows)
    both_count = sum(bool(row["title"] and row["artists"]) for row in rows)
    counts = Counter(row["storage"] or "Unknown" for row in rows)

    lines = [
        "# FkCensorData catalog report", "",
        f"- Source: {SOURCE_URL}",
        f"- Source SHA-256: `{source_fingerprint}`",
        f"- Total unique audio IDs: **{total}**",
        f"- Records with title: **{title_count}**",
        f"- Records with artist: **{artist_count}**",
        f"- Records linked to album: **{album_count}**",
        f"- Records with both title and artist: **{both_count}**",
        f"- Storage groups: **{group_count}**", "",
        "## Distribution by storage", "",
        "| Storage | Audio IDs |", "|---|---:|",
    ]
    for storage, count in sorted(counts.items()):
        lines.append(f"| {storage} | {count} |")

    lines += ["", "## Examples with incomplete metadata", ""]
    examples = [row for row in rows if not (row["title"] and row["artists"])][:25]
    if not examples:
        lines.append("No incomplete records.")
    else:
        lines += [
            "| Audio ID | Storage | Title | Artists | Album | Duration ms |",
            "|---|---|---|---|---|---:|",
        ]
        for row in examples:
            values = [
                row["id"], row["storage"] or "—", row["title"] or "—",
                ", ".join(row["artists"]) or "—",
                ", ".join(row["albumTitles"]) or "—",
                str(row["durationMs"]) if row["durationMs"] is not None else "—",
            ]
            lines.append("| " + " | ".join(value.replace("|", "/") for value in values) + " |")

    lines += [
        "", "## Interpretation notes", "",
        "- Missing title or artist means the source index does not explicitly provide that field.",
        "- Album artist is inherited only when the album explicitly lists named artists.",
        "- No individual track title is invented from an album title or track position.",
        "- FkCensorData audio IDs are not Spotify Track IDs.", "",
    ]
    return "\n".join(lines)


def apply_yandex_metadata(rows: list[dict[str, Any]]) -> dict[str, int]:
    metadata_path = ROOT / "fk-censor-yandex-metadata.json"
    stats = {"recordsAvailable": 0, "titlesFilled": 0, "artistsFilled": 0, "albumsAdded": 0}
    if not metadata_path.exists():
        return stats
    payload = json.loads(metadata_path.read_text(encoding="utf-8"))
    metadata = payload.get("tracks", {})
    if not isinstance(metadata, dict):
        return stats

    by_id = {row["id"]: row for row in rows}
    for track_id, item in metadata.items():
        row = by_id.get(str(track_id))
        if row is None or not isinstance(item, dict):
            continue
        stats["recordsAvailable"] += 1
        if not row.get("title") and isinstance(item.get("title"), str) and item["title"].strip():
            row["title"] = item["title"].strip()
            stats["titlesFilled"] += 1
        if not row.get("artists") and item.get("artists"):
            row["artists"] = clean_names(item["artists"])
            if row["artists"]:
                stats["artistsFilled"] += 1
        for album_title in item.get("albumTitles", []):
            if isinstance(album_title, str) and album_title.strip() and album_title.strip() not in row["albumTitles"]:
                row["albumTitles"].append(album_title.strip())
                stats["albumsAdded"] += 1
        for album_id in item.get("albumIds", []):
            album_id = id_string(album_id)
            if album_id and album_id not in row["albumIds"]:
                row["albumIds"].append(album_id)
        duration = item.get("durationMs")
        if row.get("durationMs") is None and isinstance(duration, (int, float)) and duration > 0:
            row["durationMs"] = int(duration)
        if "yandex_music.public_api" not in row["metadataSource"]:
            row["metadataSource"].append("yandex_music.public_api")
    return stats


def main() -> None:
    print("Downloading FkCensorData index...", flush=True)
    data = download_index()
    rows, group_count = build_catalog(data)
    yandex_enrichment = apply_yandex_metadata(rows)
    source_fingerprint = hashlib.sha256(
        json.dumps(data, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    ).hexdigest()
    print(f"Found {len(rows)} unique audio IDs in {group_count} storage groups.", flush=True)

    if len(rows) < MIN_AUDIO_IDS:
        raise RuntimeError(
            f"Safety check failed: only {len(rows)} IDs found; "
            f"refusing to write an incomplete catalog (minimum {MIN_AUDIO_IDS})."
        )

    catalog = {
        "schemaVersion": 1,
        "source": SOURCE_URL,
        "sourceSha256": source_fingerprint,
        "totalAudioIds": len(rows),
        "metadataEnrichment": yandex_enrichment,
        "tracks": rows,
    }
    unresolved = [row for row in rows if not (row["title"] and row["artists"])]
    tracks_with_lyrics = sum(bool(row.get("lyricsUrl")) for row in rows)
    candidates = [
        row for row in rows
        if isinstance(row.get("durationMs"), (int, float))
        and abs(int(row["durationMs"]) - TARGET_DURATION_MS) <= TARGET_TOLERANCE_MS
    ]
    audit = {
        "schemaVersion": 1,
        "sourceSha256": source_fingerprint,
        "description": "Records missing title or artist. No metadata is guessed.",
        "count": len(unresolved),
        "tracks": unresolved,
    }
    candidate_data = {
        "schemaVersion": 1,
        "targetDurationMs": TARGET_DURATION_MS,
        "toleranceMs": TARGET_TOLERANCE_MS,
        "sourceSha256": source_fingerprint,
        "description": "Duration-only candidates for verification; these are NOT confirmed matches.",
        "count": len(candidates),
        "tracks": sorted(candidates, key=lambda row: abs(int(row["durationMs"]) - TARGET_DURATION_MS)),
    }

    OUT_JSON.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_UNRESOLVED.write_text(json.dumps(audit, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    OUT_CANDIDATES.write_text(json.dumps(candidate_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    report = make_report(rows, group_count, source_fingerprint)
    report += (
        "\n\n## Metadata audit\n\n"
        f"- Records missing title or artist: **{len(unresolved)}**\n"
        f"- Records with linked lyric files: **{tracks_with_lyrics}**\n"
        f"- Local Yandex metadata records available: **{yandex_enrichment['recordsAvailable']}**\n"
        f"- Additional titles filled: **{yandex_enrichment['titlesFilled']}**; artists filled: **{yandex_enrichment['artistsFilled']}**\n"
        f"- Additional album links: **{yandex_enrichment['albumsAdded']}**\n"
        f"- Duration-only candidates around 2:35 (150–160 sec): **{len(candidates)}**\n"

        "- Duration candidates are not verified matches.\n"
    )
    OUT_REPORT.write_text(report, encoding="utf-8")
    print(f"Wrote catalog, report, {len(unresolved)} unresolved rows and {len(candidates)} duration candidates.", flush=True)


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise
