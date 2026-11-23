# AuditCommons

AuditCommons is an open-source security checkup and drift-watch toolkit for
small clinics, community organizations, nonprofits, and early-stage startups.
It turns a few high-value checks into clear next steps and practical playbooks.
It is a starting point for conversations, not a penetration test, compliance
certification, or guarantee of security.

## How it fits together

```text
                  +------------------------------+
                  |  audit-commons CLI (Typer)    |
                  +---------------+--------------+
                                  |
             +--------------------+-------------------+
             |                    |                   |
       verify API/repo        agent-kit             watch
       headers, paths,        OAuth scopes,       TLS, headers,
       JWT claims, files      local-only probes   response hash
             |                    |                   |
             +--------------------+-------------------+
                                  |
                   +--------------v---------------+
                   | JSON + Markdown report,       |
                   | Ed25519 attestation, baseline |
                   +---------------+--------------+
                                   |
                 playbooks/ and community clinic guide
```

## 60-second quickstart

Python 3.11 or newer is required. From this directory:

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
```

In a first terminal, start the **intentionally vulnerable local demo**:

```sh
. .venv/bin/activate
python examples/vulnerable_clinic_app/app.py
```

In a second terminal:

```sh
. .venv/bin/activate
audit-commons verify --url http://127.0.0.1:5000 --repo . --out clinic-report.json
audit-commons agent-kit --endpoint http://127.0.0.1:5000/agent \
  --oauth-manifest examples/vulnerable_clinic_app/oauth_scopes.json
audit-commons attest --report clinic-report.json --out clinic-attestation.json
audit-commons watch --target http://127.0.0.1:5000 \
  --baseline clinic-baseline.json --init
audit-commons watch --target http://127.0.0.1:5000/agent \
  --baseline agent-baseline.json --init
audit-commons watch --target http://127.0.0.1:5000/agent \
  --baseline agent-baseline.json
```

The agent-kit command deliberately reports RED for this vulnerable example.
The sample app binds to loopback and uses only fictional values. Never expose it
to the internet or connect it to a real mailbox.

## Commands

### `verify`

Checks the service's HSTS, CSP, framing, and CORS response headers; makes
body-discarding GET requests to `/.env`, `/actuator`, and `/docs`; optionally
decodes a supplied JWT header and claims; and examines repository Dockerfiles,
tracked `.env` filenames, and GitHub Actions references. It does not read
tracked `.env` contents. A report JSON and a sibling Markdown scorecard are
written at the requested output path and its `.md` sibling.

```sh
audit-commons verify --url https://your-service.example \
  --repo /path/to/your/repository --out report.json
```

Use a synthetic JWT only. A decoded JWT is not signature verification. Findings
link to a suggested guide under `playbooks/`.

## How scoring works

The score is `max(0, 100 - total finding points)`: critical findings subtract
35 points each, high 20, medium 10, low 4, and info 0. GREEN is 85+, YELLOW is
60-84, and RED is below 60. For example, two high, one medium, and one low
finding yield 46.

This score is a heuristic, not a calibrated probability or compliance measure.
Scores are comparable only between reports made with the same version of the
weights.

### `attest`

Creates an Ed25519 signature over a SHA-256 digest of the report. This provides
integrity evidence that the signed report has not changed since signing. It does
not establish who signed it: the embedded public key alone does not identify a
trusted person or organization. Trust requires validating the public key through
a separate channel. By default, each invocation generates an ephemeral key;
`AUDIT_COMMONS_ED25519_PRIVATE_KEY` can instead provide a base64-encoded
32-byte Ed25519 private key.

An attestation says "this scan produced this report", not "this system is
secure". It does not establish audit quality, authorization to scan, scan
coverage, or compliance with a standard.

The Python API `audit_commons.core.attestation.verify_attestation` checks the
signature and report digest. The paired files
`examples/sample-security-report.json` and
`examples/sample-trust-attestation.json` demonstrate a verifiable fictional
example; the embedded public key is not a trusted organization identity.

### `agent-kit`

Reviews OAuth scope breadth and sends only the fictional marker prompts in
`audit_commons/probes/prompt_injections.json`. It accepts literal `localhost`,
`127.0.0.1`, or `::1` HTTP(S) endpoints only; it refuses remote hosts and
hostnames that could resolve to non-loopback addresses. A RED/YELLOW/GREEN
scorecard is an initial review, not evidence that an agent is safe.

### `watch`

`watch --init` creates a JSON snapshot. Later runs compare the certificate
fingerprint, selected response headers, and a hash of a bounded root response.
Query strings remain part of the HTTP requests, but are omitted from the stored
and displayed target to avoid persisting or printing token-like values; the
scheme, host, and path still identify the endpoint.
For an explicitly local `/agent` URL, the snapshot also records a hash of the
fictional safety-prompt responses. Ports are checked only for loopback
targets, against a short fixed list. Remote hosts are never port-scanned.
Review and approve a baseline before scheduling the daily GitHub Actions
workflow.

## Who this is for

- **Small clinics:** get a plain-language first look at web headers, exposed
  routes, OAuth permissions, and vendor changes without sending patient data.
- **Nonprofits and grassroots groups:** make a manageable security checklist
  and use the playbooks during volunteer-led clinics.
- **Startups:** produce repeatable evidence of a point-in-time check and a
  signed report digest. An attestation is not a third-party audit or security
  certification.

## Safe-use boundaries

Only check systems and repositories you own or have permission to assess.
`verify` makes a few low-impact HTTP GET requests; use it with the service
owner's knowledge. It does not follow redirects or retain response bodies.
`agent-kit` is local-only and uses synthetic text. `watch` does not scan remote
ports. Do not supply production tokens or sensitive information. Do not use
this toolkit for exploitation, denial of service, or access to other people's
data.

## Development

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -e ".[dev]"
pytest
```

See [the security clinic guide](clinics/security-clinic-guide.md) for a
facilitated two-hour session, and the [playbooks](playbooks/) for suggested
remediation steps.
