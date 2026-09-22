from __future__ import annotations

import time
from collections import defaultdict
from dataclasses import dataclass


@dataclass(frozen=True)
class _TestResult:
    nodeid: str
    outcome: str  # passed|failed|skipped
    duration_s: float


_RESULTS: list[_TestResult] = []
_SESSION_START: float | None = None


def _pretty_test_name(nodeid: str) -> str:
    # nodeid format: path/to/file.py::test_name[params]
    parts = nodeid.split("::")
    if len(parts) >= 2:
        return "::".join(parts[1:])
    return nodeid


def _pretty_file(nodeid: str) -> str:
    return nodeid.split("::")[0]


def pytest_sessionstart(session):
    global _RESULTS, _SESSION_START
    _RESULTS = []
    _SESSION_START = time.time()


def pytest_runtest_logreport(report):
    # Collect only the call outcome (ignore setup/teardown)
    if report.when != "call":
        return

    # xfail/xpass show as skipped/passed with extra flags; keep simple outcome.
    outcome = getattr(report, "outcome", "unknown")
    duration = float(getattr(report, "duration", 0.0))

    _RESULTS.append(_TestResult(nodeid=report.nodeid, outcome=outcome, duration_s=duration))


def pytest_terminal_summary(terminalreporter, exitstatus, config):
    results = list(_RESULTS)
    if not results:
        return

    by_file: dict[str, list[_TestResult]] = defaultdict(list)
    for r in results:
        by_file[_pretty_file(r.nodeid)].append(r)

    passed = sum(1 for r in results if r.outcome == "passed")
    failed = sum(1 for r in results if r.outcome == "failed")
    skipped = sum(1 for r in results if r.outcome == "skipped")
    total = len(results)

    suites_total = len(by_file)
    suites_passed = sum(1 for _, rs in by_file.items() if all(r.outcome == "passed" for r in rs))

    duration_s = (time.time() - _SESSION_START) if isinstance(_SESSION_START, (int, float)) else None

    terminalreporter.write_line("")
    for file_path, rs in sorted(by_file.items()):
        file_ok = all(r.outcome == "passed" for r in rs)
        header = ("PASS" if file_ok else "FAIL") + f"  {file_path}"
        terminalreporter.write_line(header)

        for idx, r in enumerate(rs, start=1):
            name = _pretty_test_name(r.nodeid)
            ms = int(round(r.duration_s * 1000))
            status = "\u2713" if r.outcome == "passed" else ("\u2717" if r.outcome == "failed" else "-")
            terminalreporter.write_line(f"  {idx:>2}. {status} {name} ({ms} ms)")

    terminalreporter.write_line("")
    terminalreporter.write_line(f"Test Suites: {suites_passed} passed, {suites_total} total")
    if skipped:
        terminalreporter.write_line(f"Tests:      {passed} passed, {failed} failed, {skipped} skipped, {total} total")
    else:
        terminalreporter.write_line(f"Tests:      {passed} passed, {failed} failed, {total} total")

    if duration_s is not None:
        terminalreporter.write_line(f"Time:       {duration_s:.2f}s")
