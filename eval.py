import os
import json
import pandas as pd
import time
from graph import MemoraeGraph
from retriever import MemoraeRetriever
from data_processor import MemoraeProcessor
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from dotenv import load_dotenv

load_dotenv(override=True)

class MemoraeEvaluator:
    def __init__(self, assistant: MemoraeGraph):
        self.assistant = assistant
        self.judge_llm = ChatOpenAI(
            model="gpt-4.1-mini",
            openai_api_key=os.getenv("OPENAI_API_KEY"),
            temperature=0
        )

    def run_offline_test_case(self, test_case: dict):
        """Run a single offline test case and return metrics"""
        query = test_case['query']
        print(f"Evaluating: {query}")
        
        # Run assistant
        res = self.assistant.run(query)
        
        # 1. Retrieval Recall
        selected_signals_text = " ".join([s['content'] for s in res['selected_signals']])
        recall_hits = 0
        for expected in test_case['expected_signals_content']:
            if expected.lower() in selected_signals_text.lower():
                recall_hits += 1
        retrieval_recall = recall_hits / len(test_case['expected_signals_content'])
        
        # 2. Fact Accuracy (LLM-as-a-Judge)
        fact_score = self.judge_fact_accuracy(query, res['answer'], test_case['expected_facts'])
        
        return {
            "id": test_case['id'],
            "query": query,
            "metrics": {
                "retrieval_recall": retrieval_recall,
                "fact_accuracy": fact_score['score'] / 10.0,
            },
            "judge_reason": fact_score['reason'],
            "answer": res['answer'],
            "reasoning": res['reasoning']
        }

    def judge_fact_accuracy(self, query: str, answer: str, expected_facts: list):
        """Use LLM to verify if expected facts are present in the answer"""
        facts_str = "\n".join([f"- {f}" for f in expected_facts])
        judge_prompt = f"""
        Rate the accuracy of the Assistant Answer based on the Ground Truth Facts.
        
        Assistant Answer: {answer}
        
        Ground Truth Facts:
        {facts_str}
        
        Score from 1 to 10.
        10: All facts perfectly reflected.
        5: Some facts reflected.
        1: No facts reflected.
        
        Return JSON ONLY:
        {{
            "score": <int>,
            "reason": "..."
        }}
        """
        
        try:
            response = self.judge_llm.invoke([
                SystemMessage(content="You are a strict evaluator. Return JSON only."),
                HumanMessage(content=judge_prompt)
            ])
            content = response.content.strip()
            if content.startswith("```json"): content = content[7:-3].strip()
            elif content.startswith("```"): content = content[3:-3].strip()
            return json.loads(content)
        except Exception as e:
            return {"score": 0, "reason": f"Judge failure: {str(e)}"}

def run_comprehensive_evaluation():
    print("--- Starting Comprehensive Offline Evaluation (Token Optimized) ---")
    
    processor = MemoraeProcessor("memorae_mock_events.json")
    retriever = MemoraeRetriever(processor.get_as_dataframe())
    assistant = MemoraeGraph(retriever, os.getenv("OPENAI_API_KEY"))
    evaluator = MemoraeEvaluator(assistant)
    
    with open("offline_evaluation_set.json", "r") as f:
        eval_set = json.load(f)
    
    results = []
    for test_case in eval_set['test_cases']:
        res = evaluator.run_offline_test_case(test_case)
        results.append(res)
        
    avg_recall = sum(r['metrics']['retrieval_recall'] for r in results) / len(results)
    avg_accuracy = sum(r['metrics']['fact_accuracy'] for r in results) / len(results)
    
    print("\n--- Final Results ---")
    print(f"Avg Recall: {avg_recall:.2%}")
    print(f"Avg Accuracy: {avg_accuracy:.2%}")
    
    with open("eval_report.json", "w") as f:
        json.dump({"results": results, "avg_recall": avg_recall, "avg_accuracy": avg_accuracy}, f, indent=2)

if __name__ == "__main__":
    run_comprehensive_evaluation()
