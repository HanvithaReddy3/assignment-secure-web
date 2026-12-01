
import os
import subprocess
import sys

TESTS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(TESTS_DIR)
APP_DIR = os.path.join(PROJECT_ROOT, "auction_app")
OUT = os.path.join(TESTS_DIR, "sast")
os.makedirs(OUT, exist_ok=True)


def run(cmd_list, out_name):
    print(f">>> {' '.join(cmd_list)}")
    result = subprocess.run(cmd_list, capture_output=True, text=True,
                            cwd=PROJECT_ROOT)
    path = os.path.join(OUT, out_name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(f"$ {' '.join(cmd_list)}\n\n")
        f.write(result.stdout or "")
        if result.stderr:
            f.write("\n--- stderr ---\n")
            f.write(result.stderr)
    print(f"saved -> {path}")
    if result.stdout:
        print(result.stdout[:400])


def _has_module(py, mod):
    try:
        r = subprocess.run([py, "-m", mod, "--help"],
                           capture_output=True, text=True)
        return r.returncode == 0
    except Exception:
        return False


if __name__ == "__main__":
    py = sys.executable
    print(f"python  = {py}")
    print(f"app dir = {APP_DIR}\n")

    run([py, "-m", "bandit", "-r", APP_DIR, "-f", "txt"],
        "bandit_report.txt")
    run([py, "-m", "bandit", "-r", APP_DIR, "-f", "json"],
        "bandit_report.json")

    if _has_module(py, "semgrep"):
        run([py, "-m", "semgrep", "--config=auto", APP_DIR, "--text"],
            "semgrep_report.txt")
    else:
        print("semgrep not installed in this interpreter - skipping")

    print("\nSAST reports written to tests/sast/")