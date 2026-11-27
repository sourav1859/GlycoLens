# Local password recovery enablement — November 27, 2026

## Follow-up: dashboard recovery compatibility

The user subsequently confirmed receipt of a dashboard-generated recovery email
and a redirect to the old `localhost:3000` default. That exposed two separate
issues: the wrong application origin, and an implicit recovery-session fragment
that the previously PKCE-only SDK configuration rejected. A same-browser
mismatch is not established as the cause of that dashboard flow.

The app now selects implicit flow at initial client creation only for a complete
access/refresh fragment with `type=recovery` at `/`, `/auth/callback` or
`/auth/reset-password`. Normal entry keeps PKCE. Supabase validates the access
token with Auth before emitting `PASSWORD_RECOVERY`; a global redirect sends an
actual recovery session to password entry even when the link lands at root.
The existing recovery-session requirement for password updates is preserved.

Three regression tests first failed on the previous PKCE-only configuration.
The final focused suite passes **28 tests across four files**, including flow
selection, safe routing and password-update guards. Lint, typecheck and the
production Docker build pass. The local web service was rebuilt and restarted.
The full frontend regression suite also passes **77 tests across 18 files**.
The public-file privacy scan checked 711 files with no findings, and diff checks
passed. Web and API are healthy on ports 3001 and 8000.

A real cloud probe created one run-owned synthetic account, generated recovery
links without sending email, followed Auth verification and handed session
fragments to fresh headless browser contexts only through private process stdin.
No real credentials, tokens, screenshots or browser traces were retained.
Application bootstrap writes were intercepted. Actual results:

| Production browser check | Result |
| --- | --- |
| Dashboard-style recovery at `http://localhost:3001/` | Password form enabled after verified session; fragment removed |
| Recovery at `http://localhost:3001/auth/callback` | Passed; fragment removed |
| Recovery at `http://127.0.0.1:3001/auth/callback` | Passed; fragment removed |
| Direct password-form entry without recovery | Save disabled |
| Invalid recovery fragment | Rejected; no recovery form enabled |
| Scoped synthetic cleanup | Account deleted |

Each explicitly requested redirect above was preserved by cloud link generation.
The hosted **default Site URL still needs manual correction** to
`http://localhost:3001` in the dedicated project's Auth URL Configuration.
The connector has no Auth-config operation and broad CLI configuration push
would affect unrelated settings, so neither was used. No hosted settings were
changed and no email was sent by this probe. The user's actual password was
not changed. User-observed delivery is distinct from full inbox-to-password
acceptance, which remains open. See the [current setup instructions](../tooling/cloud-supabase-setup.md).

Earlier initial-enablement evidence below is historical; its no-email-received
status was superseded by the user's later inbox confirmation. The posted user
token URL was not used for testing or added to repository files. Invalidate that
exposed recovery session and use a fresh link.

## Initial enablement checkpoint

Password recovery requests are enabled at
`http://127.0.0.1:3001/auth/forgot-password`. No real account password was changed
and no recovery email was sent. Signup email verification remains deferred in
the dedicated development project. This is local feature enablement, not full
email acceptance or public deployment.

## Implementation

- Added `NEXT_PUBLIC_AUTH_PASSWORD_RESET_ENABLED`, default false, to auth policy,
  both environment templates and Compose/Docker build arguments. The existing
  full-email flag still enables reset for compatibility.
- Enabled only the separate reset flag in ignored local configuration, rebuilt
  web and restarted only that Compose service. Web/API remain on ports 3001/8000.
- Kept Supabase PKCE, same-origin callback, generic request/error responses and
  the active recovery-session requirement before `updateUser`. Successful reset
  signs out and returns to sign-in. No admin credential enters browser code.
- Updated the development banner to describe deferred verification accurately
  when recovery is enabled.

## Actual validation

| Check | Observed result |
| --- | --- |
| Focused `AuthForm` and auth-policy tests | 14 passed across two files |
| Frontend lint and TypeScript | Passed |
| Production Docker web build | Passed |
| Served forgot-password HTML | HTTP 200; email field and request button enabled |
| Served reset-password HTML without recovery session | HTTP 200; save button disabled |
| Scoped cloud recovery-link generation | Callback exactly `http://127.0.0.1:3001/auth/callback`; disposable synthetic account deleted |
| Real email/inbox and human password reset | Not executed; unverified |

The five new form cases cover reset enabled independently of verification,
disabled flag, generic provider errors, blocked update without a recovery
session, and successful synthetic recovery update/sign-out/navigation. The cloud
probe generated a synthetic link without sending email; tokens were not logged.
No hosted Auth configuration was changed.

## Delivery limits and authorization

Supabase email Auth is enabled, but default SMTP has recipient and sending
restrictions. [Official SMTP documentation](https://supabase.com/docs/guides/auth/auth-smtp)
limits default recipients to project-team addresses; general delivery needs custom
SMTP. The target account's eligibility and actual inbox delivery are unverified.

Automatic approval review rejected execution of a real recovery-email request:
enabling the feature did not clearly authorize a separate security-sensitive
email containing an authentication reset capability. The rejected script was
not executed. The user can request recovery through the enabled form, or
explicitly authorize an assistant-initiated email. No password is retrievable
from Auth; the account owner must choose a new one through recovery.

## Documentation impact

Updated plans 00/01 (current status), 03 (recovery UX), 04 (build configuration),
08 (delivery/privacy boundary) and 17 (actual implementation evidence), plus root
README and cloud setup. Plan 06 was reviewed and unchanged: no schedule or
milestone closure follows from this feature. Scientific/model, catalog and
dataset plans are unaffected.
