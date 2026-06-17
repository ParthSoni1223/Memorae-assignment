import subprocess
import sys
import json
import os

def run_command(command, description):
    print(f"\n--- {description} ---")
    result = subprocess.run(command, shell=True, capture_output=True, text=True)
    if result.returncode == 0:
        print(f"[PASS] {description}")
        return True
    else:
        print(f"[FAIL] {description}")
        print(result.stdout)
        print(result.stderr)
        return False

def check_accuracy_baseline():
    print("\n--- Checking Performance Quality Gate ---")
    if not os.path.exists("eval_report.json"):
        print("[SKIP] No evaluation report found. Run eval.py first.")
        return True
        
    with open("eval_report.json", "r") as f:
        report = json.load(f)
        
    baseline = 0.35
    actual = report.get("avg_accuracy", 0)
    print(f"Baseline Accuracy Required: {baseline:.2%}")
    print(f"Actual System Accuracy: {actual:.2%}")
    
    if actual >= baseline:
        print("[PASS] Performance above baseline.")
        return True
    else:
        print("[FAIL] Performance regression detected.")
        return False

def main():
    print("==========================================")
    print("   MEMORAE ASSISTANT REGRESSION SUITE    ")
    print("==========================================")
    
    python_path = "./venv/bin/python"
    
    # 1. Unit Tests (Core Logic)
    core_pass = run_command(f"{python_path} -m unittest tests/test_core.py", "Core Unit Tests")
    
    # 2. Integration Tests (End-to-End Workflow)
    # Skipping by default in CI to save tokens, but here we run it once
    integ_pass = run_command(f"{python_path} -m unittest tests/test_integration.py", "Integration Tests")
    
    # 3. Performance Quality Gate
    perf_pass = check_accuracy_baseline()
    
    if core_pass and integ_pass and perf_pass:
        print("\n==========================================")
        print("      ALL REGRESSION TESTS PASSED         ")
        print("==========================================")
        sys.exit(0)
    else:
        print("\n==========================================")
        print("      REGRESSION SUITE FAILED             ")
        print("==========================================")
        sys.exit(1)

if __name__ == "__main__":
    main()
