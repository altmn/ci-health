# Security

Report a suspected vulnerability through [GitHub private vulnerability reporting](https://github.com/altmn/ci-health/security/advisories/new). Do not include credentials or private CI records in public issues. If that channel is unavailable, withhold sensitive details until a private channel is established.

The latest published version is supported on a best-effort basis. No response-time commitment is offered. The helper reads remote CI metadata through the authenticated GitHub CLI; use least-privilege access and treat all fetched content as untrusted data. Workflow edits, runner provisioning, and changes to branch rules require appropriate project authorization.

GitHub manages CodeQL through the repository’s default setup. It runs the extended query suite for Python and GitHub Actions on pull requests, updates to `master`, and weekly. GitHub controls the scanner version and schedule. The repository’s validation workflow pins its own actions to commit hashes, uses read-only access and receives monthly Dependabot updates. Review both analysis uploads and open alerts before release.
