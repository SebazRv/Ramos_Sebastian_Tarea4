"""Control operativo: 20 solicitudes por ruta, tasa de error y latencia p90."""
import argparse
import json
import math
import time
import urllib.error
import urllib.request


def request_once(url, expected_status, validator):
    start = time.perf_counter()
    try:
        with urllib.request.urlopen(url, timeout=5) as response:
            status = response.status
            body = json.loads(response.read())
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError):
        return False, (time.perf_counter() - start) * 1000
    elapsed = (time.perf_counter() - start) * 1000
    return status == expected_status and validator(body), elapsed


def run_scenario(base_url, expected_limit, requests_per_route=20):
    checks = [
        ("/salud", lambda body: body.get("estado") == "activo"),
        ("/pedidos/limite", lambda body: body.get("limite") == expected_limit),
    ]
    durations = []
    errors = 0
    total = 0
    for path, validator in checks:
        for _ in range(requests_per_route):
            total += 1
            ok, elapsed = request_once(base_url + path, 200, validator)
            durations.append(elapsed)
            if not ok:
                errors += 1
    ordered = sorted(durations)
    p90_index = max(0, math.ceil(0.90 * len(ordered)) - 1)
    p90 = ordered[p90_index]
    error_rate = errors / total * 100
    passed = error_rate <= 1.0 and p90 <= 500
    return {
        "requests": total,
        "errors": errors,
        "error_rate_percent": round(error_rate, 2),
        "p90_ms": round(p90, 2),
        "error_rate_limit_percent": 1.0,
        "p90_limit_ms": 500,
        "expected_limit": expected_limit,
        "passed": passed,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", default="http://127.0.0.1:18080")
    parser.add_argument("--expected-limit", type=int, required=True)
    parser.add_argument("--scenario", required=True)
    args = parser.parse_args()
    result = run_scenario(args.url, args.expected_limit)
    print(json.dumps({"scenario": args.scenario, **result}, indent=2))
    if not result["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
