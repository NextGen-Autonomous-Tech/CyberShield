# Keycloak and JWT hardening

Use this guide when a report flags an unsigned JWT algorithm or a token without
an expiration. AuditCommons only decodes the token header and claims. It does
not verify the signature, contact Keycloak, or prove that a token is accepted.
Use a made-up test token; never paste a live patient, staff, or customer token
into a terminal command or report.

## A safe first pass

1. In Keycloak, identify the client and the realm that issue the token.
2. Confirm the client expects a signed token. Do not allow the `none`
   algorithm. Configure services to allow only the signing algorithm they
   actually use.
3. Give access tokens a short lifetime suitable for the application. Confirm
   each API validates `exp`, `iss`, `aud`, and the signature.
4. Review refresh-token lifetime and rotation. Revoke sessions when an account
   or device is lost.
5. Test with a non-production account and a token issued by a test realm.

## What “fixed” should look like

The application rejects unsigned or expired tokens and accepts a valid token
from the expected issuer for the intended audience. An `exp` claim alone is not
proof that a service checks it. Ask the person responsible for identity to
record the relevant configuration and a safe test result.

## Helpful references

Read the current Keycloak documentation for your deployed version before
changing realm settings. Make one change at a time and keep a rollback path.
