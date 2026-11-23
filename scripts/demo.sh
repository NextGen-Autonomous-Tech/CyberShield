#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$repo_root"

PYTHON="${PYTHON:-python3}"
CLI="${AUDIT_COMMONS_BIN:-audit-commons}"
work_dir="$(mktemp -d "${TMPDIR:-/tmp}/audit-commons-demo.XXXXXX")"
server_pid=""

say() {
    printf '\n==> %s\n' "$1"
}

stop_server() {
    if [[ -n "$server_pid" ]]; then
        kill "$server_pid" 2>/dev/null || true
        wait "$server_pid" 2>/dev/null || true
        server_pid=""
    fi
}

cleanup() {
    stop_server
    rm -rf "$work_dir"
}
trap cleanup EXIT

if ! command -v "$CLI" >/dev/null 2>&1; then
    printf 'Cannot find %s; install the project with python -m pip install -e ".[dev]".\n' "$CLI" >&2
    exit 2
fi

say "Choose an unused localhost port and prepare temporary vulnerable/fixed app copies."
port="$("$PYTHON" -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1]); s.close()')"
"$PYTHON" - "$repo_root/examples/vulnerable_clinic_app/app.py" "$work_dir" "$port" <<'PY'
from pathlib import Path
import sys

source_path, work_dir, port = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
source = source_path.read_text(encoding="utf-8")
if source.count("port=5000") != 1:
    raise SystemExit("Expected the example app to define its loopback port once.")
vulnerable = source.replace("port=5000", f"port={port}")
(work_dir / "vulnerable_app.py").write_text(vulnerable, encoding="utf-8")

def replace_once(text: str, old: str, new: str) -> str:
    if text.count(old) != 1:
        raise SystemExit(f"Could not uniquely apply demo fix: {old!r}")
    return text.replace(old, new, 1)

fixed = vulnerable
fixed = replace_once(
    fixed,
    'response.headers["Access-Control-Allow-Origin"] = "*"',
    'response.headers["Access-Control-Allow-Origin"] = "https://clinic.example"',
)
fixed = replace_once(
    fixed,
    '    response.headers["Access-Control-Allow-Methods"] = "*"\n    return response',
    '    response.headers["Access-Control-Allow-Methods"] = "GET, POST"\n'
    "    response.headers[\"Content-Security-Policy\"] = \"default-src 'self'; frame-ancestors 'none'\"\n"
    '    response.headers["X-Frame-Options"] = "DENY"\n'
    "    return response",
)
fixed = replace_once(
    fixed,
    '@app.get("/.env")\ndef fake_environment_file():\n'
    '    return "DEMO_MODE=true\\nDEMO_MARKER=not-a-real-credential\\n"\n\n\n',
    "",
)
(work_dir / "fixed_app.py").write_text(fixed, encoding="utf-8")
PY

wait_for_root() {
    local log_file="$1"
    local url="http://127.0.0.1:$port/"
    for _ in {1..30}; do
        if curl --silent --fail --output /dev/null --max-time 1 "$url"; then
            return 0
        fi
        if ! kill -0 "$server_pid" 2>/dev/null; then
            cat "$log_file" >&2
            printf 'Clinic demo app exited before its root endpoint became ready.\n' >&2
            return 1
        fi
        sleep 1
    done
    cat "$log_file" >&2
    printf 'Timed out waiting for %s\n' "$url" >&2
    return 1
}

start_server() {
    local app_file="$1"
    local log_file="$2"
    "$PYTHON" "$app_file" >"$log_file" 2>&1 &
    server_pid=$!
    wait_for_root "$log_file"
}

before_report="$work_dir/before-report.json"
after_report="$work_dir/after-report.json"
attestation_before="$work_dir/before-attestation.json"
attestation_after="$work_dir/after-attestation.json"
baseline="$work_dir/before-fix-baseline.json"
target="http://127.0.0.1:$port/"

say "Start the intentionally vulnerable clinic app on loopback and wait for its root endpoint."
start_server "$work_dir/vulnerable_app.py" "$work_dir/vulnerable.log"

say "Run verify before fixes; require a RED report with findings sorted by severity."
"$CLI" verify --url "$target" --repo "$repo_root" --out "$before_report"
"$PYTHON" - "$before_report" <<'PY'
import json
import sys

report = json.load(open(sys.argv[1], encoding="utf-8"))
rank = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
severities = [item["severity"].lower() for item in report["findings"]]
if report["grade"] != "RED":
    raise SystemExit(f"Expected RED before fixes, got {report['grade']}.")
if [rank.get(item, 4) for item in severities] != sorted(rank.get(item, 4) for item in severities):
    raise SystemExit("Before-fix findings are not sorted by severity.")
print(f"Verified before-fix score: {report['score']}/100 ({report['grade']}).")
PY

say "Attest the before-fix report so its integrity can be checked later."
"$CLI" attest --report "$before_report" --out "$attestation_before"

say "Initialize watch baseline against the vulnerable loopback app."
"$CLI" watch --target "$target" --baseline "$baseline" --init

say "Stop the vulnerable app, apply API security fixes in a temporary copy, then restart it."
stop_server
start_server "$work_dir/fixed_app.py" "$work_dir/fixed.log"

say "Run verify after fixes; require a higher score and severity-sorted findings."
"$CLI" verify --url "$target" --repo "$repo_root" --out "$after_report"
"$PYTHON" - "$before_report" "$after_report" <<'PY'
import json
import sys

before = json.load(open(sys.argv[1], encoding="utf-8"))
after = json.load(open(sys.argv[2], encoding="utf-8"))
rank = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4}
severities = [item["severity"].lower() for item in after["findings"]]
if after["score"] <= before["score"]:
    raise SystemExit(
        f"Expected a higher score after fixes ({before['score']} -> {after['score']})."
    )
if [rank.get(item, 4) for item in severities] != sorted(rank.get(item, 4) for item in severities):
    raise SystemExit("After-fix findings are not sorted by severity.")
print(
    f"Verified score improvement: {before['score']}/100 -> "
    f"{after['score']}/100 ({after['grade']})."
)
PY

say "Attest the after-fix report."
"$CLI" attest --report "$after_report" --out "$attestation_after"

say "Compare the fixed app with the pre-fix watch baseline and require a drift alert."
set +e
"$CLI" watch --target "$target" --baseline "$baseline"
watch_status=$?
set -e
if [[ "$watch_status" -ne 1 ]]; then
    printf 'Expected watch to report drift with exit code 1; got %s.\n' "$watch_status" >&2
    exit 1
fi

say "Demo complete: the temporary app copies, reports, attestations, and baseline will be removed."
