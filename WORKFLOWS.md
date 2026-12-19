# Workflow index

Repository: `rac-research-data`. Naming convention adopted 2026-12-18.

Numeric prefixes provide a visual grouping in the GitHub Actions sidebar. Workflow filenames remain stable. This change only updates displayed names; triggers, permissions, inputs, and jobs are unchanged.

| Category | Name | Purpose |
|---|---|---|
| 01 | [🚀 CD – Prepare Catalogue Release (first version)](https://github.com/newyear2006/rac-research-data/actions/workflows/prepare-catalogue-release.yml) | Manual; current workflow prepares the first catalogue release draft; owner publishes. Not a generic updater yet. |
| 01 | [CD - Prepare Catalogue Schema 2 Release](https://github.com/newyear2006/rac-research-data/actions/workflows/prepare-schema2-release.yml) | Manual; exact reviewed candidate, draft only, owner publishes. |
| 02 | [🔨 CI – Integration Tests – Catalogue Updates](https://github.com/newyear2006/rac-research-data/actions/workflows/verify-catalogue-updates.yml) | Manual; pinned toolkit commit; provider and catalogue installation. |
| 02 | [🔨 CI – Integration Tests – Native PowerShell](https://github.com/newyear2006/rac-research-data/actions/workflows/verify-powershell-client.yml) | Manual; pinned toolkit commit; Windows and Ubuntu. |
| 02 | [🔨 CI – Integration Tests – PowerShell Explorer](https://github.com/newyear2006/rac-research-data/actions/workflows/verify-archive-explorer.yml) | Manual; pinned toolkit commit; navigation and research selections. |
| 02 | [🔨 CI – Verify Published Catalogue](https://github.com/newyear2006/rac-research-data/actions/workflows/verify-catalogue-release.yml) | Manual; independent verification of published catalogue. |

## Rules

- 01 CD: explicit publication or release preparation. Production deployment must never be a default test side effect.
- 02 CI: builds and verification; use fixed input versions for reproducibility.
- 03 Data: processing public archive metadata.
- 04 Monitoring: scheduled measurements; keep RAC request limits and existing schedules.
- 05 Backup: reserved; no backup workflow implemented by this patch.
- 06 Maintenance: runtime/dependency checks; no automatic destructive cleanup.
- 07 Lab: experiments; manual by default. Keep paused probes paused.

Keep workflow filenames stable. Check workflow_run filters, status checks, and any external tools using the displayed workflow names before renaming.
