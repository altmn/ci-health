# Verify shared installations and Codex discovery

Run this read-only check from the source revision matching the verified release. Use a private directory outside Git for the extracted ZIP and both exports. Export the complete Codex `skills/list` result with `forceReload: true` for one directory in this checkout and separately for one outside it. Keep disabled rows. Each JSON file must contain one `data` entry with `cwd`, `skills` and `errors`. The JSON-RPC response wrapper is optional.

```sh
python3 -B scripts/verify_installations.py \
  --inventory "$HOME/.local/share/ci-health/standalone.json" \
  --staged "$PRIVATE/unpacked/skills" \
  --project-catalog "$PRIVATE/project.json" \
  --outside-catalog "$PRIVATE/outside.json"
```

The default `before` phase compares installed files to the prior `skill_files` map of `skills/…` names to SHA-256 hashes. The tool resolves `primary_root` and each `linked_roots` entry relative to home. Each linked skill must resolve to the checked shared directory. Staged members must match the release checkout. After updating, refresh both exports and repeat with `--phase after` to compare installed files to the new release.

Exit 0 means all supplied checks passed. Exit 1 indicates a detected problem. Exit 2 indicates incomplete evidence with no detected mismatch. Investigate every non-passing row before replacing files. Link indices start at zero. Each catalog must contain one enabled `ci-health@ci-health-dev` entry per workflow and no standalone entries, including disabled ones.

The tool cannot detect hosts omitted from the inventory or filtering before export. Reconcile actual installations separately and verify live discovery on each host. Keep missing observations unknown.
