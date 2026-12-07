"""Развёртывание (Deploy) в учебную среду staging с проверкой работоспособности (health check)."""
import os
import shutil
import subprocess  # nosec B404
import sys
import time
import urllib.request
from pathlib import Path

PORT = os.environ.get("DEPLOY_PORT", "5555")


def main():
    release = os.environ.get("RELEASE", "local")
    target = Path("deploy") / "staging" / f"release-{release}"
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree("invictus", target / "invictus", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy("requirements.txt", target / "requirements.txt")
    print(f"  файлы скопированы в {target}")
    env = dict(os.environ, PORT=PORT)
    proc = subprocess.Popen([sys.executable, "-m", "invictus.app"], cwd=target, env=env,  # nosec B603
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ok = False
    try:
        for _ in range(40):
            try:
                url = f"http://127.0.0.1:{PORT}/health"
                with urllib.request.urlopen(url, timeout=1) as resp:  # nosec B310
                    body = resp.read().decode()
                    ok = resp.status == 200 and '"status":"ok"' in body.replace(" ", "")
                    print(f"  health check: HTTP {resp.status} {body.strip()}")
                    break
            except OSError:
                time.sleep(0.25)
    finally:
        proc.terminate()
        proc.wait(timeout=5)
    print("DEPLOY:", "OK" if ok else "FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
