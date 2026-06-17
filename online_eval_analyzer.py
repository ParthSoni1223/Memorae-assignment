import json
import os
import statistics

def analyze_online_performance():
    print("--- Memorae Online Evaluation: Behavioral Metrics Analysis ---")
    
    # 1. Analyze Latency from Telemetry
    if not os.path.exists("telemetry_logs.json"):
        print("Error: No telemetry logs found.")
        return
        
    latencies = []
    with open("telemetry_logs.json", "r") as f:
        for line in f:
            log = json.loads(line)
            latencies.append(log["latency_seconds"])
            
    # 2. Analyze Satisfaction from Feedback
    if not os.path.exists("user_feedback.json"):
        print("Error: No user feedback found.")
        return
        
    ratings = []
    with open("user_feedback.json", "r") as f:
        for line in f:
            fb = json.loads(line)
            ratings.append(fb["rating"])
            
    print(f"\nTotal Production Interactions: {len(latencies)}")
    print(f"Average System Latency (LPU): {statistics.mean(latencies):.3f}s")
    print(f"P95 Latency: {max(latencies):.3f}s")
    print(f"Mean User Satisfaction Score: {statistics.mean(ratings):.2f}/5.0")
    
    # Business Logic for Online Evals
    if statistics.mean(ratings) >= 4.0:
        print("\n[SUCCESS] Online metrics exceed target (>= 4.0). Product is 'Healthy'.")
    else:
        print("\n[WARNING] Online metrics below target. Investigation needed into retrieval quality.")

if __name__ == "__main__":
    analyze_online_performance()
