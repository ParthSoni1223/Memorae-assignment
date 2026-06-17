import json
import time
import uuid
from datetime import datetime
import os

TELEMETRY_FILE = "telemetry_logs.json"

class MemoraeTelemetry:
    """
    Production Telemetry & Online Evaluation Layer.
    Captures live interaction data for behavioral and business metrics.
    """
    @staticmethod
    def log_interaction(query: str, response: dict, latency: float, model: str, user_feedback: dict = None):
        log_entry = {
            "request_id": str(uuid.uuid4()),
            "timestamp": datetime.utcnow().isoformat() + "Z",
            "model": model,
            "query": query,
            "answer": response.get("answer"),
            "latency_seconds": round(latency, 3),
            "user_feedback": user_feedback,  # Rating, Correction, etc.
            "metadata": {
                "selected_signals_count": len(response.get("selected_signals", [])),
                "reasoning_provided": "reasoning" in response
            }
        }
        
        # In production, this would go to a DB or a log aggregator (Elastic/BigQuery)
        # Here we use a local JSONL-style file for the reviewer to inspect.
        with open(TELEMETRY_FILE, "a") as f:
            f.write(json.dumps(log_entry) + "\n")
        
        return log_entry["request_id"]

    @staticmethod
    def add_feedback(request_id: str, rating: int, comment: str = ""):
        """Simulates an online feedback submission (e.g., via a Thumbs Up/Down UI)"""
        print(f"\n[Online Eval] Feedback captured for {request_id}: Rating={rating}/5")
        # In a real system, this would update the log entry in a DB.
        feedback_entry = {
            "request_id": request_id,
            "feedback_timestamp": datetime.utcnow().isoformat() + "Z",
            "rating": rating,
            "comment": comment
        }
        with open("user_feedback.json", "a") as f:
            f.write(json.dumps(feedback_entry) + "\n")
