
import argparse
import json
import subprocess
import sys
from collections import defaultdict
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LOG_FILE = PROJECT_ROOT / "logs" / "service.jsonl"


def run_tests(timeout):
    command = [
        sys.executable,
        "-m",
        "pytest",
        "-v",
        "-p",
        "no:cacheprovider",
        f"--basetemp={PROJECT_ROOT / 'artifacts' / 'pytest-temp'}",
        "tests/test_api.py",
        "tests/test_failure.py"
    ]

    print("Starting pytest...")
    try:
        result = subprocess.run(
            command,
            cwd=PROJECT_ROOT,
            timeout=timeout,
            check=False
        )
        return result.returncode
    except subprocess.TimeoutExpired:
        print(f"Tests exceeded the timeout of {timeout} seconds.")
        return 124


def generate_report(log_file):
    if not log_file.exists():
        print(f"Log file does not exist: {log_file}")
        print("No data available for the report.")
        return 0

    requests = {}
    malformed_lines = 0

    with log_file.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            if not line.strip():
                continue

            try:
                record = json.loads(line)
            except json.JSONDecodeError:
                malformed_lines += 1
                print(f"Warning: invalid JSON on line {line_number}")
                continue

            version = record.get("version")
            request_id = record.get("request_id")

            if not version or not request_id:
                continue

            key = (version, request_id)

            requests[key] = {
                "version": version,
                "status": str(record.get("status", "unknown")),
                "event": record.get("event", "unknown")
            }

    if not requests:
        print("No valid request records found.")
        return 0

    statistics = defaultdict(int)

    for record in requests.values():
        statistics[(record["version"], record["status"])] += 1

    print("\nSubmission request report")
    print("=" * 45)
    print(f"{'Version':<12} {'Status':<12} {'Requests':<10}")
    print("-" * 45)

    for (version, status), count in sorted(statistics.items()):
        print(f"{version:<12} {status:<12} {count:<10}")

    print("-" * 45)
    print(f"Total unique requests: {len(requests)}")

    if malformed_lines:
        print(f"Malformed JSON lines: {malformed_lines}")

    return 0


def main():
    parser = argparse.ArgumentParser(
        description="IndependentWork7 command-line utility"
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    test_parser = subparsers.add_parser(
        "test",
        help="Run pytest tests"
    )
    test_parser.add_argument(
        "--timeout",
        type=int,
        default=120,
        help="Maximum test execution time in seconds"
    )

    report_parser = subparsers.add_parser(
        "report",
        help="Generate a report from JSONL logs"
    )
    report_parser.add_argument(
        "--log-file",
        type=Path,
        default=DEFAULT_LOG_FILE,
        help="Path to the JSONL log file"
    )

    args = parser.parse_args()

    if args.command == "test":
        if args.timeout <= 0:
            parser.error("--timeout must be greater than zero")
        return run_tests(args.timeout)

    if args.command == "report":
        log_file = args.log_file
        if not log_file.is_absolute():
            log_file = PROJECT_ROOT / log_file
        return generate_report(log_file)

    return 0


if __name__ == "__main__":
    sys.exit(main())
