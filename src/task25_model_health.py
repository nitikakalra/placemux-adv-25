from pathlib import Path
from datetime import datetime, timezone
import json


BASE_DIR = Path(__file__).resolve().parent.parent
OUTPUT_DIR = BASE_DIR / "outputs"
REPORT_DIR = BASE_DIR / "reports"

OUTPUT_DIR.mkdir(exist_ok=True)
REPORT_DIR.mkdir(exist_ok=True)

MODEL_NAME = "placemux_intelligence_ranker"
MODEL_VERSION = "2.0.0"


def load_json(path):
    if not path.exists():
        raise FileNotFoundError(f"Required file not found: {path}")

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def build_health_report():
    certification_path = OUTPUT_DIR / "task25_certification_pack.json"
    monitoring_path = OUTPUT_DIR / "task25_live_monitoring.json"

    certification = load_json(certification_path)
    monitoring = load_json(monitoring_path)

    quality = certification["quality"]
    fairness = certification["fairness"]
    latency = certification["latency"]
    cost = certification["cost"]
    governance = certification["governance"]
    disaster_recovery = certification["disaster_recovery"]

    live_metrics = monitoring["live_metrics"]
    rollout = monitoring["rollout"]

    health_checks = {
        "real_data": certification["real_data"]["validation"]["real_data_status"],
        "quality": quality["status"] == "PASS",
        "fairness": fairness["certification_status"] == "PASS",
        "latency": latency["status"] == "PASS",
        "cost": cost["status"] == "PASS",
        "governance": governance["status"] == "PASS",
        "disaster_recovery": disaster_recovery["recovery_status"] == "PASS",
        "live_monitoring": monitoring["monitoring_status"] == "PASS",
        "rollout": rollout["rollout_status"] == "HEALTHY"
    }

    overall_health = (
        "HEALTHY"
        if all(health_checks.values())
        else "ATTENTION_REQUIRED"
    )

    roadmap = [
        {
            "priority": "P1",
            "area": "Production telemetry",
            "action": "Connect monitoring to persistent production inference logs and service-level telemetry."
        },
        {
            "priority": "P1",
            "area": "Online outcome measurement",
            "action": "Track CTR, applications, shortlists and conversion against the certified baseline."
        },
        {
            "priority": "P1",
            "area": "Fairness monitoring",
            "action": "Continue scheduled fairness evaluation and investigate protected-group metric changes."
        },
        {
            "priority": "P2",
            "area": "Drift detection",
            "action": "Automate feature and prediction drift alerts with retraining review gates."
        },
        {
            "priority": "P2",
            "area": "Inference scalability",
            "action": "Benchmark the real serving path under increasing concurrent marketplace traffic."
        },
        {
            "priority": "P3",
            "area": "Continuous certification",
            "action": "Require a new certification cycle for material model, feature or policy changes."
        }
    ]

    report = {
        "task": "Task 25",
        "phase": "Phase 3",
        "release": "v2.0",
        "report_type": "Post-Go-Live Model Health Report",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "model": {
            "name": MODEL_NAME,
            "version": MODEL_VERSION
        },
        "overall_health": overall_health,
        "health_checks": health_checks,
        "quality": {
            "ndcg_at_10": quality["metrics"]["ndcg_at_10"],
            "map_at_10": quality["metrics"]["map_at_10"],
            "precision_at_10": quality["metrics"]["precision_at_10"],
            "status": quality["status"]
        },
        "fairness": {
            "status": fairness["status"],
            "monitoring_required": fairness["monitoring_required"]
        },
        "latency": {
            "p50_ms": live_metrics["latency_p50_ms"],
            "p95_ms": live_metrics["latency_p95_ms"],
            "p99_ms": live_metrics["latency_p99_ms"],
            "threshold_ms": latency["threshold_ms"],
            "status": latency["status"]
        },
        "cost": {
            "baseline_seconds": cost["baseline_inference_time_seconds"],
            "optimized_seconds": cost["optimized_inference_time_seconds"],
            "reduction_percent": cost["reduction_percent"],
            "status": cost["status"]
        },
        "live_rollout": {
            "requests": live_metrics["requests"],
            "successful_requests": live_metrics["successful_requests"],
            "failed_requests": live_metrics["failed_requests"],
            "error_rate": live_metrics["error_rate"],
            "rollout_status": rollout["rollout_status"],
            "rollback_triggered": rollout["rollback_triggered"]
        },
        "governance": {
            "status": governance["status"],
            "checks": governance["checks"]
        },
        "disaster_recovery": {
            "status": disaster_recovery["recovery_status"],
            "fallback": disaster_recovery["fallback_action"]
        },
        "roadmap": roadmap
    }

    json_path = OUTPUT_DIR / "task25_model_health.json"

    with open(json_path, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=2)

    markdown = []
    markdown.append("PLACEMUX TASK 25")
    markdown.append("PHASE 3 POST-GO-LIVE MODEL HEALTH REPORT")
    markdown.append("")
    markdown.append(f"Model: {MODEL_NAME}")
    markdown.append(f"Version: v{MODEL_VERSION}")
    markdown.append(f"Generated: {report['generated_at']}")
    markdown.append(f"Overall Health: {overall_health}")
    markdown.append("")
    markdown.append("CERTIFICATION HEALTH")
    markdown.append("")

    for key, value in health_checks.items():
        markdown.append(
            f"{key.replace('_', ' ').title()}: "
            f"{'PASS' if value else 'FAIL'}"
        )

    markdown.append("")
    markdown.append("QUALITY")
    markdown.append("")
    markdown.append(
        f"nDCG@10: {quality['metrics']['ndcg_at_10']:.4f}"
    )
    markdown.append(
        f"MAP@10: {quality['metrics']['map_at_10']:.4f}"
    )
    markdown.append(
        f"Precision@10: {quality['metrics']['precision_at_10']:.4f}"
    )
    markdown.append(f"Status: {quality['status']}")
    markdown.append("")
    markdown.append("FAIRNESS")
    markdown.append("")
    markdown.append(f"Status: {fairness['status']}")
    markdown.append(
        f"Monitoring Required: {fairness['monitoring_required']}"
    )
    markdown.append("")
    markdown.append("LIVE PERFORMANCE")
    markdown.append("")
    markdown.append(
        f"Requests: {live_metrics['requests']}"
    )
    markdown.append(
        f"Successful Requests: {live_metrics['successful_requests']}"
    )
    markdown.append(
        f"Failed Requests: {live_metrics['failed_requests']}"
    )
    markdown.append(
        f"Error Rate: {live_metrics['error_rate']:.2%}"
    )
    markdown.append(
        f"P95 Latency: {live_metrics['latency_p95_ms']:.4f} ms"
    )
    markdown.append(
        f"Latency Threshold: {latency['threshold_ms']:.2f} ms"
    )
    markdown.append("")
    markdown.append("COST")
    markdown.append("")
    markdown.append(
        f"Baseline Inference Time: "
        f"{cost['baseline_inference_time_seconds']:.6f} seconds"
    )
    markdown.append(
        f"Optimized Inference Time: "
        f"{cost['optimized_inference_time_seconds']:.6f} seconds"
    )
    markdown.append(
        f"Reduction: {cost['reduction_percent']:.2f}%"
    )
    markdown.append("")
    markdown.append("GOVERNANCE")
    markdown.append("")
    markdown.append(f"Status: {governance['status']}")
    markdown.append("")
    markdown.append("DISASTER RECOVERY")
    markdown.append("")
    markdown.append(
        f"Fallback: {disaster_recovery['fallback_action']}"
    )
    markdown.append(
        f"Status: {disaster_recovery['recovery_status']}"
    )
    markdown.append("")
    markdown.append("ROLLOUT")
    markdown.append("")
    markdown.append(
        f"Status: {rollout['rollout_status']}"
    )
    markdown.append(
        f"Rollback Triggered: {rollout['rollback_triggered']}"
    )
    markdown.append("")
    markdown.append("PHASE 4 FORWARD ROADMAP")
    markdown.append("")

    for item in roadmap:
        markdown.append(
            f"{item['priority']} | {item['area']} | {item['action']}"
        )

    markdown.append("")
    markdown.append("CONTINUOUS OWNERSHIP")
    markdown.append("")
    markdown.append(
        "The certified model remains subject to continuous monitoring "
        "for quality, fairness, latency, drift, cost, governance and "
        "recovery readiness."
    )

    markdown_path = REPORT_DIR / "task25_model_health_report.md"

    with open(markdown_path, "w", encoding="utf-8") as file:
        file.write("\n".join(markdown))

    print("PLACEMUX TASK 25 - POST-GO-LIVE MODEL HEALTH")
    print()
    print("[1] MODEL")
    print(f"Model: {MODEL_NAME}")
    print(f"Version: v{MODEL_VERSION}")
    print()
    print("[2] OVERALL HEALTH")
    print(f"Status: {overall_health}")
    print()
    print("[3] CERTIFICATION HEALTH")
    for key, value in health_checks.items():
        print(
            f"{key.replace('_', ' ').title()}: "
            f"{'PASS' if value else 'FAIL'}"
        )
    print()
    print("[4] QUALITY")
    print(f"nDCG@10: {quality['metrics']['ndcg_at_10']:.4f}")
    print(f"MAP@10: {quality['metrics']['map_at_10']:.4f}")
    print(
        f"Precision@10: "
        f"{quality['metrics']['precision_at_10']:.4f}"
    )
    print()
    print("[5] LIVE PERFORMANCE")
    print(f"Requests: {live_metrics['requests']}")
    print(f"Error Rate: {live_metrics['error_rate']:.2%}")
    print(
        f"P95 Latency: "
        f"{live_metrics['latency_p95_ms']:.4f} ms"
    )
    print()
    print("[6] FAIRNESS")
    print(f"Status: {fairness['status']}")
    print(
        f"Monitoring Required: "
        f"{fairness['monitoring_required']}"
    )
    print()
    print("[7] COST")
    print(
        f"Reduction: "
        f"{cost['reduction_percent']:.2f}%"
    )
    print(f"Status: {cost['status']}")
    print()
    print("[8] GOVERNANCE")
    print(f"Status: {governance['status']}")
    print()
    print("[9] DISASTER RECOVERY")
    print(f"Fallback: {disaster_recovery['fallback_action']}")
    print(f"Status: {disaster_recovery['recovery_status']}")
    print()
    print("[10] ROLLOUT")
    print(f"Status: {rollout['rollout_status']}")
    print(f"Rollback Triggered: {rollout['rollback_triggered']}")
    print()
    print("[11] PHASE 4 ROADMAP")
    for item in roadmap:
        print(f"{item['priority']}: {item['area']}")
    print()
    print(f"JSON report saved: {json_path}")
    print(f"Markdown report saved: {markdown_path}")


if __name__ == "__main__":
    build_health_report()