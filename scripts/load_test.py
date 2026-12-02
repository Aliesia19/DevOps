
import argparse
import json
import math
import time
import uuid
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import requests


PROJECT_ROOT = Path(__file__).resolve().parents[1]

P95_THRESHOLD_MS = 500
SLI_TARGET_PERCENT = 99
SLI_RESPONSE_TIME_MS = 1000


def percentile_95(values):
    if not values:
        return None

    ordered = sorted(values)
    index = math.ceil(0.95 * len(ordered)) - 1
    return round(ordered[index], 2)


def run_load_test(scenario, count, v1_url, v2_url):
    results = []
    durations = []
    status_counts = Counter()

    for number in range(1, count + 1):
        use_v2 = scenario == "mixed" and number % 10 == 0

        base_url = v2_url if use_v2 else v1_url
        version = "v2" if use_v2 else "v1"

        payload = {
            "group_code": "SE-12",
            "submission_key": f"load-{scenario}-{uuid.uuid4()}"
        }

        start = time.perf_counter()

        try:
            response = requests.post(
                f"{base_url}/submissions",
                json=payload,
                timeout=10
            )
            duration_ms = (time.perf_counter() - start) * 1000
            status = response.status_code
            status_counts[str(status)] += 1
            no_response = False

        except requests.RequestException as error:
            duration_ms = (time.perf_counter() - start) * 1000
            status = None
            status_counts["no_response"] += 1
            no_response = True
            print(f"Request {number}: {error}")

        durations.append(duration_ms)

        results.append({
            "request": number,
            "version": version,
            "status": status,
            "duration_ms": round(duration_ms, 2),
            "no_response": no_response
        })

        if number % 20 == 0:
            print(f"Completed {number}/{count} requests")

    failed = sum(
        1 for result in results
        if result["no_response"]
        or (result["status"] is not None and result["status"] >= 500)
    )

    successful_within_one_second = sum(
        1 for result in results
        if result["status"] == 201
        and result["duration_ms"] <= SLI_RESPONSE_TIME_MS
    )

    error_rate = failed / count * 100
    sli = successful_within_one_second / count * 100
    p95 = percentile_95(durations)

    p95_met = p95 is not None and p95 <= P95_THRESHOLD_MS
    slo_met = sli >= SLI_TARGET_PERCENT

    report = {
        "scenario": scenario,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_requests": count,
        "status_counts": dict(status_counts),
        "failed_requests": failed,
        "error_rate_percent": round(error_rate, 2),
        "p95_ms": p95,
        "p95_threshold_ms": P95_THRESHOLD_MS,
        "p95_met": p95_met,
        "sli_percent": round(sli, 2),
        "sli_response_time_ms": SLI_RESPONSE_TIME_MS,
        "slo_target_percent": SLI_TARGET_PERCENT,
        "slo_met": slo_met,
        "requests": results
    }

    output_dir = PROJECT_ROOT / "artifacts"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / f"load-test-{scenario}.json"
    output_file.write_text(
        json.dumps(report, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("\nLoad test results")
    print("=" * 40)
    print(f"Scenario:       {scenario}")
    print(f"Requests:       {count}")
    print(f"Status counts:  {dict(status_counts)}")
    print(f"Failed:         {failed}")
    print(f"Error rate:     {error_rate:.2f}%")
    print(f"p95:            {p95} ms")
    print(
        f"p95 <= {P95_THRESHOLD_MS} ms: "
        f"{'PASSED' if p95_met else 'FAILED'}"
    )
    print(f"SLI:            {sli:.2f}%")
    print(
        f"SLO >= {SLI_TARGET_PERCENT}%: "
        f"{'PASSED' if slo_met else 'FAILED'}"
    )
    print(f"Report:         {output_file}")

    return report


def main():
    parser = argparse.ArgumentParser(
        description="IndependentWork7 load testing utility"
    )

    parser.add_argument(
        "--scenario",
        choices=["baseline", "mixed", "rollback"],
        required=True
    )

    parser.add_argument("--requests", type=int, default=200)
    parser.add_argument("--v1-url", default="http://localhost:5001")
    parser.add_argument("--v2-url", default="http://localhost:5002")

    args = parser.parse_args()

    if args.requests <= 0:
        parser.error("--requests must be greater than zero")

    run_load_test(
        args.scenario,
        args.requests,
        args.v1_url,
        args.v2_url
    )


if __name__ == "__main__":
    main()

