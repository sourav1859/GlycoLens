# Cloud Supabase setup and prerequisite handoff

## December 4: audited recovery preparation

Read the [whole-project recovery runbook](managed-project-recovery.md) and [current audit](../reports/provider-recovery-readiness-2026-12-04.md) before backup/restore work. Physical filesystem/WAL telemetry is now measured. Full export/settings access, off-device storage, an isolated target and deletion reconciliation remain prerequisites; no backup/restore or provider changes are performed by preparation.

## November 27 follow-up: dashboard recovery redirect

The user-observed dashboard recovery redirect still targeted `localhost:3000`,
which is an unrelated local app. In the dedicated GlycoLens project's
[Auth URL Configuration](https://supabase.com/dashboard/project/ecynkzptuslkuhjikzfc/auth/url-configuration),
set **Site URL** to `http://localhost:3001`. Preserve existing legitimate redirect
entries and ensure these exact callback URLs are allowed:

- `http://localhost:3001/auth/callback`
- `http://127.0.0.1:3001/auth/callback`

The default Site URL is used when no explicit redirect is supplied. The app form
supplies its own origin plus `/auth/callback`; the dashboard may use the default
root instead. See [Supabase redirect configuration](https://supabase.com/docs/guides/auth/redirect-urls).
Local config.toml changes do not update hosted Auth; do not push the entire local
configuration to fix a single URL. The connected tools do not expose this hosted
setting, so this change remains manual and has not been claimed as applied.

The rebuilt local app now supports dashboard recovery fragments at root and
callback while retaining PKCE on normal entry. Real scoped cloud/browser checks
passed at both localhost and loopback port 3001, and the SDK removed successful
session fragments. The user confirmed email arrival; their actual password
change is still unverified. Invalidate any exposed recovery session and request
a fresh email after configuration; never copy a token URL into public files.

## November 27: local password reset configuration

The current Compose app is at `http://127.0.0.1:3001`. Set
`NEXT_PUBLIC_AUTH_PASSWORD_RESET_ENABLED=true` in ignored root `.env`, then run
`docker compose build web` and `docker compose up -d --no-deps web`. For direct
frontend development, set the same flag in ignored `frontend/.env.local` and
restart the dev process. These public browser values are embedded at build time.
Leave `NEXT_PUBLIC_AUTH_EMAIL_DELIVERY_ENABLED=false` while signup verification
is deferred; enabling reset does not enable verification.

The current cloud project already accepts
`http://127.0.0.1:3001/auth/callback`; a scoped synthetic probe verified this
without changing hosted settings or sending email. Use the same origin/browser
for requesting and opening a recovery link. Real inbox delivery is unverified.
[Supabase default SMTP](https://supabase.com/docs/guides/auth/auth-smtp) limits
recipients to project-team addresses and applies low sending limits; general
users require custom SMTP. No provider or domain was purchased/configured here.
See [actual results](../reports/password-recovery-enablement-2026-11-27.md).
Earlier dated setup checkpoints below are historical.

## Applied cloud development checkpoint

The initially empty schema described below now has 14 canonical migrations and 18 public RLS tables. Test users/foods were scoped and cleaned; no user records remain from validation. Use the new guarded runners, never local reset helpers. Scratch replay is deferred and changes remain local for review. See [evidence](../reports/webapp-implementation-checkpoint-2026-11-11.md).

## Verified preparation - November 11, 2026

The dedicated `Glycolens` project (`ecynkzptuslkuhjikzfc`, `us-west-2`) is
reachable through authenticated MCP; its `public` schema was empty at inspection.
The cloud URL and active publishable key are saved in ignored root `.env` and
`frontend/.env.local`. The private backend secret, OpenAI key/model and USDA key
are saved only in root `.env`; unrelated existing configuration was preserved.
No key values belong in this guide or test output.

The backend prefers `SUPABASE_SECRET_KEY` on `apikey` without a bearer JWT for
trusted food caching. A legacy `SUPABASE_SERVICE_ROLE_KEY` remains a fallback,
and its old local value was cleared from the current private cloud configuration.
The existing `SUPABASE_ANON_KEY` / `NEXT_PUBLIC_SUPABASE_ANON_KEY` names accept the
modern publishable key. See root and frontend `.env.example` for public templates.

The user selected `LLM_MODEL=gpt-6-luna`, replacing the initial `gpt-5-mini`
setting. Both ignored root `.env` and committed `.env.example` use the selected
model. The existing Responses API strict JSON schema remains compatible with the
documented [GPT-6 Luna capabilities](https://developers.openai.com/api/docs/models/gpt-6-luna).
The user approved USD 5 total live testing. A bounded 16-call smoke comparison
verified inference access and token usage, with estimated combined charges of
USD 0.00763580. Both models passed eight synthetic cases after a documented
offline scoring correction; representative accuracy and production cost are
unproven. Account for prior spend before further paid calls. See the
[recipe validation report](../reports/recipe-model-validation-2026-11-11.md).
Nutrition facts still come from validated providers.
Eight focused offline tests passed; see [setup evidence](../reports/cloud-env-and-email-setup-2026-11-11.md).
Hosted application schema and synthetic cloud-user/RLS/workflow checks now have implementation evidence. Live providers, real email delivery and complete release acceptance remain open. See the implementation checkpoint and ADR 0019.

## Temporary development Auth configuration - November 11, 2026

The user disabled email confirmation in the dedicated development project. A
read-only request to the cloud Auth `/auth/v1/settings` endpoint, using the saved
publishable key and an exact project-URL guard, succeeded and returned:

- Email/password authentication enabled: `external.email=true`.
- Public signup enabled: `disable_signup=false`.
- Automatic email confirmation enabled: `mailer_autoconfirm=true`.

This permits development signup/login without verification emails or custom SMTP.
The agent did not change cloud settings, create accounts, send messages or apply
schema. The check proves configuration and public-key access, not the application's
registration/login routes, session lifecycle or user-data isolation.

SMTP/domain setup can remain deferred while the application is developed. The
Resend instructions below apply when real email delivery is prepared. Email
ownership is unverified in this temporary configuration; verification and recovery
delivery must be enabled/tested before public release. Do not promote this development
exception into production or mark the email acceptance cases passed.

**Current project preference, November 10, 2026:** dedicated managed cloud Supabase
for application DB/Auth and integration acceptance. Local web/API processes can
connect to it. A local Supabase stack is not required by the new workflow.
See [ADR 0018](../decisions/0018-cloud-supabase-and-staged-webapp-delivery.md) and
the [implementation plan prerequisites](../planning/GlycoLens_17_Webapp_Implementation_Plan.md#2-prerequisites-and-information-needed-from-the-user).

## Prepare the initial information

1. Create or identify the dedicated development project in the user's Supabase
   account. Record its non-secret name/ref, region, URL and quota/plan status. Do
   not reuse a project containing unrelated application data without inventory.
2. Obtain the project public publishable key and backend secret key from its API
   key settings, or identify compatible legacy anon/service-role keys. Key types
   must be tested against the current SDK and raw REST adapter before use.
3. Use one reviewed migration path: the authenticated MCP connection can apply
   migrations while retaining SQL under `supabase/migrations/`. CLI login/link
   plus DB password or TLS connection credentials are alternatives, needed only
   if selected. API keys are not database passwords. An account password/JWT
   signing secret is not an application prerequisite.
4. Configure privately: server `.env`, client `frontend/.env.local`, and protected
   deployment/CI stores. Current browser names are `NEXT_PUBLIC_SUPABASE_URL` and
   `NEXT_PUBLIC_SUPABASE_ANON_KEY`; current server names include `SUPABASE_URL`,
   `SUPABASE_ANON_KEY` and preferred `SUPABASE_SECRET_KEY`; legacy
   `SUPABASE_SERVICE_ROLE_KEY` is a fallback. P00/P01 must verify remaining admin
   paths and application/RLS behavior; no modern key should be treated as a JWT.
5. Confirm local frontend/API origins and callback paths, then configure cloud
   email/password, confirmation/recovery, Site URL/redirect allowlist and suitable
   SMTP sender/inboxes. Record SMTP credentials in Supabase/private configuration,
   not application source. General-user email delivery must be tested.
6. Add `LLM_API_KEY`/`LLM_MODEL`, approved LLM budget, USDA key and Open Food Facts
   identification when P04 live checks are ready. These are not prerequisites to
   draft the UI or establish basic cloud/Auth connectivity.

Secret values belong in ignored/private configuration, not chat, Markdown, JSON
results, screenshots or Git. Only non-secret identifiers and setup status need to
be shared conversationally. No values were populated by preparing this guide.

## Controlled schema and connection workflow

- P00 verifies tools/versions, exact project identity and safe harness configuration.
- P01 first inventories managed/existing schemas, migration history, exposed APIs,
  extensions and capacity through read-only access.
- Review the four existing migration files and proposed forward changes for the
  dedicated target. Keep `public.users` linked to managed Auth, preserve RLS and
  redesign derived-write authority without breaking transaction functions.
- Preview changes using the installed pinned CLI's supported explicit hosted-target
  flags, then apply through one controlled migration path. CLI major versions have
  different defaults/flags; do not run an ambiguous command copied from another version.
- Verify schema/history, keys, Auth user verification, user-token REST/RPC access,
  A/B isolation and trusted-write denials. Run tagged synthetic fixtures and scoped
  cleanup. A working admin SQL connection does not prove browser RLS correctness.
- Record expected/actual results and sanitized evidence under the test-case IDs.
  Scratch replay/restore needs a separate approved cloud target; use no hosted reset.

The intended application schema is created by these reviewed migrations, not a
manual dashboard-only table setup. No cloud schema/connection exists merely because
the guide and migration files exist.

## Historical tooling to avoid for the new workflow

`scripts/dev/Configure-LocalDemo.ps1` writes local project keys into ignored app
configuration. `scripts/database/Test-LocalSupabase.ps1` starts/resets the local
stack. They are retained historical tools and must not be used to establish or
validate the new cloud connection. Existing checks named `--allow-live-local` and
Windows-specific Playwright launch settings must be adapted deliberately; they are
not cloud-safe just because environment URLs are changed.

New cloud preflight/test runners are planned in P00/P01 and do not exist yet.
Offline unit/contract tests remain valid where relevant; their success does not
replace real hosted database/Auth, email/provider, model or physical camera evidence.

## Email setup while the domain is pending

The user has no SMTP provider or DNS-managed domain yet. Resend is the proposed
provider; no account was created, no purchase authorized and no SMTP settings
were changed. Keep custom SMTP disabled until valid provider settings are ready.
Supabase's default service is restricted to project-team addresses and low rate
limits; it cannot close general-user email acceptance.

1. Create a Resend account and obtain a domain whose DNS you control.
2. Add a sending domain/subdomain in Resend, publish its required DNS records and
   wait for verification. Use the provider's generated records, not guessed values.
3. Create a Resend sending API key privately and configure Supabase's SMTP form:

| Supabase field | Resend value |
|---|---|
| Sender email address | An address at the verified sending domain, such as `noreply@auth.example.com` |
| Sender name | `GlycoLens` |
| Host | `smtp.resend.com` |
| Port | `465` |
| Username | `resend` |
| Password | Resend API key, entered privately in Supabase |

4. Save only when the domain and all credentials are ready. Keep email confirmation
   enabled. Match the development Site URL to `http://localhost:3000` and add exact
   verification/recovery callbacks when the account routes are implemented.
5. Run bounded verification and reset journeys with controlled inboxes after the
   email-test scope is agreed. Check inbox/spam, link expiry/reuse and application
   redirects; saving SMTP settings alone is not delivery verification.

References: [Resend Supabase SMTP](https://resend.com/docs/send-with-supabase-smtp),
[Supabase SMTP restrictions](https://supabase.com/docs/guides/auth/auth-smtp),
[Auth redirect URLs](https://supabase.com/docs/guides/auth/redirect-urls).

## Official implementation references

- Key headers and types: [Supabase API keys](https://supabase.com/docs/guides/getting-started/api-keys).
- Explicit hosted target selection and CLI versions: [local/hosted projects](https://supabase.com/docs/guides/local-development/local-and-hosted-projects), [CLI reference](https://supabase.com/docs/reference/cli/introduction).
- Real verification/recovery delivery: [custom SMTP](https://supabase.com/docs/guides/auth/auth-smtp), [password Auth](https://supabase.com/docs/guides/auth/passwords).
- Schema/authorization assertions: [database testing](https://supabase.com/docs/guides/database/testing).

## Immediate deletion operations

Migration `20261111152226` implements the user-approved no-recovery policy; see
[ADR 0020](../decisions/0020-immediate-account-deletion.md). Keep the API's private
source volume mounted and its default cleanup worker running. Its 30-second loop
retries source-UUID-only jobs after transient filesystem errors/restarts. Monitor
backlog with server-only `app_deletion_artifacts`; never expose the queue to the
browser. `GLYCOLENS_DELETION_CLEANUP_WORKER=0` is a controlled-test override, not a
production setting. Zero pending jobs was verified after synthetic cleanup.
Provider backup/log retention and restore reconciliation are still release gates.
