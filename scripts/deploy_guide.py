"""Deployment helper for SyllabusScope on GenLayer StudioNet."""

import subprocess
import sys


def main() -> int:
    cmds = [
        ["genvm-lint", "check", "contracts/SyllabusScope.py"],
        ["pytest", "tests", "-v"],
        ["genlayer", "network", "info"],
        ["genlayer", "deploy", "--contract", "contracts/SyllabusScope.py"],
    ]
    for cmd in cmds:
        print(f"Running: {' '.join(cmd)}")
        res = subprocess.run(cmd)
        if res.returncode != 0:
            print(f"Command failed with code {res.returncode}: {' '.join(cmd)}")
            return res.returncode
    return 0


if __name__ == "__main__":
    sys.exit(main())
