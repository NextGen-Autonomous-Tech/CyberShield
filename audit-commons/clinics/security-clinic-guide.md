# Run a two-hour community security clinic

This session is designed for a public library, community center, or coworking space supporting small clinics, grassroots groups, and early-stage startups. It is educational and collaborative, not a penetration test or certification.

## Before the session

- Invite one technical and one operational contact per organization.
- Ask each participant to bring a laptop, a test repository, and a service they own or have written permission to check.
- Ask them not to bring real patient records, production passwords, private keys, or live bearer tokens.
- Prepare an isolated demo using `examples/vulnerable_clinic_app/app.py`; keep it bound to localhost.
- Have paper or private notes available so participants can record owners and follow-up dates without sharing sensitive details.

## Two-hour agenda

| Minutes | Activity |
|---|---|
| 0–10 | Welcome, consent, scope, and a reminder that participants control their own systems |
| 10–25 | Explain the basic ideas: least privilege, updates, backups, safe defaults, and incident contacts |
| 25–40 | Start the intentionally vulnerable local demo; identify what is fake and why it must not be deployed |
| 40–65 | Run `audit-commons verify` on a participant-owned demo or repo; choose one high-value fix |
| 65–75 | Break; facilitators help people rotate any secrets accidentally exposed during preparation |
| 75–95 | Review OAuth permissions and run the local `agent-kit` exercise with synthetic prompts |
| 95–110 | Discuss baselines, vendor changes, and how to review a drift alert |
| 110–120 | Each participant names one owner, one action, and a check-in date |

## Local demo commands

From the `audit-commons` directory:

```bash
python -m pip install -e ".[dev]"
python examples/vulnerable_clinic_app/app.py
```

In another terminal:

```bash
audit-commons verify --url http://127.0.0.1:5000 --repo examples/vulnerable_clinic_app --out clinic-report.json
audit-commons agent-kit --endpoint http://127.0.0.1:5000/agent --oauth-manifest examples/vulnerable_clinic_app/oauth_scopes.json
audit-commons attest --report clinic-report.json --out clinic-attestation.json
audit-commons watch --target http://127.0.0.1:5000 --baseline clinic-baseline.json --init
audit-commons watch --target http://127.0.0.1:5000 --baseline clinic-baseline.json
```

## Facilitation and privacy

- Ask for permission before every check. Stop if scope is unclear.
- Use fake data and local copies; do not test a third party's service.
- Explain each result in plain language and prioritize changes by likely impact and effort.
- Do not collect copies of reports unless the organization requests it and has a safe sharing channel.
- Do not promise that a clean scan means a system is secure. Help participants find a qualified incident-response resource if there is an active compromise.
- Close with an achievable action, such as removing a committed secret and rotating it, limiting a mail permission, or adding a non-root container user.
