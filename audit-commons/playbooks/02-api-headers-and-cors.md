# API headers and CORS

These settings reduce common browser-side risks. They do not replace authentication or access control.

## Security headers

- **HSTS:** For a site that is fully HTTPS, return `Strict-Transport-Security` with an organization-approved `max-age`. Add `includeSubDomains` only after every subdomain supports HTTPS.
- **Content Security Policy:** Start with `Content-Security-Policy-Report-Only` if you need to discover breakage, then enforce a policy. Avoid broad `*` sources and inline scripts where practical.
- **Clickjacking protection:** Use CSP `frame-ancestors` or `X-Frame-Options` appropriate to the product. Do not allow arbitrary framing for a sign-in or sensitive workflow.

## CORS

1. List the exact browser origins that need to call the API.
2. Do not reflect arbitrary `Origin` values or use `Access-Control-Allow-Origin: *` for sensitive APIs.
3. Do not combine wildcard origins with credentialed browser requests.
4. Keep methods and request headers narrow, and ensure responses vary correctly by `Origin` when needed.

## Sensitive routes

Do not serve `.env`, debug consoles, API documentation, or actuator/admin endpoints to the public internet unless deliberately protected. AuditCommons uses HEAD requests for its small path check and does not request the response body.
