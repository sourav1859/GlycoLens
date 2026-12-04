# Provider operations audit and managed recovery preparation

Date: December 4, 2026. Status: **READ-ONLY AUDIT AND PREPARATION COMPLETE; FULL/OFF-DEVICE RECOVERY NOT EXECUTED**. Chrome is deferred at the user's request.

This increment completes the suggested first two steps: inspect provider capabilities and prepare a complete recovery inventory/runbook. It does not provision a target, enable a paid feature, export account records, copy secrets, change configuration, widen a pilot or restore the active project. [Sanitized receipt](../testing/provider-recovery-readiness-validation.json), [scope manifest](../../config/managed-recovery-scope.json), [preparation validation](../testing/managed-recovery-preparation-validation.json), [runbook](../tooling/managed-project-recovery.md).

## Actual provider findings

The connected project is the existing dedicated GlycoLens development target, ACTIVE_HEALTHY, Free plan, PostgreSQL release 17.11.0.018 (SQL server version 17.11). One project is visible through the connector; zero preview branches and zero Edge Functions are returned. No separate approved restore target is identified. This visibility does not prove the user owns no other project elsewhere.

| Measured item | Observed value | Interpretation |
|---|---:|---|
| Current database size | 298,596,019 bytes | Database data/index size; not total filesystem use |
| Relations counted by application guard | 286,056,448 bytes | Recomputed with the same existing relation-selection rule |
| Pending reservations | 4,194,304 bytes | Existing pending work retained; nothing invalidated/deleted |
| Application reserve / threshold | 100,000,000 / 400,000,000 bytes | Existing policy unchanged |
| Additional application budget | **9,749,248 bytes** | About 9.75 MB decimal; the binding app budget is much smaller than disk free space |
| Provider `/data` filesystem size | 2,077,073,408 bytes | Actual metrics observation, not an inferred plan allocation |
| Provider `/data` free / available | 1,573,703,680 / **1,452,068,864 bytes** | Available is the relevant unprivileged space; do not interchange it with free |
| Filesystem read-only / device error | 0 / 0 | Neither reported at capture |
| PostgreSQL data directory | `/data/pgdata` | Correlates the data mount with the SQL configuration |
| WAL directory | **134,218,128 bytes** | SQL aggregate; no WAL file contents/names returned |
| Metrics WAL value | 128.00038146972656 MiB | Converts to the SQL byte count exactly |

The Metrics API returned HTTP 200 at 21:02:37 UTC; the final read-only SQL snapshot is 21:05:15 UTC. They are separate point-in-time observations, not one atomic cross-service capture. Sizes can change. Filesystem capacity is now measured rather than unavailable. It is not a guarantee for future writes, a historical pre-write check, permission to retain new data, or a reason to relax the stricter app budget. Recheck immediately before any retained-write/capture rollout. The current audit performs no retained pilot write, so original full-case statuses are not promoted by this snapshot alone.

The existing capacity helper previously accepted any filesystem availability metric. It now requires a complete, unique `/data` size/free/available/read-only/device-error set, finite nonnegative values, valid available <= free <= size ordering and no reported read-only/device error. Root-only, conflicting, missing and nonfinite metrics fail closed. [Assessor](../../scripts/validation/provider_capacity.py), [read-only probe](../../scripts/validation/check_dexcom_forecast_capacity.py).

