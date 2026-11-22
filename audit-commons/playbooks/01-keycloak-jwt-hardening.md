# Keycloak and JWT hardening

Use this checklist when an app accepts Keycloak-issued access tokens. It is written for a developer and a service owner working together.

## A practical first pass

1. In Keycloak, use a dedicated client for each application or service. Avoid sharing one client secret across unrelated applications.
2. Keep access tokens short-lived. Set and validate `exp`; use refresh-token rotation and revocation where the application needs longer sessions.
3. Configure each API with the expected issuer and audience. Reject a token intended for a different service.
4. Allowlist the signing algorithm configured for your realm. Reject `alg: none`; do not choose a verification algorithm based on an untrusted token header.
5. Validate signature, issuer, audience, expiry, and not-before time in the application. Decoding a token is not validation.
6. Store client secrets in a managed secret store or deployment secret, not source control, images, or logs.
7. Test a valid token, an expired token, a wrong-audience token, and a token with a bad signature in a non-production environment.

## Avoid

- Pasting a production bearer token into a ticket, chat, or an online decoder.
- Treating the presence of a JWT as proof that it is authentic.
- Disabling issuer/audience checks to make integration tests pass.

AuditCommons' optional JWT check only decodes claims and looks for a missing expiration or `alg: none`. It never verifies signatures and the token is not sent to the target.
