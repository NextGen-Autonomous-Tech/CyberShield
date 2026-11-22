# API headers, CORS, and public routes

This check makes a small number of ordinary GET requests to the service root
and to `/.env`, `/actuator`, and `/docs`. It discards response bodies. A path
that answers with a successful status is a prompt for an owner to review; it
does not prove that the response contains sensitive information.

## Start with the browser-facing headers

- **HSTS:** enable only after HTTPS is correctly available across the intended
  hostnames. Start with a conservative `max-age`; add subdomains only after
  checking them.
- **Content Security Policy:** begin with `Content-Security-Policy-Report-Only`
  if you need to discover which existing pages depend on external content.
  Remove unnecessary sources before enforcing the policy.
- **Framing protection:** set a suitable CSP `frame-ancestors` directive or
  `X-Frame-Options` for older clients.
- **CORS:** name the exact web origins that need access. `*` is not a suitable
  shortcut for an authenticated service. Avoid reflecting arbitrary origins.

## Review routes without exposing data

Check whether `/actuator` or `/docs` is meant to be public. Disable, restrict,
or authenticate administrative and interactive documentation routes as
appropriate. If `/.env` is served, remove it from the web root and rotate any
credentials that might have been present. AuditCommons never reads a path's
response body.

## Re-test

Run the check again after a change, then test the user-facing application in a
browser. Coordinate with the service owner before checking a system you do not
control.
