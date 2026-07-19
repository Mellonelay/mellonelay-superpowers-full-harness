# Security Policy

## Supported scope

Security reports are accepted for the current `main` branch and the latest released plugin candidate. Historical branches, generated evidence, vendored non-shipped references, and unsupported upstream forks are reviewed only when they affect the current package or governance boundary.

## Reporting a vulnerability

Do not open a public issue for a suspected vulnerability, exposed secret, authorization bypass, unsafe execution path, prompt-injection path, supply-chain issue, or production-impacting weakness.

Use GitHub Private Vulnerability Reporting when it is enabled for this repository. Otherwise, email `youngm.tw.99@gmail.com` with:

- affected commit or release;
- exact path, workflow, skill, adapter, or integration;
- reproduction steps;
- expected and observed behavior;
- impact and required privileges;
- whether secrets or personal data were exposed;
- proposed mitigation, when known.

Do not include live credentials, tokens, private keys, cookies, or production data. Use redacted evidence and environment-variable names.

## Authorization boundary

Security testing must remain within systems and repositories the reporter owns or is explicitly authorized to test. Do not test production infrastructure, third-party services, external users, or connected MCP systems without written authorization.

## Response process

The maintainer will acknowledge a complete report, classify severity and authority impact, reproduce it in an isolated environment, prepare a bounded remediation branch, and require independent verification before release. No agent may approve or merge its own security remediation.

## Disclosure

Coordinate disclosure with the maintainer. Public disclosure should occur only after a fix or documented mitigation is available and affected users have had reasonable time to update.
