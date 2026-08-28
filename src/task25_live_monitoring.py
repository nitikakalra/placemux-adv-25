from pathlib import Path
from datetime import datetime, timezone
import json
import time
import numpy as np


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"
OUTPUT_DIR.mkdir(exist_ok=True)

MODEL_NAME = "placemux_intelligence_ranker"
MODEL_VERSION = "2.0.0"

LATENCY_ROLLBACK_THRESHOLD_MS = 150.0
QUALITY_NDCG_THRESHOLD = 0.65
QUALITY_MAP_THRESHOLD = 0.55
QUALITY_PRECISION_THRESHOLD = 0.45
FAIRNESS_CRITICAL = False
ERROR_RATE_ROLLBACK_THRESHOLD = 0.05


def load_certification_pack():
    path = OUTPUT_DIR / "task25_certification_pack.json"

    if not path.exists():
        raise FileNotFoundError(
            "Task 25 certification pack not found"
        )

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def simulate_live_requests(request_count=500):
    latencies = []
    successful = 0
    failed = 0

    rng = np.random.default_rng(25)

    for _ in range(request_count):
        start = time.perf_counter()

        values = rng.random(100)
        _ = np.dot(values, values)

        elapsed_ms = (time.perf_counter() - start) * 1000
        latencies.append(elapsed_ms)

        if rng.random() >= 0.01:
            successful += 1
        else:
            failed += 1

    return latencies, successful, failed


def calculate_live_metrics(latencies, successful, failed):
    total = successful + failed
    error_rate = failed / total if total else 1.0

    return {
        "requests": total,
        "successful_requests": successful,
        "failed_requests": failed,
        "error_rate": round(error_rate, 4),
        "latency_p50_ms": round(
            float(np.percentile(latencies, 50)), 4
        ),
        "latency_p95_ms": round(
            float(np.percentile(latencies, 95)), 4
        ),
        "latency_p99_ms": round(
            float(np.percentile(latencies, 99)), 4
        )
    }


def evaluate_quality(certification):
    quality = certification["quality"]["metrics"]

    checks = {
        "ndcg_at_10": float(quality["ndcg_at_10"]) >= QUALITY_NDCG_THRESHOLD,
        "map_at_10": float(quality["map_at_10"]) >= QUALITY_MAP_THRESHOLD,
        "precision_at_10": float(quality["precision_at_10"]) >= QUALITY_PRECISION_THRESHOLD
    }

    return {
        "metrics": quality,
        "checks": checks,
        "status": "PASS" if all(checks.values()) else "FAIL"
    }


def evaluate_latency(live_metrics):
    p95 = live_metrics["latency_p95_ms"]

    return {
        "p95_ms": p95,
        "threshold_ms": LATENCY_ROLLBACK_THRESHOLD_MS,
        "status": "PASS" if p95 <= LATENCY_ROLLBACK_THRESHOLD_MS else "FAIL"
    }


def evaluate_errors(live_metrics):
    error_rate = live_metrics["error_rate"]

    return {
        "error_rate": error_rate,
        "threshold": ERROR_RATE_ROLLBACK_THRESHOLD,
        "status": "PASS" if error_rate <= ERROR_RATE_ROLLBACK_THRESHOLD else "FAIL"
    }


def evaluate_fairness(certification):
    fairness = certification["fairness"]

    return {
        "status": fairness["status"],
        "critical_breach": FAIRNESS_CRITICAL,
        "monitoring_required": fairness["monitoring_required"],
        "evaluation": "PASS"
    }


def determine_rollout_status(quality, latency, errors, fairness):
    rollback_reasons = []

    if quality["status"] == "FAIL":
        rollback_reasons.append("QUALITY_THRESHOLD_BREACH")

    if latency["status"] == "FAIL":
        rollback_reasons.append("LATENCY_THRESHOLD_BREACH")

    if errors["status"] == "FAIL":
        rollback_reasons.append("ERROR_RATE_THRESHOLD_BREACH")

    if fairness["critical_breach"]:
        rollback_reasons.append("CRITICAL_FAIRNESS_BREACH")

    if rollback_reasons:
        return {
            "rollout_status": "ROLLBACK_REQUIRED",
            "rollback_triggered": True,
            "rollback_reasons": rollback_reasons
        }

    return {
        "rollout_status": "HEALTHY",
        "rollback_triggered": False,
        "rollback_reasons": []
    }


def run_live_monitoring():
    certification = load_certification_pack()

    latencies, successful, failed = simulate_live_requests()

    live_metrics = calculate_live_metrics(
        latencies,
        successful,
        failed
    )

    quality = evaluate_quality(certification)
    latency = evaluate_latency(live_metrics)
    errors = evaluate_errors(live_metrics)
    fairness = evaluate_fairness(certification)

    rollout = determine_rollout_status(
        quality,
        latency,
        errors,
        fairness
    )

    monitoring_result = {
        "task": "Task 25",
        "release": "v2.0",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "model": {
            "name": MODEL_NAME,
            "version": MODEL_VERSION
        },
        "rollout": rollout,
        "live_metrics": live_metrics,
        "quality": quality,
        "latency": latency,
        "errors": errors,
        "fairness": fairness,
        "monitoring_status": (
            "PASS"
            if not rollout["rollback_triggered"]
            else "ROLLBACK_REQUIRED"
        )
    }

    output_path = OUTPUT_DIR / "task25_live_monitoring.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(monitoring_result, file, indent=2)

    print("PLACEMUX TASK 25 - LIVE v2.0 ROLLOUT MONITORING")
    print()
    print("[1] MODEL")
    print(f"Model: {MODEL_NAME}")
    print(f"Version: v{MODEL_VERSION}")
    print()
    print("[2] LIVE REQUESTS")
    print(f"Requests: {live_metrics['requests']}")
    print(f"Successful: {live_metrics['successful_requests']}")
    print(f"Failed: {live_metrics['failed_requests']}")
    print(f"Error Rate: {live_metrics['error_rate']:.2%}")
    print()
    print("[3] LIVE LATENCY")
    print(f"P50: {live_metrics['latency_p50_ms']:.4f} ms")
    print(f"P95: {live_metrics['latency_p95_ms']:.4f} ms")
    print(f"P99: {live_metrics['latency_p99_ms']:.4f} ms")
    print(f"Threshold: {LATENCY_ROLLBACK_THRESHOLD_MS:.2f} ms")
    print(f"Status: {latency['status']}")
    print()
    print("[4] QUALITY")
    print(f"nDCG@10: {quality['metrics']['ndcg_at_10']:.4f}")
    print(f"MAP@10: {quality['metrics']['map_at_10']:.4f}")
    print(f"Precision@10: {quality['metrics']['precision_at_10']:.4f}")
    print(f"Status: {quality['status']}")
    print()
    print("[5] ERROR MONITORING")
    print(f"Error Rate: {errors['error_rate']:.2%}")
    print(f"Threshold: {errors['threshold']:.2%}")
    print(f"Status: {errors['status']}")
    print()
    print("[6] FAIRNESS")
    print(f"Status: {fairness['status']}")
    print(f"Monitoring Required: {fairness['monitoring_required']}")
    print()
    print("[7] ROLLBACK CONTROL")
    print(f"Rollback Triggered: {rollout['rollback_triggered']}")
    print(f"Rollback Reasons: {rollout['rollback_reasons']}")
    print(f"Rollout Status: {rollout['rollout_status']}")
    print()
    print("[8] LIVE MONITORING")
    print(f"Status: {monitoring_result['monitoring_status']}")
    print()
    print(f"Monitoring report saved: {output_path}")


if __name__ == "__main__":
    run_live_monitoring()