# Comparison browser and device evidence

Date: December 3, 2026 (America/New_York). Status: **ADDITIONAL AUTOMATED COVERAGE PASSED; INSTALLED CHROME / PHYSICAL MOBILE EVIDENCE INCOMPLETE**.

The user confirmed access to a Windows PC with Chrome. They previously reported that keyboard navigation, 200% zoom, a screen reader and color differentiation all passed. Those four human checks remain PASS_USER_REPORTED and are not requested again. Exact Windows, user Chrome and screen-reader versions were not provided.

## Observed checks

The [dedicated configuration](../../frontend/playwright.device-evidence.config.ts) runs only comparison/visualization journeys against the installed local app on port 3001, using authored intercepted Auth/API fixtures. It performs no live provider calls or real account/model writes. Browser device timezone is Los Angeles while the authored account timezone is New York. Receipts/screenshots remain ignored under `.cache/device-evidence/` and `.cache/context-comparison/`.

| Project | Actual browser / surface | Comparison and visualization result | Eight-curve interaction p95 |
|---|---|---|---:|
| windows-edge | Installed Microsoft Edge 158.0.4370.45 on Windows; 1280×900 initial viewport | 9 PASS | 34.7 ms |
| firefox-engine | Playwright Firefox 157.0 on Windows; 1280×900 initial viewport | 9 PASS | 34.0 ms |
| webkit-mobile-emulation | Playwright WebKit 27.2 on Windows; 390×844 initial touch/mobile emulation | 9 PASS | 33.0 ms |
| windows-chrome | Installed Chrome channel | BLOCKED: four earlier attempted cases could not launch Chrome (`EACCES`) | Not measured |

The complete three-project run passed **27/27, zero skipped/flaky/failed**, in about 63 seconds. Tests cover initial sign-in, preserved selections/new review after source preparation, task/save/result navigation, narrow views and keyboard controls, leave/resume scheduling, fixed glucose limits across band/history views, linked zoom/cursor/bands, full matrix access and isolated model panels. Narrow-layout checks include widths 320/390/768/1440.

After discovering an old hardcoded `Chromium` label in a performance attachment, the test was corrected to record the actual engine, browser version, channel and project. The three affected performance cases were rerun: **3/3 PASS**. The table above uses the corrected receipts. Each p95 is the empirical 95th percentile of 30 alternating zoom/reset interactions measured across two animation frames, on authored 192-point/eight-logical-curve stress data. It is local engineering evidence, not real-cohort inference latency or admission of frozen LightGBM C3.

`comparison-27-results.json` retains the complete run; `results.json` retains the corrected three-case performance receipts. The latter supersedes browser labels in the former's performance attachments, while the full run's functional results remain valid.

## Reproduced sign-in defect and correction

The first WebKit probe failed before charts: entering the password could leave the email field empty. An isolated test reproduced this with synthetic credentials and no live Auth calls. The server-rendered form was editable before account initialization completed; early field input could be lost as the client attached handlers.

`AuthForm` now disables credentials/submit and marks the form busy while the existing account provider is initializing. Submit also ignores initialization or an already-busy submission. It uses the provider's existing readiness state; there is no arbitrary fixture sleep, Auth API change, SDK upgrade, credential persistence or new session authority. Inputs become available when initialization finishes. The isolated WebKit regression then passed, followed by all three complete browser projects above.

Unit coverage explicitly checks disabled-to-enabled readiness; the complete frontend suite is **248 PASS across 34 files**. Focused ESLint and TypeScript checks pass. The production web image was rebuilt and installed on port **3001**; API **8000** and web both report healthy. Only the web service was recreated. No cloud database migration or pilot expansion was performed.

## Limits and remaining evidence

Chrome failed at process launch with an operating-system permission error, rather than an app assertion. Computer Use also could not establish the browser URL confidently enough to enforce policy and ended the earlier activity. No browser-security/permission bypass, executable copying or invented Chrome pass was used. Installed Chrome must become launchable through an approved path before that automated channel can be recorded as passed.

WebKit mobile emulation on Windows is not Safari on a physical iPhone/iPad. Firefox engine evidence is not a user's installed Firefox session. No physical Android/iOS device was supplied. CA-P9-006 therefore remains PARTIAL for the broader device matrix, with the four previously completed human checks retained. These checks do not establish real-provider integration, fresh accuracy, calibrated coverage or off-device recovery.

Reproduce from `frontend` with the configured dependencies and local web service:

```text
pnpm exec playwright test --config playwright.device-evidence.config.ts --project windows-edge --project firefox-engine --project webkit-mobile-emulation
```

The Chrome project is available in the same config for a later approved launchable environment. Do not infer a pass from a skipped or failed channel.