The [provider documentation](https://supabase.com/docs/guides/platform/database-size) distinguishes database quota from physical disk/WAL use. No cleanup, vacuum, WAL setting, quota or guard change was made. Provider [Metrics API](https://supabase.com/docs/guides/observability/metrics) access used the existing private configuration and returned only allowlisted aggregates; secret values were never emitted.

## Recovery inventory

| Component | Observed scope | Recovery gap |
|---|---|---|
| Database/schema | 33 recorded migrations; `public`, `private`, three catalog schemas and managed/service schemas exist | Current authored comparison dump covers six migrations, not a complete managed database export |
| Auth | Two users / three sessions, aggregate counts only | Hosted Auth/email/redirect settings, session revocation/reissue and real managed recovery remain unverified |
| Supabase Storage | Zero buckets / zero objects | No object bytes at this checkpoint; reinventory before capture, preserve settings if introduced |
| Realtime | One publication | Capture publication and hosted service settings; do not assume a database dump restores all service configuration |
| Dexcom | One encrypted credential row / one referenced key identifier | Database box and application keyring are separate assets; no real token decrypted/refreshed in this audit |
| Local key backup | Existing user-approved copy matches current active keyring and decrypts an authored oracle | On this computer only; does not prove all historical stored credentials or off-device recovery |
| Simulation/source assets | Local metadata: 28 files / 442,298 bytes; database has ten source sessions | Capture actual mounted runtime files consistently and reconcile IDs/hashes/deletions; counts do not prove a one-to-one or complete match |
| Serving models/cache | Native bundle: four files / 558,515 bytes; Chronos cache: eight files / 1,800,832,040 bytes | Metadata does not prove backup integrity/off-device availability; preserve manifests/weights/build dependencies |
| Quarantine models | 49 files / 3,284,288 bytes | Separate research reproducibility scope; not an application serving dependency or substitute |
| Supabase Vault | Zero secret rows; pgcrypto and supabase_vault observed, no pgsodium in the queried installed set | Platform-root-key handling is conditional on actual use at capture; no root key was requested |
| Deletion cleanup | Zero pending source-file cleanup jobs | Post-backup deletion reconciliation remains a design/release requirement, not proven by an empty current queue |

The metadata-only local tool returns configuration **presence**, file counts and byte totals; it does not return filenames, data contents or secret values. It rejects redirected roots, skips redirected descendants and fails on traversal errors. Local `.env` presence is not an encrypted configuration export. Current local configuration has app/provider access but no `SUPABASE_ACCESS_TOKEN`, `SUPABASE_DB_URL` or `DATABASE_URL` in the checked environment. This does not rule out separately held credentials or another backup location. [Inventory tool](../../scripts/validation/inventory_local_recovery.py).

## Backup and settings access

The connected provider tools expose project/schema metadata but no complete backup catalogue or hosted-settings export. The installed Supabase CLI is **2.31.4**. Its discovered `backups list --project-ref ... --output json` command was attempted once, read-only: **AUTHENTICATION_REQUIRED**. Raw output was discarded; no login, token retrieval or backup download was attempted. Therefore backup count, retention and PITR availability for this project are **unverified**, not zero.

The installed CLI's `config` command exposes push, not a read-settings export. No configuration push was used as an inventory technique. The current CLI's dump flags differ from current web examples, so the runbook requires version-matched command review before export. No upgrade, link change, password reset or debug/dry-run credential output was performed.

The Free plan alone is not evidence that a usable recoverable snapshot exists. Official [backup guidance](https://supabase.com/docs/guides/platform/backups) recommends Free-plan exports/off-site copies and notes that database backups exclude Storage object contents. The current [logical restore guide](https://supabase.com/docs/guides/platform/migrating-within-supabase/backup-restore) separately identifies Auth/API keys, Storage, Realtime, database/integration settings and encryption prerequisites. This audit does not infer them from migration files or the existing local fixture.

## Delivered preparation and validation

All 33 remote/local migration version identifiers match; this is not proof of migration-body or arbitrary schema equivalence.

The eleven-component scope manifest records every required component, its observed state and exact dependency. It cannot be marked complete by removing an unavailable component, making it optional, changing a local check to PASS or claiming an unexecuted copy/restore. The preparation command deliberately reports `transfer_ready=false`, `restore_ready=false` and `recovery_complete=false`.

**21 focused tests PASS**: filesystem metric completeness/ambiguity/finite bounds/root-versus-data/error flags; application reserve/pending/exact-limit/+1; metadata-only file inventory; and missing/promoted/optional/unexecuted recovery-component rejection. The combined new and retained local operational/source-contract suite is **57 PASS**. Existing local-key authored recovery also passes. The two new commands below produce only metadata or preparation evidence:

```text
python -m scripts.validation.inventory_local_recovery
python -m scripts.validation.check_dexcom_forecast_capacity
python -m scripts.validation.validate_recovery_preparation
python -m pytest tests/research/test_provider_recovery_preparation.py -q -p no:cacheprovider
```

The runbook sequences consistent capture, encrypted off-device sealing/readback, separate managed target, Auth/ownership/result/file/key checks, deleted-account reconciliation and measured recovery objectives. It explicitly preserves ADR 0020: no account recovery window or new persistent account tombstones are silently introduced. Restored data must stay inaccessible until deletion/session reconciliation is verified. The policy/mechanism for post-backup deletions still needs a reviewed decision before a full restore can be accepted.

## Next prerequisites and order

1. Obtain private authenticated backup/settings/dump access through an approved operator path; never paste database passwords or API tokens into chat. The current connector can audit aggregates but cannot produce a secure full managed export.
2. Select private off-device storage and separately recoverable encryption-key custody. The existing same-computer vault does not qualify.
3. Identify a distinct approved managed restore target and review any provisioning costs. No target is created by this audit.
4. Review the capture/retention/deletion-reconciliation policy, then perform a complete private capture and verified off-device readback.
5. Rehearse the full restore only in that isolated target and record actual expected/observed results. Preserve the source and current pilot configuration.

Chrome remains deferred, four user-confirmed human checks remain closed, and independent accuracy/final-model/Dexcom-context gates are unchanged. Physical mobile testing still requires a device. Publication, privacy/static checks and code-only Graphify status are recorded at delivery.

Final local checks: Python lint/format and whitespace pass; evidence structure validates all 82 unchanged core/20 visual cases and 107 local links. The public-file audit checks **975 files**, zero findings and no missing image exclusions. No frontend/build/provider-write/model-regression checks are rerun because no such runtime behavior changes; actual read-only provider responses and authored validator tests supply this increment's evidence.

Final Graphify code-only refresh: **6,346 nodes / 15,429 edges / 436 communities**. No semantic document extraction or LLM relabeling was requested. The optional SQL parser remains unavailable, so 44 SQL files are omitted; the actual read-only SQL observations above supply this audit's database evidence.
