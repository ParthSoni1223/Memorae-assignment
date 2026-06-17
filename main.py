import os
import json
import time
from data_processor import MemoraeProcessor
from retriever import MemoraeRetriever
from graph import MemoraeGraph
from telemetry import MemoraeTelemetry
from dotenv import load_dotenv

def generate_report(results):
    report = "# Memorae Assistant: Execution Report\n\n"
    report += "## Overview\n"
    report += "- **Scenario Time**: 2026-04-13T03:00:00Z\n"
    report += "- **Strategy**: Token-Efficient Consolidated Selection & Generation\n\n"
    
    for r in results:
        report += f"### Query: {r['query']}\n"
        report += f"**Answer**: {r['answer']}\n\n"
        report += "**Reasoning**:\n"
        report += f"- **Events Used**: {r['reasoning'].get('events_used', 'N/A')}\n"
        report += f"- **Why it Matters**: {r['reasoning'].get('why_matters', 'N/A')}\n"
        report += f"- **Resolution Logic**: {r['reasoning'].get('resolution_logic', 'N/A')}\n"
        report += f"- **Uncertainty**: {r['reasoning'].get('uncertainty', 'None')}\n\n"
        report += "---\n\n"
        
    with open("report.md", "w") as f:
        f.write(report)

def main():
    load_dotenv(override=True)
    openai_api_key = os.getenv("OPENAI_API_KEY")
    
    if not openai_api_key:
        print("Error: OPENAI_API_KEY not set.")
        return

    print("--- Memorae Assistant Initialized (OpenAI gpt-4.1-mini) ---")
    processor = MemoraeProcessor("memorae_mock_events.json")
    retriever = MemoraeRetriever(processor.get_as_dataframe())
    assistant = MemoraeGraph(retriever, openai_api_key)
    telemetry = MemoraeTelemetry()
    
    print("\nSystem ready. Enter your queries below (type 'exit' or 'quit' to stop).")
    
    while True:
        try:
            query = input("\nUser Query > ").strip()
            if not query:
                continue
            if query.lower() in ['exit', 'quit']:
                break
                
            start_time = time.time()
            res = assistant.run(query)
            latency = time.time() - start_time
            
            # Prepare Structured Output
            output = {
                "query": query,
                "answer": res['answer'],
                "selected_context": res.get('selected_signals', []),
                "reasoning": res['reasoning']
            }
            
            # Print Structured JSON Output
            print("\n--- Assistant Response ---")
            print(json.dumps(output, indent=2))
            
            # Log Telemetry (Optional for interactive, but good for tracking)
            telemetry.log_interaction(query, res, latency, "gpt-4.1-mini")
            
        except KeyboardInterrupt:
            break
        except Exception as e:
            print(f"Error: {e}")

    print("\n--- Assistant Shutdown ---")

if __name__ == "__main__":
    main()
