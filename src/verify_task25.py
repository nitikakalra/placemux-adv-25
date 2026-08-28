from pathlib import Path
import json
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
OUTPUT_DIR = BASE_DIR / "outputs"
REPORT_DIR = BASE_DIR / "reports"
SRC_DIR = BASE_DIR / "src"

EXPECTED_RESUMES = 2484
EXPECTED_JOBS = 1167

REQUIRED_SOURCE_FILES = [
    "task25_certification.py",
    "task25_live_monitoring.py",
    "task25_model_health.py",
    "task25_failure_test.py",
    "verify_task25.py"
]

REQUIRED_OUTPUT_FILES = [
    "task25_certification_pack.json",
    "task25_live_monitoring.json",
    "task25_model_health.json",
    "task25_failure_test.json"
]

REQUIRED_REPORT_FILES = [
    "task25_model_health_report.md"
]


def find_file(directory, names):
    for name in names:
        path = directory / name
        if path.exists():
            return path

    for path in directory.rglob("*"):
        if path.is_file() and path.name.lower() in {
            name.lower() for name in names
        }:
            return path

    return None


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def check_project_structure():
    results = {}

    for filename in REQUIRED_SOURCE_FILES:
        results[filename] = (SRC_DIR / filename).exists()

    return results


def check_outputs():
    results = {}

    for filename in REQUIRED_OUTPUT_FILES:
        results[filename] = (OUTPUT_DIR / filename).exists()

    return results


def check_reports():
    results = {}

    for filename in REQUIRED_REPORT_FILES:
        results[filename] = (REPORT_DIR / filename).exists()

    return results


def check_real_data():
    resume_path = find_file(
        DATA_DIR,
        ["Resume.csv", "resume.csv", "resumes.csv"]
    )

    job_path = find_file(
        DATA_DIR,
        ["jobs.csv", "Jobs.csv", "job.csv"]
    )

    if resume_path is None or job_path is None:
        return {
            "status": False,
            "resume_records": 0,
            "job_records": 0
        }

    resumes = pd.read_csv(resume_path)
    jobs = pd.read_csv(job_path)

    return {
        "status": (
            len(resumes) == EXPECTED_RESUMES
            and len(jobs) == EXPECTED_JOBS
        ),
        "resume_records": len(resumes),
        "job_records": len(jobs)
    }


def check_certification(certification):
    validation = certification["real_data"]["validation"]
    quality = certification["quality"]
    fairness = certification["fairness"]
    latency = certification["latency"]
    cost = certification["cost"]
    governance = certification["governance"]
    disaster_recovery = certification["disaster_recovery"]

    return {
        "real_data": validation["real_data_status"],
        "quality": quality["status"] == "PASS",
        "fairness": fairness["certification_status"] == "PASS",
        "latency": latency["status"] == "PASS",
        "cost": cost["status"] == "PASS",
        "governance": governance["status"] == "PASS",
        "disaster_recovery": (
            disaster_recovery["recovery_status"] == "PASS"
        ),
        "certification": (
            certification["final_status"] == "CERTIFIED_FOR_GO_LIVE"
        )
    }


def check_live_monitoring(monitoring):
    live_metrics = monitoring["live_metrics"]
    rollout = monitoring["rollout"]

    return {
        "monitoring_status": (
            monitoring["monitoring_status"] == "PASS"
        ),
        "rollout_healthy": (
            rollout["rollout_status"] == "HEALTHY"
        ),
        "rollback_not_triggered": (
            rollout["rollback_triggered"] is False
        ),
        "error_rate_below_threshold": (
            live_metrics["error_rate"] <= 0.05
        ),
        "latency_below_threshold": (
            monitoring["latency"]["status"] == "PASS"
        )
    }


def check_failure_testing(failure_test):
    results = failure_test["failure_testing"]

    quality = next(
        item for item in results
        if item["scenario"] == "QUALITY_BREACH"
    )

    latency = next(
        item for item in results
        if item["scenario"] == "LATENCY_BREACH"
    )

    error_rate = next(
        item for item in results
        if item["scenario"] == "ERROR_RATE_BREACH"
    )

    model = next(
        item for item in results
        if item["scenario"] == "MODEL_UNAVAILABLE"
    )

    return {
        "quality_rollback": (
            quality["status"] == "PASS"
            and quality["actual_action"] == "ROLLBACK_REQUIRED"
        ),
        "latency_rollback": (
            latency["status"] == "PASS"
            and latency["actual_action"] == "ROLLBACK_REQUIRED"
        ),
        "error_rate_rollback": (
            error_rate["status"] == "PASS"
            and error_rate["actual_action"] == "ROLLBACK_REQUIRED"
        ),
        "safe_fallback": (
            model["status"] == "PASS"
            and model["actual_action"] == "SAFE_FALLBACK"
        ),
        "failure_suite": (
            failure_test["overall_status"] == "PASS"
        )
    }


def check_health_report(health):
    checks = health["health_checks"]

    return {
        "overall_health": health["overall_health"] == "HEALTHY",
        "real_data": checks["real_data"],
        "quality": checks["quality"],
        "fairness": checks["fairness"],
        "latency": checks["latency"],
        "cost": checks["cost"],
        "governance": checks["governance"],
        "disaster_recovery": checks["disaster_recovery"],
        "live_monitoring": checks["live_monitoring"],
        "rollout": checks["rollout"],
        "roadmap_present": len(health["roadmap"]) >= 3
    }


