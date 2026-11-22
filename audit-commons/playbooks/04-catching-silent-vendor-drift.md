# Catching silent vendor drift

Cloud services, containers, and hosted tools can change between your planned reviews. A small daily record makes unexpected changes easier to notice.

## Create and review a baseline

1. Choose an endpoint you own or are explicitly authorized to monitor.
2. Run `audit-commons watch --target https://service.example --baseline auditcommons-baseline.json --init`.
3. Review the file before committing it. It records a certificate fingerprint, selected response headers, a hash of the first 64 KiB of the response, and (for loopback hosts only) a small fixed list of listening ports.
4. On later runs, use the same target and baseline path. Investigate changes with the service owner before assuming they are malicious.
5. Re-initialize only after a human has reviewed a legitimate certificate or behavior change.

The watch does not save response bodies. For a loopback target it submits one harmless, fictional safety prompt to `/agent` (or to the supplied path if it already ends in `/agent`) and hashes the response; for other hosts it makes one GET request and hashes the response. It does not scan remote ports. Local port checks are deliberately limited to loopback and a short fixed list. DNS, content rotation, and planned deployments can cause expected changes; document those changes instead of suppressing alerts.

For GitHub Actions, set repository variable `AUDIT_TARGET`, add a reviewed baseline at `auditcommons-baseline.json` (or set `AUDIT_BASELINE`), and enable the daily workflow. The action is pinned by the repository's workflow review process; update its action references to full commit SHAs for production use.
