# ADR 0028: Additive contracts for the Figma UI refresh

Date: 2026-11-30. Status: accepted for controlled development implementation.

The user authorized Plan 22 implementation after the investigation and draft.
Reuse the existing plain CSS/React shell, authenticated FastAPI boundary, immutable
catalog bundle, serving-quality guard and authoritative meal preview/save flow.
Use a service-only v2 bounded search projection, an authenticated RLS-protected
42-day calendar aggregate, and a service-only owner-bound atomic target writer.
Targets reuse effective-dated storage; a small RLS-denied receipt table records
idempotent retries. The API always derives the owner from the verified session.

Live API timing exposed repeated connection setup. Use a bounded shared socket
pool while constructing each HTTP request with its own explicit headers. Never
merge client authentication or cookies; reject response cookies and redirects.
Keep the existing Auth user/session-revocation verification on every call. Dedicated
two-owner/header/cookie/redirect tests and broader API regressions cover this change.
The [HTTPX client guidance](https://www.python-httpx.org/advanced/clients/) explains
connection reuse and the client state that must be kept outside this boundary.

The API capability `GLYCOLENS_UI_REFRESH_ENABLED` defaults off and drives frontend
gating. Turning it off restores compatible reads/UI and retains saved meals,
targets and receipts. Recipe/product/ingredient discovery links carry the bundle
and target; canonical links remain supported. No source correction, bundle switch,
catalog copy, new retained catalog index, model change or public deployment occurs.

The existing project has roughly 5.9 MB remaining after its 100 MB operating
reserve. This migration adds functions and one initially empty receipt table.
Full-size disposable replay and measured logical capacity plus a clean health
advisory permit controlled development apply. Preserve before/after catalog and
user-record digests and observe WAL counters; these do not prove provider free
disk or WAL peak headroom. That separate release acceptance remains unverified.
Do not expand retained data, change billing, delete history or publicly release
on the strength of these limited measurements.

Use local CSS charts with text/table alternatives. Five populated nutrients only;
canonical per-serving recipe display is derived once, and original reported facts
remain visible. Unsupported reference sections are omitted. Copies are reviewed
independent planned drafts with per-item outcomes, never an atomic bulk save.
