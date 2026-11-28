
import os
import subprocess
import sys


def main():
    base_url = os.getenv(
        "BASE_URL",
        "http://127.0.0.1:8080"
    ).rstrip("/")

    expected_release = os.getenv(
        "EXPECTED_RELEASE",
        "devops6-student-12"
    )

    timeout = float(
        os.getenv("CHECK_TIMEOUT", "5")
    )

    print(f"Checking service: {base_url}", flush=True)

    command = [
        "curl",
        "--silent",
        "--show-error",
        "--fail",
        f"{base_url}/"
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout
        )

    except subprocess.TimeoutExpired:
        print(f"ERROR: Service check timed out after {timeout} seconds.")
        return 2

    except FileNotFoundError:
        print("ERROR: curl executable was not found.")
        return 1

    if result.returncode != 0:
        print(f"ERROR: curl failed: {result.stderr.strip()}")
        return 1

    if expected_release not in result.stdout:
        print("ERROR: Expected release identifier was not found.")
        return 1

    print(f"SUCCESS: Service is available. Release: {expected_release}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
