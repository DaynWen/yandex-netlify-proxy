# Yandex Music Metadata Proxy & FkCensorData Catalog

A small toolkit for the **Uncensor Alts** Spotify / Spicetify extension.

This repository has two related parts:

1. A Netlify Function that forwards track-search requests to Yandex Music.
2. A generated metadata catalog built from the public FkCensorData index, with optional Yandex Music metadata enrichment.

It does **not** download, store, or stream audio. The catalog contains metadata and source references, not audio files.

## What it does

### Yandex Music search proxy

The Netlify Function exposes a narrow search endpoint:

```text
GET /.netlify/functions/yandex-search?text=ARTIST%20TRACK
```

It forwards the query to Yandex Music's public search endpoint with track-search parameters and returns the JSON response.

The function:
- accepts GET requests and CORS preflight OPTIONS requests;
- requires a non-empty query of up to 200 characters;
- uses a 12-second upstream timeout;
- returns HTTP 400 for invalid input, 405 for unsupported methods, and 502 when Yandex cannot be reached or returns an error;
- does not accept arbitrary target URLs, so it is not a general-purpose proxy.

### FkCensorData catalog

The catalog builder reads the public `FkCensorData/list_v2.json` index and generates a normalized catalog of unique audio IDs, storage information, durations, titles, artists, album links, and lyric-file URLs where available.

The builder also produces:
- `fk-censor-report.md`: catalog statistics and metadata audit;
- `fk-censor-unresolved.json`: records still missing a title or artist;
- `fk-censor-155s-candidates.json`: tracks near 2:35, for investigation only.

Missing metadata is not guessed. Duration-only candidates are not confirmed matches, and FkCensorData audio IDs are not Spotify Track IDs.

### Optional Yandex metadata enrichment

A separate local script requests metadata for catalog IDs from Yandex Music and writes it to `fk-censor-yandex-metadata.json`.

The catalog builder can merge this sidecar into the generated catalog. Existing source metadata takes priority; Yandex data fills missing fields rather than replacing known values.

The enrichment script uses Python's standard library. It does not require an OAuth token and does not download audio.

## Repository layout

| Path | Purpose |
| --- | --- |
| `netlify/functions/yandex-search.mjs` | Server-side Yandex Music search proxy |
| `netlify.toml` | Netlify build and Functions configuration |
| `public/` | Static publish directory |
| `scripts/build_fk_censor_catalog.py` | Build the FkCensorData catalog and audit files |
| `scripts/enrich_fk_censor_catalog.py` | Fetch Yandex metadata locally |
| `scripts/build_yandex_index.py` | Earlier standalone Yandex index builder |
| `fk-censor-catalog.json` | Generated catalog |
| `fk-censor-yandex-metadata.json` | Optional Yandex metadata sidecar |
| `fk-censor-report.md` | Generated catalog report |
| `fk-censor-unresolved.json` | Records with incomplete metadata |
| `fk-censor-155s-candidates.json` | Duration-based candidates, not verified matches |
| `FKCENSOR-METADATA.md` | Detailed local enrichment instructions |

Generated JSON files are data artifacts. The scripts are the reproducible source for rebuilding them.

## Deploy the search proxy

1. Import this repository into [Netlify](https://www.netlify.com/).
2. Use these build settings:

   - **Build command:** leave empty
   - **Publish directory:** `public`
   - **Functions directory:** `netlify/functions`

   These paths are also configured in `netlify.toml`.
3. Deploy the site.

Test the deployed endpoint:

```text
https://YOUR-SITE.netlify.app/.netlify/functions/yandex-search?text=GUF%20Ice%20Baby
```

A successful request returns Yandex Music JSON. If the response contains `upstreamStatus`, the function reached Yandex but Yandex rejected or failed the request.

## Connect it to Uncensor Alts

Set the proxy base URL in the extension:

```js
const YANDEX_PROXY_URL =
  "https://YOUR-SITE.netlify.app/.netlify/functions/yandex-search?text=";
```

Build the request using an encoded search query:

```js
const url = YANDEX_PROXY_URL + encodeURIComponent(query);
```

The function adds the Yandex search parameters itself. Do not append the old `type`, `page`, or `nocorrect` parameters to the proxy URL.

Replace `YOUR-SITE` with the actual Netlify site name. The extension must parse the returned JSON using the response structure expected by its current implementation.

## Build the FkCensorData catalog

Requirements: Python 3.9+ (standard library only).

From the repository root:

```bash
python3 scripts/build_fk_censor_catalog.py
```

The script downloads the upstream FkCensorData index and regenerates the catalog, report, unresolved-record list, and duration candidates.

A safety check refuses to overwrite the generated files if fewer than 3,000 unique audio IDs are found. This helps avoid replacing a complete catalog with an unexpectedly incomplete upstream response.

If `fk-censor-yandex-metadata.json` exists, its metadata is merged into missing catalog fields during the build.

## Enrich metadata from your local machine

GitHub-hosted runners may receive HTTP 451 from Yandex. Run enrichment from a local network that can access Yandex Music.

First test a small batch:

```bash
python3 scripts/enrich_fk_censor_catalog.py --limit 40
```

If the test succeeds, fetch metadata for the full catalog:

```bash
python3 scripts/enrich_fk_censor_catalog.py
```

Useful options:

| Option | Default | Description |
| --- | ---: | --- |
| `--limit N` | `0` | Process only the first N IDs; 0 means all |
| `--batch-size N` | `40` | IDs per request; allowed range is 1–50 |
| `--timeout N` | `20` | Request timeout in seconds |
| `--delay N` | `0.4` | Delay between batches |

The script preserves an existing metadata file if no batch succeeds. If Yandex returns HTTP 451, it stops without writing a replacement file.

After a successful run, review and commit the sidecar:

```bash
git add fk-censor-yandex-metadata.json
git commit -m "Update Yandex Music metadata"
git push
```

The repository's catalog workflow can then rebuild the catalog using the committed sidecar. The upstream FkCensorData index remains the base source.

For the full enrichment notes, see [FKCENSOR-METADATA.md](FKCENSOR-METADATA.md).

## Important limitations

- The search endpoint is public and currently has **no authentication or rate limiting**. Anyone who knows its URL can send search requests through it. Do not treat it as a private service.
- It is deliberately restricted to Yandex Music search. Do not turn it into an arbitrary URL proxy.
- Availability depends on Netlify and Yandex Music. Yandex may block requests by region, network, or policy.
- The proxy does not make audio available and does not bypass Spotify playback restrictions.
- Metadata matches must be verified by the extension. Similar titles, artists, or durations alone are not proof that two tracks are identical.

## Data sources

- [FkCensorData source index](https://raw.githubusercontent.com/fcensor-data/FkCensorData/main/list_v2.json)
- [Yandex Music](https://music.yandex.ru/)
- [Netlify Functions documentation](https://docs.netlify.com/functions/overview/)

