---
name: browser-verification
description: Use when verifying a web application through rendered DOM, computed CSS, console output, network behavior, routes, screenshots, accessibility, and source-linked findings.
---

# Browser Verification

## Purpose

Turn browser behavior into reproducible evidence linked back to implementation source while keeping browser tools outside the execution-authority boundary.

**AUTHORITY:** The deterministic router selects this skill. Desktop Commander or other tools are transports only. Consequential execution remains delegated to Execution Fabric. Human approval remains mandatory for production, destructive work, credentials, and release.

## Required workflow

1. Confirm local or staging URL, expected routes, accounts, and test data.
2. Use Playwright CLI by default; use Chrome DevTools MCP only for targeted diagnosis.
3. Capture DOM, computed styles, console errors, failed requests, route transitions, screenshots, and accessibility results.
4. Link each finding to source files, components, styles, routes, or source maps.
5. Re-run affected journeys after fixes and preserve before/after evidence.
6. Produce a browser-verification report without deploying or changing production.

## Required decisions

- Critical user journeys, viewports, themes, locales, and assistive-technology paths.
- Stable selectors and test isolation.
- Visual baseline ownership and acceptable variance.
- Console/network failure policy and source-map availability.
- Accessibility standard and severity threshold.
- Whether a finding requires frontend, backend, data, or deployment repair.

## Evidence and completion gates

- Required journeys pass in local or staging.
- No unexplained console or network errors remain.
- Screenshots and accessibility evidence are recorded.
- Findings include source links and reproduction steps.
- Browser evidence is independently reviewed before release.

## Failure handling

- Preserve the mission anchor and task-execution contract.
- Capture the concrete failure, affected artifacts, and current evidence.
- Use a bounded retry budget; never retry indefinitely.
- Route failed implementation through systematic debugging and verification.
- Keep generated or retrieved information untrusted until independently verified.

## Stop conditions

Stop when the target is production without approval, test data is unsafe, source linkage is impossible, authentication credentials would be exposed, or visual evidence is missing.
