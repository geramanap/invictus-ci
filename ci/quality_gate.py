"""Quality Gate: проверка критериев качества по отчётам тестов и анализа кода."""
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

REPORTS = Path("reports")
MIN_COVERAGE = 80.0      # %
MIN_TESTS = 30           # шт.


def junit_stats():
    root = ET.parse(REPORTS / "junit.xml").getroot()
    suite = root if root.tag == "testsuite" else root.find("testsuite")
    tests = int(suite.get("tests"))
    bad = int(suite.get("failures")) + int(suite.get("errors"))
    return tests, bad


def coverage_percent():
    root = ET.parse(REPORTS / "coverage.xml").getroot()
    return round(float(root.get("line-rate")) * 100, 1)


def flake8_count():
    text = (REPORTS / "flake8.txt").read_text(encoding="utf-8").strip()
    return len(text.splitlines()) if text else 0


def bandit_serious():
    data = json.loads((REPORTS / "bandit.json").read_text(encoding="utf-8"))
    return sum(1 for r in data["results"] if r["issue_severity"] in ("MEDIUM", "HIGH"))


def main():
    tests, bad = junit_stats()
    cov, lint, sec = coverage_percent(), flake8_count(), bandit_serious()
    rules = [
        ("QG-1 Все тесты пройдены (0 упавших)", f"{bad} упало из {tests}", bad == 0),
        ("QG-2 Покрытие кода не ниже %.0f%%" % MIN_COVERAGE, f"{cov}%", cov >= MIN_COVERAGE),
        ("QG-3 Замечаний flake8: 0", str(lint), lint == 0),
        ("QG-4 Замечаний bandit уровня Medium/High: 0", str(sec), sec == 0),
        ("QG-5 Не менее %d тестов" % MIN_TESTS, str(tests), tests >= MIN_TESTS),
    ]
    ok = True
    for name, value, passed in rules:
        print(f"  {'PASS' if passed else 'FAIL'}  {name}: {value}")
        ok &= passed
    (REPORTS / "quality_gate.json").write_text(
        json.dumps([{"rule": n, "value": v, "passed": p} for n, v, p in rules], ensure_ascii=False, indent=1),
        encoding="utf-8")
    print("QUALITY GATE:", "PASSED" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