def run_verification():
    certification_path = OUTPUT_DIR / "task25_certification_pack.json"
    monitoring_path = OUTPUT_DIR / "task25_live_monitoring.json"
    health_path = OUTPUT_DIR / "task25_model_health.json"
    failure_path = OUTPUT_DIR / "task25_failure_test.json"

    structure = check_project_structure()
    outputs = check_outputs()
    reports = check_reports()
    real_data = check_real_data()

    certification = load_json(certification_path)
    monitoring = load_json(monitoring_path)
    health = load_json(health_path)
    failure_test = load_json(failure_path)

    certification_checks = check_certification(certification)
    monitoring_checks = check_live_monitoring(monitoring)
    failure_checks = check_failure_testing(failure_test)
    health_checks = check_health_report(health)

    all_structure = all(structure.values())
    all_outputs = all(outputs.values())
    all_reports = all(reports.values())
    all_certification = all(certification_checks.values())
    all_monitoring = all(monitoring_checks.values())
    all_failure = all(failure_checks.values())
    all_health = all(health_checks.values())

    final_status = (
        "CERTIFIED_FOR_GO_LIVE"
        if (
            all_structure
            and all_outputs
            and all_reports
            and real_data["status"]
            and all_certification
            and all_monitoring
            and all_failure
            and all_health
        )
        else "CERTIFICATION_FAILED"
    )

    print("PLACEMUX TASK 25 - FINAL PHASE 3 CERTIFICATION VERIFICATION")
    print()
    print("[1] PROJECT STRUCTURE")

    for filename, status in structure.items():
        print(
            f"{filename}: "
            f"{'PASS' if status else 'FAIL'}"
        )

    print(
        f"Structure Status: "
        f"{'PASS' if all_structure else 'FAIL'}"
    )

    print()
    print("[2] REAL DATA VALIDATION")
    print(f"Resume Records: {real_data['resume_records']}")
    print(f"Job Records: {real_data['job_records']}")
    print(f"Expected Resumes: {EXPECTED_RESUMES}")
    print(f"Expected Jobs: {EXPECTED_JOBS}")
    print(
        f"Status: "
        f"{'PASS' if real_data['status'] else 'FAIL'}"
    )

    print()
    print("[3] REQUIRED OUTPUTS")

    for filename, status in outputs.items():
        print(
            f"{filename}: "
            f"{'PASS' if status else 'FAIL'}"
        )

    print(
        f"Output Status: "
        f"{'PASS' if all_outputs else 'FAIL'}"
    )

    print()
    print("[4] REQUIRED REPORTS")

    for filename, status in reports.items():
        print(
            f"{filename}: "
            f"{'PASS' if status else 'FAIL'}"
        )

    print(
        f"Report Status: "
        f"{'PASS' if all_reports else 'FAIL'}"
    )

    print()
    print("[5] CERTIFICATION PACK")

    for key, status in certification_checks.items():
        print(
            f"{key.replace('_', ' ').title()}: "
            f"{'PASS' if status else 'FAIL'}"
        )

    print(
        f"Certification Pack Status: "
        f"{'PASS' if all_certification else 'FAIL'}"
    )

    print()
    print("[6] LIVE v2.0 MONITORING")

    for key, status in monitoring_checks.items():
        print(
            f"{key.replace('_', ' ').title()}: "
            f"{'PASS' if status else 'FAIL'}"
        )

    print(
        f"Live Monitoring Status: "
        f"{'PASS' if all_monitoring else 'FAIL'}"
    )

    print()
    print("[7] FAILURE & ROLLBACK")

    for key, status in failure_checks.items():
        print(
            f"{key.replace('_', ' ').title()}: "
            f"{'PASS' if status else 'FAIL'}"
        )

    print(
        f"Failure Testing Status: "
        f"{'PASS' if all_failure else 'FAIL'}"
    )

    print()
    print("[8] MODEL HEALTH")

    for key, status in health_checks.items():
        print(
            f"{key.replace('_', ' ').title()}: "
            f"{'PASS' if status else 'FAIL'}"
        )

    print(
        f"Model Health Status: "
        f"{'PASS' if all_health else 'FAIL'}"
    )

    print()
    print("[9] FINAL CERTIFICATION")
    print(f"Model: {certification['model']['name']}")
    print(f"Version: v{certification['model']['version']}")
    print(f"Status: {final_status}")

    verification = {
        "task": "Task 25",
        "phase": "Phase 3",
        "release": "v2.0",
        "final_status": final_status,
        "project_structure": structure,
        "outputs": outputs,
        "reports": reports,
        "real_data": real_data,
        "certification": certification_checks,
        "live_monitoring": monitoring_checks,
        "failure_testing": failure_checks,
        "model_health": health_checks
    }

    output_path = OUTPUT_DIR / "task25_final_verification.json"

    with open(output_path, "w", encoding="utf-8") as file:
        json.dump(verification, file, indent=2)

    print()
    print(
        f"Final verification saved: {output_path}"
    )


if __name__ == "__main__":
    run_verification()