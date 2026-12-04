# Managed-project recovery preparation

Status: preparation only, December 4, 2026. No full backup, off-device transfer, project creation or managed restore is performed by this runbook.

Use the [current audited inventory](../reports/provider-recovery-readiness-2026-12-04.md), [scope manifest](../../config/managed-recovery-scope.json) and [preparation validator](../../scripts/validation/validate_recovery_preparation.py). Local authored restore and key checks are useful subchecks; they are not a full managed-project recovery.

## 1. Freeze the recovery boundary before capture

- Verify the exact source project and a distinct explicitly approved target. Never point restore commands at the active development project. Review any provisioning/storage charges before creation. No approved scratch project/branch exists at this checkpoint.
- Choose a private destination outside this computer and a separate recoverable encryption-key custody method. The existing desktop vault is local. No particular cloud service is selected, paid service enabled or credential requested by this preparation.
- Define acceptable recovery point/time objectives and retention with the owner. Do not claim measured RPO/RTO from an authored fixture or provider feature description.
- Record a consistent capture boundary across database and filesystem assets; specify how ongoing writes/jobs are handled. A transaction-consistent database dump does not make separately copied source files consistent by itself.
- Keep target API/web access isolated and workers/provider callbacks disabled until validation completes. Existing one-account pilot authorization is not authority to enable a new target for general users.

## 2. Prepare complete private capture

| Component | Required private capture/verification |
|---|---|
| Database roles/schema/data | Reviewed supported export including `public`, `private`, `catalog`, `catalog_discovery`, `catalog_source`, managed Auth data/customizations, Storage metadata, publication/extension requirements and migration history. Check the selected tool's exclusions rather than assuming all schemas are included. Preserve grants/RLS/functions/ownership. |
| Managed settings | Auth providers, confirmation/recovery/email/SMTP, allowed redirects/site URL, Realtime/publications, network/SSL, extensions and integrations. Local `config.toml` and API keys are not a verified hosted-settings export. |
| Application secrets | Use encrypted private storage or a verified reissue process. No `.env`, database passwords, OAuth/API keys or keyring values in Git, chat, public receipts or command/debug logs. The new project will have its own API keys. |
| Dexcom encryption | Preserve the application AES-GCM keyring and old referenced keys separately from encrypted database token boxes. An authored local decryption oracle does not prove all stored credentials recover or that provider tokens remain valid. Never refresh provider tokens during an isolated restore test. |
| Supabase Vault/column encryption | Current Vault secret count is zero and no pgsodium extension was observed. Reinventory before capture; if platform-encrypted data is introduced, follow the supported root-key transfer/recovery procedure privately before source unavailability. This is distinct from the app Dexcom keyring. No platform root key was requested or exposed in this audit. |
| Owned/local files | Capture the actual runtime-mounted simulation/source asset volume, map files to database source IDs and cleanup state, record private hashes and check consistency. Zero Supabase Storage objects does not mean zero filesystem assets. |
| Models/runtime | Preserve trusted serving manifests/weights/cache identities, pinned simulator source, dependency locks, build files and immutable container identities/rebuild procedure. Quarantined retrospective fold models remain research-only and cannot replace serving models. Keep private research reproducibility archives separate from application recovery. |
| Storage/Edge Functions | Both are empty at this audit. Recheck at capture; capture object bytes, bucket settings and deployed function/configuration secrets separately if introduced. Database backups alone do not include Storage object bytes. |

The installed CLI is **2.31.4**. Its actual `db dump --help` provides `--db-url`, `--role-only`, `--data-only`, `--schema`, `--use-copy` and `--file`; current website examples may use other-version flags. Resolve commands against the selected installed version and inspect their coverage first. No CLI upgrade, relink, password reset, dry-run that could print credentials, configuration push or dump is performed here. REST/MCP query access is not a PostgreSQL dump connection or a secure full-data export facility.

## 3. Seal and verify an encrypted off-device package

1. Record tool versions, consistent capture time, source identity, PostgreSQL/service versions, schema/migration hashes and private component inventories.
2. Verify all required components exist; missing items prevent a complete-backup label. The preparation validator deliberately returns `transfer_ready=false` and `restore_ready=false` for the current manifest.
3. Encrypt using an approved existing method with independently recoverable key custody. Do not implement custom archive cryptography as part of this runbook.
4. Record externally retained cryptographic digests. A hash stored only next to a mutable archive is not an independent trust anchor. Integrity does not provide confidentiality.
5. Copy to the selected off-device destination; read back and verify hashes there. Test key recovery from its separate custody path. Do not delete or move original backups to manufacture off-device evidence.

## 4. Rehearse only in the isolated managed target

| Validation | Expected result |
|---|---|
| Target guard | Source and target differ; expected project/organization/region confirmed; target has no existing user data to overwrite |
| Database recovery | Selected roles/schema/data/customizations restore under supported tool/service versions, without granting new broad privileges or disabling RLS as a shortcut |
| Private data integrity | Counts plus private canonical row/file fingerprints match the sealed capture, including catalog releases, immutable meals and saved forecast/comparison results |
| Account isolation | Authored owner A reads its restored saved data; owner B/anonymous/expired/revoked sessions are denied; private RPC/client-write boundaries stay enforced |
| Session handling | Existing restored sessions are not trusted automatically. Review revocation/reissue, provider configuration and fresh sign-in/recovery against authored test accounts |
| Files and keys | Restored source paths/hashes match; no redirected paths; required encryption keys are available and controlled authored decryption succeeds; no real tokens or health values are exposed |
| Saved results | Owned saved results render through the actual API/frontend; reading them does not trigger inference or provider activity |
| Deletion reconciliation | Accounts/files deleted after the capture do not become accessible again; cleanup outbox and private volumes agree |
| Worker/provider isolation | No emails, paid model requests, background deletions against the source, OAuth token refresh, callbacks or scheduled side effects escape the rehearsal |
| Operational result | Measure actual restore/readiness duration and effective recovery point; record failures and unresolved components rather than an inferred full pass |

ADR 0020 requires immediate deletion without an account recovery window. A durable account-tombstone system is not implemented or authorized by this document. The policy and technical method for reconciling post-backup deletions must be reviewed before live backup recovery is enabled; do not silently retain user snapshots or resurrect deleted accounts. Keep restored data inaccessible until that check is complete.

## 5. Close and hand off

Keep the source unchanged. Retain sanitized evidence and privately scoped encrypted artifacts according to the agreed policy. Remove only explicitly designated scratch resources after approval; preserve existing user/pilot data. A full restore is PASS only when all required component/access/deletion/off-device checks are actually observed. Existing scoped local exceptions are not broadened by a runbook, snapshot, graph refresh or test pass.

## Official references verified for this audit

- [Database backups and omitted Storage objects](https://supabase.com/docs/guides/platform/backups).
- [Database and physical disk/WAL distinction](https://supabase.com/docs/guides/platform/database-size).
- [Metrics API](https://supabase.com/docs/guides/observability/metrics).
- [Logical backup/restore, settings exclusions and encryption](https://supabase.com/docs/guides/platform/migrating-within-supabase/backup-restore).
- [Immediate account-deletion decision](../decisions/0020-immediate-account-deletion.md).
