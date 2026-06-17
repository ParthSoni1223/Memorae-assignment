import os
import json
import time
from data_processor import MemoraeProcessor
from retriever import MemoraeRetriever
from graph import MemoraeGraph
from dotenv import load_dotenv

def main():
    load_dotenv(override=True)
    openai_api_key = os.getenv("OPENAI_API_KEY")
    
    if not openai_api_key:
        print("Error: OPENAI_API_KEY not set.")
        return

    print("--- Generating Mandatory Deliverables ---")
    
    # 1. Initialize System
    processor = MemoraeProcessor("memorae_mock_events.json")
    retriever = MemoraeRetriever(processor.get_as_dataframe())
    assistant = MemoraeGraph(retriever, openai_api_key)
    
    # 2. Define Mandatory Queries
    queries = [
        "What should I focus on today?",
        "What commitments am I at risk of missing?",
        "What have I been procrastinating on?",
        "Summarize everything related to the UIE proposal."
    ]
    
    # 3. Execute and Capture Results
    results = []
    for q in queries:
        print(f"Executing Query: {q}")
        res = assistant.run(q)
        results.append({
            "query": q,
            "answer": res['answer'],
            "selected_context": res.get('selected_signals', []),
            "reasoning": res['reasoning']
        })
    
    # 4. Save results.json
    with open("results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("[SUCCESS] results.json generated.")

if __name__ == "__main__":
    main()
