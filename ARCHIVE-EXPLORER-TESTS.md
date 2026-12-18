# Independent PowerShell Archive Explorer tests

Manual workflow: https://github.com/newyear2006/rac-research-data/actions/workflows/verify-archive-explorer.yml

Supply a full trusted toolkit commit SHA. Windows and Ubuntu consumer jobs install the immutable public provider and catalogue with the validated update functions, load the module from a fresh module path and run the existing 9 plus new 12 Pester cases. No Python or SDK invocation in the consumer commands. Pester 5.7.1 is installed from PSGallery for tests only. Database is read-only and its pinned SHA-256 is checked at the end. No direct RAC service requests, no automatic publication, no change to the original data release.

Artifacts `rac-explorer-verification-<os>-<run>-<attempt>` contain installation metadata, Pester XML and summary, final database hash. Research selections used in tests are disposable test data and are not uploaded. UI rendering in Out-GridView is a separate manual Windows check. A full catalogue download is needed on each clean runner, not on the user's existing local installation.
