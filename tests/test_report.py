from audit_commons.core.report import build_report, render_markdown


def test_markdown_report_explains_score_formula_and_limitations():
    report = build_report("http://127.0.0.1", [])

    scoring_lines = [
        line for line in render_markdown(report).splitlines() if line.startswith("- **Scoring:**")
    ]

    assert scoring_lines == [
        "- **Scoring:** 100 minus per-finding points (critical 35, high 20, medium 10, "
        "low 4, info 0), floored at 0; GREEN 85+, YELLOW 60-84, RED below 60. "
        "Heuristic, not a calibrated probability or compliance measure; compare scores "
        "only with the same version of the weights."
    ]


def test_report_sorts_findings_by_severity_stably():
    findings = [
        {"severity": "low", "title": "first low"},
        {"severity": "high", "title": "first high"},
        {"severity": "critical", "title": "critical"},
        {"severity": "high", "title": "second high"},
        {"severity": "info", "title": "info"},
        {"severity": "medium", "title": "medium"},
    ]

    report = build_report("http://127.0.0.1", findings)

    assert [finding["title"] for finding in report["findings"]] == [
        "critical",
        "first high",
        "second high",
        "medium",
        "first low",
        "info",
    ]
    assert [finding["title"] for finding in findings] == [
        "first low",
        "first high",
        "critical",
        "second high",
        "info",
        "medium",
    ]
