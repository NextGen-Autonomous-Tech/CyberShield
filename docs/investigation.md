# AuditCommons investigation — Phase 1

Read-only review of the current implementation. No product code was changed.
Source links below point to the relevant line in the repository.

## 1. Playbook mapping for exposed files

**Current behavior.** The API checker assigns `/.env`, `/actuator`, and `/docs`
findings to the shared API headers/CORS guide
([`verify_api.py:15`](../audit_commons/modules/verify_api.py#L15),
[`verify_api.py:159`](../audit_commons/modules/verify_api.py#L159)). That guide
does include advice to remove a served `.env` file and rotate potentially
exposed credentials ([`02-api-headers-and-cors.md:23`](../playbooks/02-api-headers-and-cors.md#L23)).
There is no standalone exposed-file/secret-response playbook. Separately, a
tracked `.env` finding from the repository scan is mapped to the JWT playbook,
which is a poor fit ([`verify_repo.py:64`](../audit_commons/modules/verify_repo.py#L64),
[`verify_repo.py:74`](../audit_commons/modules/verify_repo.py#L74)).

**Gap.** Rotation is mentioned, but the guidance is brief and mixed with
unrelated browser-header topics. The repository finding points to an unrelated
JWT guide.

**Proposed change.** Add a focused exposed-file and secret-response guide:
remove or restrict the exposure, rotate/revoke affected credentials and
sessions, check the exposure window using access logs without copying secrets,
consider repository history and downstream copies compromised, move secrets to
an appropriate secret manager, and verify remediation. Map both API and
repository exposure findings to it.

**Effort:** S. **Risk:** Low; documentation and finding links only.

**Phase 2 status:** Done — commit `9f3a1834503f6a50e8bcfd0cb7c08d21cffbc5b0`.

## 2. Reachability false positives and response bodies

**Current behavior.** `verify` sends one root GET, checks response headers,
then GETs `/.env`, `/actuator`, and `/docs`; a status from 200 through 299 is
enough to flag a path. It does not inspect the response body for `KEY=VALUE`
content ([`verify_api.py:100`](../audit_commons/modules/verify_api.py#L100),
[`verify_api.py:159`](../audit_commons/modules/verify_api.py#L159)). If an app
returns 200 for every path, it flags all three paths even when they are
catch-all pages or contain no sensitive data. The existing guide correctly
calls this a prompt to review, not proof of exposure
([`02-api-headers-and-cors.md:3`](../playbooks/02-api-headers-and-cors.md#L3)).

`verify_api` reads the root response headers and path status codes but never
iterates or saves those response bodies. Its finding includes the status, not
body content. The test explicitly returns a body marker and confirms it is not
included in findings ([`test_verify_api.py:16`](../tests/test_verify_api.py#L16)).
Other commands do inspect response bytes transiently: `agent-kit` reads at most
64 KiB to check fictional signals
([`agent_kit.py:87`](../audit_commons/modules/agent_kit.py#L87)); `watch`
hashes a bounded response stream
([`baseline.py:66`](../audit_commons/core/baseline.py#L66)). Neither writes raw
response bodies to the report or baseline.

**Gap.** Status-only detection can overstate an exposure when the app has a
catch-all route. The report records “reachable” but cannot distinguish a real
file from a generic 200 page.

**Proposed change.** Preserve the no-body-storage guarantee and label this
finding explicitly as “successful status; content not inspected.” Add a
catch-all 200 regression test. If content-aware triage is later desired, make
it a separately approved, bounded in-memory check; do not persist or print
response content.

**Effort:** S for clearer evidence and tests; M for optional content-aware
classification. **Risk:** Low for status-only clarification; Medium if parsing
responses, due to privacy and classification errors.

**Phase 2 status:** Done — commit `659f51bc565e1f3564bfd90b0388cc877930d417`.

## 3. Finding order

**Current behavior.** The terminal table iterates the findings list as given
([`cli.py:28`](../audit_commons/cli.py#L28)). `verify` concatenates API
findings before repository findings
([`cli.py:66`](../audit_commons/cli.py#L66)); each checker appends findings in
its own check order. JSON serialization uses `sort_keys=True`, which sorts
object keys, not items in the `findings` array
([`report.py:87`](../audit_commons/core/report.py#L87)).

**Gap.** Findings are **not** sorted by severity in either the table or JSON.
Their order is implementation/check order.

**Proposed change.** If easier triage is desired, define a stable severity rank
and sort once before rendering/writing, preserving source/check order for ties.

**Effort:** S. **Risk:** Low; output ordering changes may affect snapshots or
consumers that implicitly rely on the current order.

**Phase 2 status:** Done — commit `517a8ff066bbff8121def635fde114a15be0f3c3`.

## 4. Score formula and documentation

**Current behavior.** `report.py` assigns critical 35, high 20, medium 10, low
4, and info 0 points, subtracts the sum from 100, and floors at zero. Grades
are GREEN at 85+, YELLOW at 60–84, otherwise RED
([`report.py:10`](../audit_commons/core/report.py#L10),
[`report.py:19`](../audit_commons/core/report.py#L19)).

One medium, one low, and two high findings cost `10 + 4 + 20 + 20 = 54`
points, so the score is **46/100 (RED)**. Each finding contributes separately;
unknown severities default to zero points.

**Gap.** The README and generated report show the score and grade but do not
document the point values or formula
([`report.py:45`](../audit_commons/core/report.py#L45)). The score is a
heuristic, not a calibrated probability or compliance measure.

**Proposed change.** Document the exact formula, point weights, grade
thresholds, and limitations alongside the score. Do not change weights or
thresholds without explaining the impact on historical reports.

**Effort:** S. **Risk:** Low for documentation; Medium for any scoring-policy
change because scores across versions would no longer be directly comparable.

**Phase 2 status:** Done — commit `7376cecd78ec6d42cd4486175cc0ced247f5f549`.

## 5. Repository scan and empty findings

**Current behavior.** `verify` calls `verify_repo` and declares both `api` and
`repository` scan types in every report
([`cli.py:60`](../audit_commons/cli.py#L60),
[`cli.py:67`](../audit_commons/cli.py#L67)). The repository checker:

- Looks at Git-tracked filenames for `.env*`, allowing `.example`, `.sample`,
  and `.template` suffixes; it does not read their contents
  ([`verify_repo.py:31`](../audit_commons/modules/verify_repo.py#L31),
  [`verify_repo.py:62`](../audit_commons/modules/verify_repo.py#L62)).
- Recursively finds `Dockerfile*` files (excluding common virtualenv and
  dependency directories) and checks for a `USER` line or a small set of
  explicit root values ([`verify_repo.py:47`](../audit_commons/modules/verify_repo.py#L47),
  [`verify_repo.py:89`](../audit_commons/modules/verify_repo.py#L89)).
- Checks `uses:` references in workflow YAML for a 40-character commit SHA
  ([`verify_repo.py:114`](../audit_commons/modules/verify_repo.py#L114)).

The latest self-audit Actions log reported two API findings (missing CSP and
clickjacking protection) and no repository findings
([self-audit job log](https://github.com/NextGen-Autonomous-Tech/CyberShield/actions/runs/45175689081/job/137696214280)).
That was not a skipped scan: the CLI calls `verify_repo`, and the report marks
`repository` as a scan type. In the reviewed tree there are no tracked `.env`
files, both Dockerfiles set `USER appuser`, and workflow action references are
pinned, so none of these limited rules produced a repository finding.

**Gap.** An empty repository finding list means “no finding from these
particular checks,” not “the repository is secure.” The report has a scan-type
label, but no per-check counts or explicit pass/skip state. The self-audit
report is written in the job workspace and is not retained as a workflow
artifact.

**Proposed change.** Report which repository checks ran, how many tracked
filenames/Dockerfiles/workflows were inspected, and which checks were skipped.
Retain the report as a CI artifact if it is useful for review. Keep the claim
limited to the rules actually implemented.

**Effort:** M. **Risk:** Low to Medium; counts and artifacts improve
transparency, but must avoid including secret contents or sensitive paths.

## 6. Authorization and loopback enforcement

**Current behavior.** The README tells users to assess only systems they own
or have permission to assess
([`README.md:134`](../README.md#L134)), but that is guidance rather than an
authorization check.

- `verify` accepts an HTTP(S) URL and makes network GET requests; it does not
  require a loopback host ([`verify_api.py:87`](../audit_commons/modules/verify_api.py#L87)).
- `watch` also accepts remote HTTP(S) targets and makes GET requests plus a
  TLS connection for HTTPS. Its port checks are loopback-only, and its
  synthetic `/agent` POSTs run only for a literal loopback `/agent` target
  ([`baseline.py:46`](../audit_commons/core/baseline.py#L46),
  [`baseline.py:81`](../audit_commons/core/baseline.py#L81),
  [`baseline.py:101`](../audit_commons/core/baseline.py#L101)).
- `agent-kit` is loopback-only; it rejects other hosts before sending probes
  ([`agent_kit.py:20`](../audit_commons/modules/agent_kit.py#L20)).
- `attest` is local file processing and does not make network requests.

**Gap.** For `verify` and remote `watch`, the tool cannot establish ownership
or consent. Also, a remote `watch` is not passive in the strict sense: it sends
HTTP GETs and makes a TLS connection. This matters for the Phase 2 constraint
to keep active testing loopback-only.

**Proposed change.** Before implementation, decide whether that constraint
means making `verify` and all networked `watch` operations loopback-only. Keep
`agent-kit` restricted. If remote passive monitoring is desired, accept
operator-supplied observations instead of adding remote requests; otherwise
describe remote `watch` as authorized active monitoring and do not expand its
request behavior without approval.

**Effort:** M. **Risk:** High for compatibility and user expectations; changing
target restrictions affects existing remote-monitoring use.

## 7. `agent-kit` endpoint error and hosted-agent mode

**Current behavior.** `_require_loopback` accepts HTTP(S) URLs without
credentials only when the hostname is `localhost` or a literal IP that Python
classifies as loopback ([`agent_kit.py:20`](../audit_commons/modules/agent_kit.py#L20)).
Other syntactically valid hosts produce “Agent-kit sends synthetic prompts
only to literal loopback endpoints” ([`agent_kit.py:35`](../audit_commons/modules/agent_kit.py#L35)).
Tests cover rejection of a public hostname and a non-loopback IP
([`test_agent_kit.py:35`](../tests/test_agent_kit.py#L35)).

**Unclear.** The code and available logs do not identify which exact input
caused the reported message. Any non-loopback hostname/IP would cause it. If
the input was `127.0.0`, it is not accepted as a valid loopback address;
`127.0.0.1` is the intended correction. The current message gives no example.

**Gap.** A generic rejection can frustrate users with a typo. A hosted agent
may also have a different loopback namespace from the service it is meant to
test.

**Proposed change.** Add accepted examples to the error and, for the exact
`127.0.0` typo, suggest `127.0.0.1`. For hosted use, run a local harness/mock
or a same-host loopback proxy that serves synthetic fixtures; do not make the
proxy forward probes to arbitrary remote targets. This preserves the loopback
boundary.

**Effort:** S for message/tests; M for a harness. **Risk:** Low for a clearer
message; Medium for a proxy, which must not become an unrestricted forwarder.

**Phase 2 status:** Done — commit `f6ab0a76604420a6cf23b4d3aa84aec326730c69`.

## 8. `attest` signature, keys, and claims

**Current behavior.** The attestation contains `format`, UTC `created_at`,
`report_sha256`, and a signature object with algorithm, embedded public key,
key ID, and a notice. Ed25519 signs canonical JSON of those fields; the
signature value is then added. The report hash binds the exact report bytes,
which include its target, scan types, findings, and timestamp. Tool version
and a separate scope field are not recorded
([`attestation.py:45`](../audit_commons/core/attestation.py#L45),
[`attestation.py:54`](../audit_commons/core/attestation.py#L54),
[`attestation.py:68`](../audit_commons/core/attestation.py#L68)).

If `AUDIT_COMMONS_ED25519_PRIVATE_KEY` is absent, a new ephemeral private key
is generated for that invocation. If present, a base64-encoded 32-byte key is
used. The private key is not written by this code; the public key is embedded
in the attestation ([`attestation.py:21`](../audit_commons/core/attestation.py#L21),
[`attestation.py:30`](../audit_commons/core/attestation.py#L30)). Verification
checks the report digest and signature using that embedded public key
([`attestation.py:84`](../audit_commons/core/attestation.py#L84)).

**Gap.** With an ephemeral or otherwise untrusted key, verification proves
integrity of the report/attestation pair, not who produced it. It does not
prove that checks were correct, complete, authorized, or compliant. The README
already warns that the embedded key does not identify a trusted organization
([`README.md:89`](../README.md#L89)).

**Proposed change.** Make the README explicitly distinguish integrity from
identity, audit quality, authorization, coverage, and compliance. Consider
adding tool/version and policy identifiers to a versioned signed statement.
Sigstore/cosign could provide keyless identity/provenance where an organization
has an OIDC-backed CI identity; minisign could be a smaller long-lived-key
alternative. Either changes key distribution and verification semantics and
needs a migration plan.

**Effort:** S for documentation; L for adopting a new attestation format or
trust system. **Risk:** Medium to High; incompatible formats or poorly managed
keys can undermine verification or create false trust.

**Phase 2 status:** Done — commit `129556a82bf12a1d3d9528d190dbff735e368c8b`.

## 9. `watch` baseline, drift signal, and remote targets

**Current behavior.** A baseline stores the normalized target, TLS certificate
SHA-256 for HTTPS, five selected headers, a SHA-256 response-behavior digest,
an optional local-agent safety-prompt digest, open loopback ports, and the
port-check scope ([`baseline.py:16`](../audit_commons/core/baseline.py#L16),
[`baseline.py:132`](../audit_commons/core/baseline.py#L132)). It does not
store raw response bodies and does not probe the `/.env`, `/actuator`, or
`/docs` paths; those are `verify` checks.

Each snapshot makes one GET to read headers and a second GET to hash the
response status and up to 64 KiB of response content
([`baseline.py:66`](../audit_commons/core/baseline.py#L66),
[`baseline.py:115`](../audit_commons/core/baseline.py#L115)). For a local
`/agent` target, it additionally sends two fictional POST probes. There is no
normalization or masking for timestamps, CSRF tokens, or other dynamic body
values; a changing value can change the hash. The normalized target retains
its query string, so query parameters may be written into the baseline
([`baseline.py:28`](../audit_commons/core/baseline.py#L28)).

**Diff quality.** The CLI reports a detected change, but body/TLS/prompt
changes are generic messages such as “HTTP response behavior changed.” Header
changes name the header; a newly opened local port names the port. It does not
show before/after values or explain which body portion changed
([`baseline.py:158`](../audit_commons/core/baseline.py#L158)). Tests confirm
these categories, not a detailed diff
([`test_drift_watch.py:6`](../tests/test_drift_watch.py#L6)).

**Gap.** Dynamic responses can create noisy alerts; the user gets little
information to triage a body-hash change. Query strings may contain sensitive
parameters. Remote targets are already accepted, but their GETs/TLS check are
active network observations, not passive collection. Only port checks and
agent POST probes are loopback-confined.

**Proposed change.** Keep raw-body non-retention. Redact or reject query
strings in persisted target identifiers; clearly document dynamic-content
false positives. Consider an explicitly configured normalization profile and
a safe diff summary that never prints body content. For truly passive remote
monitoring, ingest externally collected metadata; keep direct active testing
loopback-only unless separately approved.

**Effort:** M for target redaction and clearer diff/metadata; L for configurable
normalization or passive ingestion. **Risk:** Medium; normalization can hide
meaningful changes, while query redaction can make distinct targets ambiguous.

**Phase 2 status:** Done — commit `05f6462daedd5b4c642ccda861972db8c0a64c02`.

## Phase 1 summary

The implementation has useful safety properties—`verify` discards path
bodies, `agent-kit` is loopback-only, and `watch` limits port checks to
loopback—but the score and empty repository results need clearer explanation.
The main decisions to resolve before Phase 2 are the loopback boundary for
`verify`/remote `watch`, how to reduce 200-catch-all false positives without
retaining bodies, whether to version the attestation format, and which report
transparency improvements to prioritize.
