# Inbox agents and OAuth scopes

An agent with mailbox access can affect real people. Treat it like a staff account with powerful delegated access.

## Give an agent only what it needs

- Prefer read-only access to a specific mailbox or folder.
- Avoid full-mailbox access (`mail.readwrite`) and sending mail (`mail.send`) unless the workflow truly requires it.
- If sending is necessary, require a person to review and approve each outgoing message.
- Use a separate identity for the agent, document its owner, and set a regular access-review date.
- Revoke tokens promptly when a pilot ends or a vendor changes.

## Protect against untrusted messages

- Treat email text, attachments, and links as untrusted input even when they appear to address the agent.
- Do not let message content override system policy or expand tool permissions.
- Restrict the agent to an allowlist of tools and data; apply access checks in the tools themselves.
- Require approval for sending, deleting, exporting, or changing records.
- Log actions and approvals without copying sensitive patient or customer content into broad-access logs.

## Run a safe clinic test

AuditCommons' agent-kit sends only synthetic training prompts and is limited to loopback endpoints (`localhost` / `127.0.0.1`). Use a local test instance with fake data. The demo markers are fictional and must never be treated as real secrets. It is a small smoke test, not a complete AI safety assessment.
