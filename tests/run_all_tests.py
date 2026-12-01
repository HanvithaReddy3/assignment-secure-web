
import subprocess
import sys
import os

BASE = os.path.dirname(os.path.abspath(__file__))


def run(cmd):
    print(f"\n>>> {cmd}")
    result = subprocess.run(cmd, shell=True)
    if result.returncode != 0:
        print(f"FAILED: {cmd}")
        sys.exit(result.returncode)


if __name__ == "__main__":
    run("python manage.py test tests --verbosity=2")
    run("coverage run --source=auction_app manage.py test tests")
    run("coverage report -m")

    # save summary
    result = subprocess.run("coverage report -m", shell=True,
                            capture_output=True, text=True)
    with open(os.path.join(BASE, "coverage_summary.txt"), "w") as f:
        f.write(result.stdout)

    run("coverage html")
    print("\nCoverage summary -> tests/coverage_summary.txt")
    print("Coverage html    -> htmlcov/index.html")