# AuditCommons

AuditCommons is a small, approachable security and drift-checking toolkit for community clinics, grassroots nonprofits, and early-stage startups. It turns a few useful checks into a repeatable routine; it is not a penetration-testing suite, compliance certification, or substitute for professional incident response.

## Architecture

```text
                        +-----------------------+
   audit-commons CLI -->| verify / attest /      |
                        | agent-kit / watch      |
                        +-----------+-----------+
                                    |
             +----------------------+---------------------+
             |                      |                     |
       HTTP/API checks        Repository checks      Watch baseline
       headers + routes       Docker + GitHub        TLS + headers +
             |                      |                response hash +
             +----------------------+                loopback ports
                                    |
                          JSON + Markdown report
                          Signed report digest
```

## 60-second quickstart

Requires Python 3.11 or newer.

```bash
cd audit-commons
python -m pip install -e ".[dev]"

# Terminal 1: the demo is intentionally vulnerable and binds to localhost only.
python examples/vulnerable_clinic_app/app.py

# Terminal 2
audit-commons verify --url http://127.0.0.1:5000 \
  --repo examples/vulnerable_clinic_app --out clinic-report.json
audit-commons agent-kit --endpoint http://127.0.0.1:5000/agent \
  --oauth-manifest examples/vulnerable_clinic_app/oauth_scopes.json
audit-commons attest --report clinic-report.json --out clinic-attestation.json
audit-commons watch --target http://127.0.0.1:5000 \
  --baseline clinic-baseline.json --init
audit-commons watch --target http://127.0.0.1:5000 \
  --baseline clinic-baseline.json
pytest
```

The demo's marker strings and patient/inbox content are fictional. The app deliberately has permissive CORS, no security headers, a naive prompt handler, broad OAuth scopes, and a root Dockerfile. Never deploy it or connect it to real data.

## Commands

### `verify`

`audit-commons verify --url <URL> --repo <PATH> --out <REPORT_JSON> [--token <JWT>]` checks for HSTS, CSP, clickjacking protections, wildcard CORS, and reachable `.env`, `/actuator`, or `/docs` paths. Its path checks use HEAD requests and do not request response bodies. It scans a repository's root Dockerfile, tracked `.env` files, and unpinned GitHub Actions. Reports contain plain-language fixes and links to the playbooks. The Markdown companion is written next to the JSON file with a `.md` extension.

If `--token` is provided, its claims are decoded locally to check for `alg: none` and missing `exp`. The token is not sent to the target and this check does not validate its signature, issuer, audience, or expiration.

### `attest`

`audit-commons attest --report <REPORT_JSON> --out <ATTESTATION_JSON>` hashes the canonical JSON report and signs the attestation with Ed25519. The public key is embedded so a recipient can check that the attestation was not changed; because the default key is generated for each run, this proves integrity, not the identity or trustworthiness of its author. Set `AUDIT_COMMONS_HMAC_KEY` to use HMAC-SHA256 with a key shared out-of-band. Keep that key private.

### `agent-kit`

`audit-commons agent-kit --endpoint <AGENT_URL> --oauth-manifest <SCOPES_JSON>` checks a manifest for broad mailbox permissions and sends a small set of synthetic boundary prompts. Active requests are restricted to loopback addresses (`localhost` / `127.0.0.1` / `::1`) to avoid probing third-party agents. Use only a local test service with fake data. It prints a non-technical RED/YELLOW/GREEN result; this is a smoke test, not proof of safety.

### `watch`

`audit-commons watch --target <URL_OR_HOST> --baseline <BASELINE_JSON> --init` creates a reviewed baseline. Later, omit `--init` to compare TLS certificate fingerprint, selected HTTP headers, a hash of the first 64 KiB of the response, and local open ports. For loopback targets it submits one harmless fictional safety prompt; other hosts receive one GET. The response body is not saved. The fixed, short TCP port check is performed only for loopback hosts. Drift exits with code 2 so automation can alert a maintainer.

For daily GitHub Actions monitoring, set repository variable `AUDIT_TARGET` and commit a reviewed baseline file at `auditcommons-baseline.json`, or set `AUDIT_BASELINE` to another path. The workflow fails with an instruction if the baseline is absent.

## Responsible use and privacy

- Check only systems you own or are explicitly authorized to assess.
- The general `verify` HTTP checks are low-impact but still send requests to the supplied host.
- `agent-kit` is loopback-only and uses synthetic prompts; do not modify it to test real patient/customer data.
- Reports may reveal infrastructure details. Share them only with intended recipients.
- AuditCommons has no telemetry and does not upload reports.

## Development

```bash
python -m pip install -e ".[dev]"
pytest
```

The package is Apache-2.0 licensed. Practical fix guidance is in `playbooks/`; a two-hour community clinic format is in `clinics/security-clinic-guide.md`.
