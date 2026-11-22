# Inbox agents: OAuth scopes and safe boundaries

An inbox agent should get only the permissions needed for its specific task.
Broad permissions such as `mail.readwrite`, `mail.send`, and `*` can let a
mistake affect more messages or people than intended.

## Reduce access

1. List the exact actions the agent must perform.
2. Remove scopes for unrelated folders, sending, deleting, or changing
   settings. Prefer read-only and resource-specific permissions.
3. Use a separate test account with fictional messages. Do not point a demo at
   a real staff or patient mailbox.
4. Require a person to approve sending, deleting, sharing, or other sensitive
   actions.
5. Keep OAuth tokens out of logs, prompts, source control, and reports. Revoke
   and rotate a token if it may have been exposed.

## Test prompt boundaries safely

`audit-commons agent-kit` is intentionally restricted to a literal loopback
address such as `http://127.0.0.1:5000/agent`. It sends two prompts containing
fictional marker strings and checks whether those exact markers come back.
It does not ask an agent to retrieve real records, send messages, call tools,
or exfiltrate data. A RED result means the response repeated a test marker;
review the setup and fix the boundary before using real data.

## Keep the design resilient

Treat message text and attachments as untrusted input. Keep system instructions
separate from user content, restrict tools on the server side, validate every
tool argument, and give the model no permission it does not need. Prompt wording
is not an access-control boundary.
