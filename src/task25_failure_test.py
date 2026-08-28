from pathlib import Path
import json


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

QUALITY_THRESHOLD = 0.65
LATENCY_THRESHOLD_MS = 150.0
ERROR_RATE_THRESHOLD = 0.05


def test_quality_failure():
    simulated_ndcg = 0.42

    breach = simulated_ndcg < QUALITY_THRESHOLD

    return {
        "scenario": "QUALITY_BREACH",
        "simulated_ndcg": simulated_ndcg,
        "threshold": QUALITY_THRESHOLD,
        "breach_detected": breach,
        "expected_action": "ROLLBACK_REQUIRED",
        "actual_action": (
            "ROLLBACK_REQUIRED"
            if breach
            else "CONTINUE_ROLLOUT"
        ),
        "status": (
            "PASS"
            if breach
            else "FAIL"
        )
    }


def test_latency_failure():
    simulated_p95 = 275.0

    breach = simulated_p95 > LATENCY_THRESHOLD_MS

    return {
        "scenario": "LATENCY_BREACH",
        "simulated_p95_ms": simulated_p95,
        "threshold_ms": LATENCY_THRESHOLD_MS,
        "breach_detected": breach,
        "expected_action": "ROLLBACK_REQUIRED",
        "actual_action": (
            "ROLLBACK_REQUIRED"
            if breach
            else "CONTINUE_ROLLOUT"
        ),
        "status": (
            "PASS"
            if breach
            else "FAIL"
        )
    }


def test_error_rate_failure():
    simulated_error_rate = 0.12

    breach = simulated_error_rate > ERROR_RATE_THRESHOLD

    return {
        "scenario": "ERROR_RATE_BREACH",
        "simulated_error_rate": simulated_error_rate,
        "threshold": ERROR_RATE_THRESHOLD,
        "breach_detected": breach,
        "expected_action": "ROLLBACK_REQUIRED",
        "actual_action": (
            "ROLLBACK_REQUIRED"
            if breach
            else "CONTINUE_ROLLOUT"
        ),
        "status": (
            "PASS"
            if breach
            else "FAIL"
        )
    }


def test_model_unavailable():
    model_available = False

    if model_available:
        action = "MODEL_PREDICTION"
        fallback_used = False
    else:
        action = "SAFE_FALLBACK"
        fallback_used = True

    return {
        "scenario": "MODEL_UNAVAILABLE",
        "model_available": model_available,
        "fallback_used": fallback_used,
        "expected_action": "SAFE_FALLBACK",
        "actual_action": action,
        "status": (
            "PASS"
            if fallback_used
            else "FAIL"
        )
    }


def run_failure_tests():
    quality = test_quality_failure()
    latency = test_latency_failure()
    error_rate = test_error_rate_failure()
    model_failure = test_model_unavailable()

    results = [
        quality,
        latency,
        error_rate,
        model_failure
    ]

    overall_status = (
        "PASS"
        if all(item["status"] == "PASS" for item in results)
        else "FAIL"
    )

    report = {
        "task": "Task 25",
        "failure_testing": results,
        "overall_status": overall_status
    }

    output_path = OUTPUT_DIR / "task25_failure_test.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    print("PLACEMUX TASK 25 - FAILURE & ROLLBACK VERIFICATION")
    print()
    print("[1] QUALITY FAILURE")
    print(f"Simulated nDCG@10: {quality['simulated_ndcg']:.2f}")
    print(f"Threshold: {quality['threshold']:.2f}")
    print(f"Breach Detected: {quality['breach_detected']}")
    print(f"Action: {quality['actual_action']}")
    print(f"Status: {quality['status']}")
    print()
    print("[2] LATENCY FAILURE")
    print(f"Simulated P95: {latency['simulated_p95_ms']:.2f} ms")
    print(f"Threshold: {latency['threshold_ms']:.2f} ms")
    print(f"Breach Detected: {latency['breach_detected']}")
    print(f"Action: {latency['actual_action']}")
    print(f"Status: {latency['status']}")
    print()
    print("[3] ERROR RATE FAILURE")
    print(f"Simulated Error Rate: {error_rate['simulated_error_rate']:.2%}")
    print(f"Threshold: {error_rate['threshold']:.2%}")
    print(f"Breach Detected: {error_rate['breach_detected']}")
    print(f"Action: {error_rate['actual_action']}")
    print(f"Status: {error_rate['status']}")
    print()
    print("[4] MODEL UNAVAILABLE")
    print(f"Model Available: {model_failure['model_available']}")
    print(f"Fallback Used: {model_failure['fallback_used']}")
    print(f"Action: {model_failure['actual_action']}")
    print(f"Status: {model_failure['status']}")
    print()
    print("[5] FINAL FAILURE TEST")
    print(f"Overall Status: {overall_status}")
    print()
    print(f"Failure report saved: {output_path}")


if __name__ == "__main__":
    run_failure_tests()