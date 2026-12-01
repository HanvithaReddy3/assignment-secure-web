import subprocess
import sys


def run(cmd):
    print(f"\n>>> {cmd}")
    result = subprocess.run(cmd, shell=True)
    if result.returncode != 0:
        print(f"FAILED: {cmd}")
        sys.exit(result.returncode)


if __name__ == "__main__":
    run("python manage.py test tests --verbosity=2")
    run("coverage run --source='.' manage.py test tests")
    run("coverage report -m")
    run("coverage html")
    print("\nCoverage HTML: htmlcov/index.html")