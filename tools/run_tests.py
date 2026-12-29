"""Zero-dependency unittest runner with stdlib trace coverage and JUnit XML output."""

from __future__ import annotations

import ast
import json
import sys
import time
import trace
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = ROOT / "src" / "cohort_cliff"


def _executable_lines(py_file: Path) -> set[int]:
    """Return executable statement line numbers in a Python source file."""
    source = py_file.read_text(encoding="utf-8")
    tree = ast.parse(source, filename=str(py_file))
    lines: set[int] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.stmt):
            if (
                isinstance(node, ast.Expr)
                and isinstance(node.value, ast.Constant)
                and isinstance(node.value.value, str)
            ):
                continue
            if isinstance(node, ast.ImportFrom) and node.module == "__future__":
                continue
            lines.add(node.lineno)
    return lines


class _RecordingResult(unittest.TextTestResult):
    def __init__(self, stream, descriptions, verbosity):
        super().__init__(stream, descriptions, verbosity)
        self.case_records: list[tuple[str, str, float, str | None]] = []
        self._start = 0.0

    def startTest(self, test):
        super().startTest(test)
        self._start = time.perf_counter()

    def addSuccess(self, test):
        super().addSuccess(test)
        dur = time.perf_counter() - self._start
        self.case_records.append((test.__class__.__name__, test._testMethodName, dur, None))

    def addFailure(self, test, err):
        super().addFailure(test, err)
        dur = time.perf_counter() - self._start
        msg = self._exc_info_to_string(err, test)
        self.case_records.append((test.__class__.__name__, test._testMethodName, dur, msg))

    def addError(self, test, err):
        super().addError(test, err)
        dur = time.perf_counter() - self._start
        msg = self._exc_info_to_string(err, test)
        self.case_records.append((test.__class__.__name__, test._testMethodName, dur, msg))


def _discover_and_run() -> _RecordingResult:
    loader = unittest.TestLoader()
    suite = loader.discover(str(ROOT / "tests"), pattern="test_*.py")
    runner = unittest.TextTestRunner(verbosity=1, resultclass=_RecordingResult)
    result = runner.run(suite)
    assert isinstance(result, _RecordingResult)
    return result


def main() -> int:
    sys.path.insert(0, str(ROOT / "src"))
    tracer = trace.Trace(count=1, trace=0)
    result = tracer.runfunc(_discover_and_run)

    counts = tracer.results().counts
    covered_by_file: dict[Path, set[int]] = {}
    for (fname, lineno), hit in counts.items():
        if hit > 0:
            p = Path(fname).resolve()
            covered_by_file.setdefault(p, set()).add(lineno)

    total_exec = 0
    total_cov = 0
    file_stats: dict[str, dict[str, object]] = {}
    for py_file in sorted(SRC_DIR.glob("*.py")):
        if py_file.name == "__main__.py":
            continue
        exec_lines = _executable_lines(py_file)
        hits = covered_by_file.get(py_file.resolve(), set()) & exec_lines
        total_exec += len(exec_lines)
        total_cov += len(hits)
        pct = round(100.0 * len(hits) / len(exec_lines), 2) if exec_lines else 100.0
        file_stats[str(py_file.relative_to(ROOT))] = {
            "covered_lines": len(hits),
            "executable_lines": len(exec_lines),
            "percent_covered": pct,
            "missing_lines": sorted(exec_lines - hits),
        }

    overall_pct = round(100.0 * total_cov / total_exec, 2) if total_exec else 100.0
    cov_payload = {
        "totals": {
            "tests_total": result.testsRun,
            "failures": len(result.failures),
            "errors": len(result.errors),
            "covered_lines": total_cov,
            "executable_lines": total_exec,
            "percent_covered": overall_pct,
        },
        "files": file_stats,
    }
    (ROOT / "coverage.json").write_text(json.dumps(cov_payload, indent=2) + "\n", encoding="utf-8")

    ts = ET.Element(
        "testsuite",
        name="customer-cohort-profitability-cliff",
        tests=str(result.testsRun),
        failures=str(len(result.failures)),
        errors=str(len(result.errors)),
    )
    for cls_name, meth, dur, err in result.case_records:
        tc = ET.SubElement(ts, "testcase", classname=cls_name, name=meth, time=f"{dur:.4f}")
        if err:
            fail = ET.SubElement(tc, "failure")
            fail.text = err
    ET.ElementTree(ts).write(ROOT / "junit.xml", encoding="utf-8", xml_declaration=True)

    print(
        f"Ran {result.testsRun} tests | Line coverage: {overall_pct:.2f}% "
        f"({total_cov}/{total_exec} lines)"
    )
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main())
