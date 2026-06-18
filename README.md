# Memorae Assignment — Personal Memory Assistant

A working implementation of a personal memory assistant that processes a raw event stream (WhatsApp, Slack, Gmail, Jira, Calendar) and answers complex user queries with grounded, time-aware responses.

---

## What This System Does

Given 200 raw personal events and a fixed scenario time of **`2026-04-13T03:00:00Z`**, the assistant:

1. **Selects** the right signals from noisy data (ignores `#random` slack, newsletters, OTP messages)
2. **Constructs** a precise context window using hybrid retrieval (semantic + keyword + recency)
3. **Generates** a specific, time-aware answer grounded in the event stream
4. **Explains** its reasoning — which events were used, which were ignored, and why

---

## Repository Structure

```
memorae-assignment/
├── main.py                     # Interactive CLI — run this to talk to the assistant
├── graph.py                    # Core LangGraph agentic pipeline (3-node: plan → retrieve → reason)
├── retriever.py                # Hybrid search engine (semantic + entity + recency, scales to 10k+ msgs)
├── data_processor.py           # Loads and normalizes memorae_mock_events.json into a DataFrame
├── schema.py                   # Pydantic output schema (AssistantResponse + Reasoning)
├── prompts.py                  # Prompt library / reference (prompts are inlined in graph.py)
├── telemetry.py                # Logs every interaction: query, answer, latency, feedback
├── eval.py                     # Offline evaluation — LLM-as-judge + retrieval recall metrics
├── online_eval_analyzer.py     # Analyzes telemetry logs for latency and satisfaction scores
├── regression_test.py          # Runs all 3 test types: unit, integration, performance gate
├── generate_results.py         # Batch script — runs all 4 mandatory queries and writes results.json
│
├── tests/
│   ├── test_core.py            # Unit tests: data loading, temporal shielding, retrieval structure
│   └── test_integration.py     # Integration test: end-to-end pipeline response validation
│
├── memorae_mock_events.json    # Raw event stream (200 events — untouched, no manual labels)
├── offline_evaluation_set.json # Golden evaluation set (4 test cases with expected facts)
├── results.json                # Output: answers to all 4 mandatory queries (pre-generated)
├── eval_report.json            # Output: offline evaluation scores (retrieval recall + fact accuracy)
│
├── requirements.txt            # All Python dependencies
└── .env.example                # API key template — copy to .env and add your key
```

---

## Setup

### Requirements
- Python **3.10+**
- An **OpenAI API Key**

### 1. Clone the repository
```bash
git clone https://github.com/ParthSoni1223/Memorae-assignment.git
cd Memorae-assignment
```

### 2. Create a virtual environment and install dependencies
```bash
python -m venv venv
source venv/bin/activate        # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Set your API key
```bash
cp .env.example .env
# Open .env and replace 'your-openai-api-key-here' with your actual key
```

---

## Run the Assistant

### Interactive Mode (ask any question)
```bash
python main.py
```
Type your question at the `User Query >` prompt. The assistant returns a structured JSON response with the answer and full reasoning. Type `exit` to quit.

### Generate Results for All 4 Mandatory Queries
```bash
python generate_results.py
```
This runs all 4 queries and writes the output to `results.json`. A pre-generated version is already included in this repo.

---

## Try These Queries

```
What should I focus on today?
What commitments am I at risk of missing?
What have I been procrastinating on?
Summarize everything related to the UIE proposal.
```

---

## Run the Evaluation Suite

### 1. Offline Evaluation (fact accuracy + retrieval recall)
```bash
python eval.py
```
Runs the system against `offline_evaluation_set.json` and writes scores to `eval_report.json`. Uses LLM-as-judge to verify fact accuracy.

### 2. Online Evaluation (latency + user satisfaction)
```bash
python online_eval_analyzer.py
```
Analyzes `telemetry_logs.json` for average latency and user satisfaction scores.

### 3. Regression Tests (safety net)
```bash
python regression_test.py
```
Runs unit tests, integration tests, and a performance quality gate against `eval_report.json`.

---

## Output Format

Every query returns:

```json
{
  "query": "What should I focus on today?",
  "answer": "...",
  "selected_context": [
    {
      "timestamp": "2026-04-13T02:30:00Z",
      "source": "slack",
      "content": "..."
    }
  ],
  "reasoning": {
    "events_used": "...",
    "why_matters": "...",
    "ignored_info": "...",
    "resolution_logic": "...",
    "uncertainty": "..."
  }
}
```

---

## Key Design Decisions

- **Scenario Time is fixed at `2026-04-13T03:00:00Z`** — all temporal labels (OVERDUE / DUE TODAY / UPCOMING) are relative to this timestamp
- **No manual labels** — the system infers priority purely from content and timestamps
- **Hybrid retrieval** — semantic search (ChromaDB + `all-MiniLM-L6-v2`) + entity keyword matching + recency buffer
- **Temporal shielding** — the retriever strictly filters out any event after the scenario time to prevent future-knowledge leaks
