# RAC Research Data

**Versioned, reproducible archival metadata for historical research.** This is the data companion to the independent [RAC Research Toolkit](https://github.com/newyear2006/rac-research-toolkit), not an official Rockefeller Archive Center (RAC) repository.

[**Open the Archive Explorer**](https://newyear2006.github.io/rac-research-toolkit/) · [Published catalogue](https://github.com/newyear2006/rac-research-data/releases/tag/catalogue-2026-12-18-v1) · [Toolkit roadmap](https://github.com/newyear2006/rac-research-toolkit/blob/main/ROADMAP.md)

## Licensing

See [mixed licensing](LICENSE.md): RAC metadata and factual derived metadata remain CC0; project-owned software and technical documentation are AGPL-3.0-only with optional separately agreed commercial licensing. Historical media rights remain separate.

## Available now

The first catalogue is **published and immutable**, not a draft. It supports offline metadata research in the browser/PWA, native PowerShell and Python. Users of the browser application do not need to clone this repository. For reproducible research cite the release tag, source commit and database SHA-256.

| Catalogue identity | Value |
|---|---|
| Release | `catalogue-2026-12-18-v1` |
| Source commit | `70e53b6748e7b206585fa25be6c5be265ff9cb5d` |
| Schema | 1 |
| Searchable descriptions | 683,644 (682,394 components and 1,250 resources) |
| METS metadata records | 23,106; 23,083 exact EAD associations |
| Documented XML repairs | 2 |
| ZIP / SQLite bytes | 212,410,397 / 1,219,403,776 |
| SQLite SHA-256 | `9cb902b64b99642937a8a045ef7a4ede6ce36f427add8a036c69f1660fdf5954` |

Source: [RAC public metadata](https://github.com/RockefellerArchiveCenter/data/tree/70e53b6748e7b206585fa25be6c5be265ff9cb5d), upstream CC0. Builder: [toolkit run 50300671455](https://github.com/newyear2006/rac-research-toolkit/actions/runs/50300671455), attempt 1. This is a fixed derived metadata snapshot, not archival document PDFs or current availability. The metadata license does not grant rights to the underlying documents. Consult the archival finding aids for access and use conditions.

## Schema 2 release preparation

The reviewed derivative `catalogue-2026-12-19-v2` is pinned in [manifests/schema2-catalogue.json](manifests/schema2-catalogue.json). The manual [draft preparation workflow](.github/workflows/prepare-schema2-release.yml) uses exact retained artifacts, never rebuilds or overwrites a release, and requires owner review before publishing. See [schema-2 release notes](SCHEMA2-RELEASE-NOTES.md). The first catalogue remains available and immutable.

## Assets

| File | Purpose |
|---|---|
| `catalogue.sqlite.zip` | Verified SQLite database |
| `catalogue-report.zip` | Original report, repairs, inventories and dated graphics |
| `schema.sql` | Actual database schema (DDL) |
| `catalogue-manifest.json` | Provenance, counts, checks and hashes |
| `SHA256SUMS.txt` | Release asset verification |

Use the explicit tag, not a mutable latest pointer, in citations. Keep local databases and private research outside Git. A missing METS association does not establish that the record lacks digital access.

## For developers and maintainers

SQLite/FTS5 and versioned research-selection JSON are shared across clients. PowerShell 7.4+ uses a separately distributed native provider; Python uses SQLite; the PWA uses SQLite WASM/OPFS. Software, builds and the current three-client test live in the toolkit repository. This repository distributes the derived public metadata and runs independent Windows/Linux verification against pinned software commits.

- [Workflow index](WORKFLOWS.md): release preparation and independent checks.
- [PowerShell integration](POWERSHELL-TESTS.md), [catalogue updates](CATALOGUE-UPDATE-TESTS.md), [archive explorer tests](ARCHIVE-EXPLORER-TESTS.md): historical test contracts and setup for the respective pinned commits.
- [Release notes](RELEASE-NOTES.md): retained original release documentation.
- [Current cross-client validation](https://github.com/newyear2006/rac-research-toolkit/actions/runs/50459039057): 11 search cases, six list exchange directions and three tamper rejections passed; database unchanged.

The first-release preparation workflow is deliberately fixed to the original source run; do not rerun it to replace a published tag. A generalized next-release pipeline and switching between two real catalogue versions remain future work. Never replace immutable assets. Review source, hashes, original report and release contents before publishing any future new release. No new RAC service requests are needed for verifying the current public release. The earlier preparation setup remains available in Git history; its short-lived read-only PAT is for owner-operated artifact transfer, not ordinary users. Do not expose credentials or private research.
