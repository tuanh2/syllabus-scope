"""CLI interaction helper for SyllabusScope using genlayer CLI."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path


def sha256_file(path: str) -> str:
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description="Interact with deployed SyllabusScope contract")
    parser.add_argument("--contract", required=True, help="Deployed StudioNet contract address")
    parser.add_argument("--action", choices=["totals", "list", "hash-sample"], default="totals")
    parser.add_argument("--file", default="samples/syllabus_cs301.md")
    args = parser.parse_args()

    if args.action == "hash-sample":
        print(json.dumps({"file": args.file, "sha256": sha256_file(args.file)}, indent=2))
        return
    if args.action == "totals":
        subprocess.run(["genlayer", "call", args.contract, "get_totals"], check=True)
    elif args.action == "list":
        subprocess.run(["genlayer", "call", args.contract, "list_syllabuses"], check=True)
        subprocess.run(["genlayer", "call", args.contract, "list_exams"], check=True)


if __name__ == "__main__":
    main()
