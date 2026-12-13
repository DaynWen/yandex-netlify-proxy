# Local Yandex Music metadata enrichment

GitHub-hosted runners receive HTTP 451 from Yandex, so the metadata lookup must be run from a network that can reach Yandex Music.

The enrichment script:
- reads the generated \`fk-censor-catalog.json\`;
- requests metadata for the Yandex track IDs through the public web-client endpoint;
- does not require an OAuth token and does not download audio;
- writes \`fk-censor-yandex-metadata.json\`;
- keeps the fetched metadata separate from the upstream FkCensorData source.

## Run

From the repository folder:

\`\`\`bash
git pull
python3 scripts/enrich_fk_censor_catalog.py --limit 40
\`\`\`

The first command tests one batch. If it succeeds and the output reports returned tracks, run the full catalog:

\`\`\`bash
python3 scripts/enrich_fk_censor_catalog.py
\`\`\`

Then publish the metadata sidecar:

\`\`\`bash
git add fk-censor-yandex-metadata.json
git commit -m "Add Yandex Music metadata"
git push
\`\`\`

GitHub Actions will rebuild the catalog and merge the sidecar into \`fk-censor-catalog.json\`. The upstream FkCensorData data remains the base source; Yandex metadata only fills missing fields.

If the local request also returns HTTP 451, the network is blocked by Yandex and the script deliberately stops without replacing an existing metadata file.
