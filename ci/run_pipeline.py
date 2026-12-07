"""Локальный запуск конвейера: Git -> Build -> Test -> Analysis -> Quality Gate -> Deploy.
Выполняет те же команды, что и файл .github/workflows/ci.yml."""
import json
import os
import shutil
import subprocess  # nosec B404
import sys
import time
import zipfile
from pathlib import Path

PY = sys.executable
R = Path("reports")


def run(cmd, out=None):
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)  # nosec B603
    text = res.stdout + res.stderr
    if out:
        Path(out).write_text(res.stdout, encoding="utf-8")
    return res.returncode, text


def git_info():
    code, sha = run(["git", "rev-parse", "--short", "HEAD"])
    code2, msg = run(["git", "log", "-1", "--pretty=%s"])
    if code or code2:
        return "no-git", "(репозиторий git не найден)"
    return sha.strip(), msg.strip()


def stage_git():
    sha, msg = git_info()
    print(f"  коммит {sha}: {msg}")
    return 0, sha


def stage_build():
    code, text = run([PY, "-m", "pip", "install", "-q", "-r", "requirements.txt"])
    if code:
        print(text)
        return code, ""
    code, text = run([PY, "-m", "compileall", "-q", "invictus"])
    if code:
        print(text)
        return code, ""
    Path("dist").mkdir(exist_ok=True)
    sha = git_info()[0]
    archive = Path("dist") / f"invictus-1.0.0-{sha}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for f in Path("invictus").rglob("*.py"):
            z.write(f)
        z.write("requirements.txt")
    print(f"  зависимости установлены, код скомпилирован, собран {archive}")
    return 0, ""


def stage_test():
    R.mkdir(exist_ok=True)
    code, text = run([PY, "-m", "pytest", "--junitxml=reports/junit.xml", "--cov=invictus",
                      "--cov-report=xml:reports/coverage.xml", "--cov-report=html:reports/htmlcov",
                      "--cov-report=term-missing", "-q"], out="reports/pytest.txt")
    print("\n".join("  " + ln for ln in text.strip().splitlines()[-14:]))
    return code, ""


def stage_analysis():
    c1, _ = run([PY, "-m", "flake8", "."], out="reports/flake8.txt")
    c2, _ = run([PY, "-m", "bandit", "-q", "-r", "invictus", "-f", "json", "-o", "reports/bandit.json"])
    print(f"  flake8: {'замечаний нет' if c1 == 0 else 'есть замечания (reports/flake8.txt)'}")
    print("  bandit: отчёт reports/bandit.json")
    return 0, ""          # итог решает Quality Gate


def stage_gate():
    code, text = run([PY, "ci/quality_gate.py"])
    print(text.rstrip())
    return code, ""


def stage_deploy():
    env = dict(os.environ, RELEASE=git_info()[0])
    res = subprocess.run([PY, "ci/deploy.py"], capture_output=True, text=True,  # nosec B603
                         env=env, check=False)
    print(res.stdout.rstrip())
    return res.returncode, ""


STAGES = [("Git", stage_git), ("Build", stage_build), ("Test", stage_test),
          ("Analysis", stage_analysis), ("Quality Gate", stage_gate), ("Deploy", stage_deploy)]


def main():
    for d in ("reports", "dist", "deploy"):
        shutil.rmtree(d, ignore_errors=True)
    R.mkdir()
    results, failed, sha = [], None, "no-git"
    for name, fn in STAGES:
        if failed:
            results.append((name, "SKIPPED", 0.0))
            continue
        print(f"\n=== Stage: {name} ===")
        t0 = time.time()
        code, extra = fn()
        dt = round(time.time() - t0, 1)
        if name == "Git":
            sha = extra
        results.append((name, "PASSED" if code == 0 else "FAILED", dt))
        if code:
            failed = name
    print("\n=== Pipeline summary ===")
    for name, st, dt in results:
        print(f"  {name:<13} {st:<8} {dt}s")
    status = "failure" if failed else "success"
    subprocess.run([PY, "ci/notify.py", status, failed or "-", sha], check=False)  # nosec B603
    (R / "pipeline_summary.json").write_text(json.dumps(
        {"commit": sha, "status": status, "failed_stage": failed,
         "stages": [{"stage": n, "status": s, "seconds": d} for n, s, d in results]},
        ensure_ascii=False, indent=1), encoding="utf-8")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
