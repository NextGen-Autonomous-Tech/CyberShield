"""Daily snapshot comparison for small service and device deployments."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from audit_commons.core.baseline import (
    diff_baseline,
    load_baseline,
    snapshot_target,
    write_baseline,
)


def watch_target(
    target: str,
    baseline_path: Path,
    initialize: bool = False,
) -> dict[str, Any]:
    current = snapshot_target(target)
    if initialize:
        write_baseline(current, baseline_path)
        return {"initialized": True, "changes": [], "snapshot": current}
    previous = load_baseline(baseline_path)
    if previous.get("target") != current["target"]:
        raise ValueError("Baseline target does not match the requested target.")
    changes = diff_baseline(previous, current)
    return {"initialized": False, "changes": changes, "snapshot": current}
