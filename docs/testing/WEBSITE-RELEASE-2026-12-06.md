# Website restoration and GitHub preparation

Assessment date: 6 December 2026. Tested locally on Windows with Node 26.7.0,
Python 3.12 and the pinned Workbench Chromium browser. This records observed
results, not a certification of every product integration.

## Scope

The original warm, dark PRAXIS design and serif typography are restored around
the current project-review contents. The browser trial, local setup, shared
workspace, optional model team, evidence boundaries and core memory/MCP/tray
guidance remain available. Detailed tools sit in an expandable section rather
than crowding the main review workflow. Light mode remains available.

No memory, historical receipts, local reviews, credentials, brand masters or
private project copies were migrated, deleted or made deployment inputs.
The public site is generated from the existing allowlist into `web/dist`.

## Executed checks

| Check | Observed result |
| --- | --- |
| Core regression suite | 596 tests: 589 passed, 0 failed, 7 skipped; test concurrency 2 |
| Installed npm package smoke | 9/9 steps passed; actual Git true/false cases produced independently checked Ed25519 receipts |
| Optional Live framework | 6 passed, 0 failed, 0 skipped with framework dependencies installed |
| Promptfoo golden evaluation | 5/5 cases; CONTRADICTED recall 1.0000, precision 1.0000, both baseline 1.0000 |
| Public-site browser checks | Four views, five widths (320–1440px), two themes; no measured overflow, axe violations or JavaScript errors |
| Browser source-trial journeys | Five cases passed: broken source, clean source, clipboard denial, cancellation and engine hash mismatch; no source-upload requests |
| Local application browser workflow | Passed authenticated UI, source-only intake, agent consent, real plan subprocess, persisted API state, false-success detection, folder upload, source map, downloadable brief and responsive editor |
| Workbench TypeScript and production build | Passed with Next.js 16.4.6 |
| Root and Workbench npm audits | Both reported zero vulnerabilities after the locked dependency updates |
| Git index privacy | No private paths among the 684 indexed paths checked before the report was added |
| Staged-content credential checks | No known-token/private-key pattern candidates; no matches for the five distinct configured credential values checked locally |

The public-site checks exercise mobile menu state, Escape/focus return, deep
links into collapsed content, animation pause, actual clipboard success and
failure, theme persistence, trial navigation and navigation without JavaScript.
The new `Public website` workflow repeats the production-site and real browser
source-trial checks on relevant pull requests and main-branch changes.

Core skips are seven explicit live-judge tests; they were not replaced with
fabricated model results. The installed-package demo completed in 17.9 seconds.
The tarball measured 3.81 MiB against the existing 3.85 MiB budget at that check.

## Defects reproduced and addressed

- Optional Docker discovery blocked the service-health response beyond the
  browser's eight-second request limit. The app displayed offline while the
  authenticated service was reachable. A bounded background discovery now
  returns an honest checking state without blocking source-review availability.
  The full rendered workflow passed afterward.
- Small-screen navigation, clipboard-denied feedback, inaccessible animation
  controls and links into collapsed tool content received explicit interaction
  handling and browser regression checks.
- Unix npm discovery and an extractor's closed stdin could fail otherwise valid
  CLI operation. Direct npm-entry discovery and pipe-error handling preserve the
  existing failure semantics, with reproducing regressions.
- Workbench evidence paths now normalize filesystem aliases before recording
  relative paths. Destination containment and symlink checks remain in place.
- npm security audits identified vulnerable application and development tooling.
  Next.js, Promptfoo, Zod and affected compatible transitive dependencies were
  patched without adding CLI runtime dependencies or suppressing audit checks.

## Backend regression follow-up

The first complete backend run could not exercise four browser cases because
the pinned Chromium binary was missing. The browser was installed and those
checks were rerun. A subsequent 322-test run had four failures and one cleanup
error, with three explicit skips. Agent cancellation passed on an isolated
rerun; two browser-worker completion failures remain under investigation.
This section must be updated with the final full-suite result before release.

## Evidence locations and remaining limits

Local execution logs are retained under the ignored
`.regen/artifacts/site-restoration-2026-12-06/` directory. Public-site screenshots
are under ignored `output/playwright/public-site/`. Local browser-workflow
artifacts are retained in the test-owned temporary directory printed by
`npm run test:assurance`. They are deliberately excluded from public Git.

No paid provider calls, real account mutations, user-project execution or
source application were performed in this assessment. Browser/runtime checks
used synthetic isolated projects. Live model accuracy, authenticated remote MCP
sources, Docker runtime images, signed native installers and other operating
systems need their own evidence. CI results and any deployment are separate
from the local results above. A Git push does not publish npm or certify a
signed desktop installer.

## Release decision

Pending final backend regression and remote CI. The website checks pass, but
this report does not label the entire platform production-ready while those
gates are unresolved.
