# Independent native PowerShell client tests (preview)

Run the manual workflow `RAC Verify Native PowerShell Client (preview)` on main:
https://github.com/newyear2006/rac-research-data/actions/workflows/verify-powershell-client.yml

Supply the complete trusted commit SHA of the toolkit patch (not `main`). This job executes the selected source code with read-only repository permissions and no user secrets. It downloads the fixed public immutable catalogue release, checks the pinned ZIP and database SHA-256, builds the explicitly pinned SQLite provider with .NET SDK 10, installs the module into an independent temporary module path, runs Pester and compares PowerShell/Python JSON. The database is never committed or uploaded as a test artifact; final SHA-256 is checked. Uploads only public result records and test diagnostics. Existing release verification and publication workflows are unchanged.

No native client validation has been performed in the authoring container. The Windows and Ubuntu results are required to establish compatibility. Failure is intentionally visible; do not treat a partially completed test as success. Use a currently supported PowerShell 7 release (module minimum 7.4). No additional secrets or RAC service requests.
