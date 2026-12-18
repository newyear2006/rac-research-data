# RAC Research Data

Versioned public Rockefeller Archive Center (RAC) archival metadata catalogues, SQLite search indexes and independent integration tests. Independent research project, not affiliated with RAC.

Software and catalogue generation: [rac-research-toolkit](https://github.com/newyear2006/rac-research-toolkit). Data source: [RockefellerArchiveCenter/data](https://github.com/RockefellerArchiveCenter/data), released under CC0; see [upstream licensing](https://github.com/RockefellerArchiveCenter/data#licensing). This repository distributes derived metadata, not archival documents or private research data. Upstream metadata licensing does not grant rights to the underlying documents. See the upstream finding aids for access and use conditions.

## First catalogue

`catalogue-2026-12-18-v1` is pinned to source workflow run 50300671455, attempt 1, RAC commit `70e53b6748e7b206585fa25be6c5be265ff9cb5d` and the independently retained SHA-256 of the original report and database. Schema 1; 683,644 searchable rows, including 682,394 components and 1,250 resource descriptions. Two documented XML repairs; 23,083 exact METS/EAD associations. METS association is not a verified current online status.

The first release is prepared as a draft. Do not publish until the workflow succeeds and the asset list is reviewed. Do not replace released assets or reuse release tags. Enable release immutability in repository settings before publication. See [Releases](https://github.com/newyear2006/rac-research-data/releases).

## Setup (repository owner)

Create a fine-grained GitHub PAT with a short expiration, resource owner `newyear2006`, selected repository **rac-research-toolkit** only, Actions **Read-only** (Metadata read is automatic). Add it as an Actions repository secret named `RAC_TOOLKIT_ACTIONS_READ` in **rac-research-data**, never in source code or chat. The token is used only to download the existing run's artifacts; release writing uses the data repository's own `GITHUB_TOKEN` with `contents: write`. Revoke the read token when no longer needed. No new RAC service requests.

Run **RAC Prepare First Catalogue Release** on main. It checks the source run, original report hashes, database manifest and actual DB bytes, schema/counts, signature+FTS query, integrity and foreign keys, and FTS5 external-content consistency on a scratch copy. It packages and verifies assets and creates a draft. The original DB is never modified. The initial workflow is intentionally fixed to the first release, not a generic updater. If a draft exists, the workflow refuses to overwrite it. If upload fails midway, inspect/remove the incomplete draft manually before retrying; do not delete published historical releases.

After enabling immutability and reviewing the successful draft, publish it manually on the Releases page. Run **RAC Verify Published Catalogue** on main. Windows and Ubuntu runners download the public release without a token, verify its checksums and independently inspect SQLite and FTS5. The runners also check out the pinned existing Python CLI from the toolkit repository and compare its full JSON signature result with the original build report. This tests the standalone Python CLI, not an installed Python package or the native PowerShell module. Module installation and Python/PowerShell parity tests are the next toolkit step.

## Assets

- `catalogue.sqlite.zip`: verified original database (uncompressed 1,219,403,776 bytes).
- `catalogue-report.zip`: original report, repair documentation, inventories and dated SVG.
- `schema.sql`: schema exported from the actual DB (DDL, not a data dump).
- `catalogue-manifest.json`: source provenance, baseline counts, hashes, verification results.
- `SHA256SUMS.txt`: release asset hashes.

Use the explicit tag for reproducible research. Keep local databases and personal research notes outside Git. PowerShell 7 is the preferred local interface; Python remains a supported alternative and the build/verification implementation. SQLite/FTS5 and JSON are shared contracts. No Windows PowerShell 5.1 compatibility target. Never infer absence of digitization from absence of a METS link.
