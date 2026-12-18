# Independent catalogue update / provider verification (preview)

Run only after publishing the immutable provider release in the toolkit repository:
https://github.com/newyear2006/rac-research-toolkit/releases/tag/sqlite-provider-10.0.16-r1

Workflow: https://github.com/newyear2006/rac-research-data/actions/workflows/verify-catalogue-updates.yml

Provide the complete trusted toolkit commit SHA. Windows and Ubuntu x64 jobs use the existing immutable catalogue-2026-12-18-v1 and public provider release. No additional tokens, no SDK/Python installation or invocation in the consumer path. Hosted runners may have these tools installed already. Reports: `rac-catalogue-update-verification-<os>-<run>-<attempt>`.

Checks first provider install and cache, listing, first catalogue install without activation, cached activation, local inventory and read-only validation, known signature, rejection of a modified cached manifest without changing the active marker, and original database SHA-256 after queries. A future second immutable data release will be needed to test real historical version switching. Existing releases and workflows are not altered.
