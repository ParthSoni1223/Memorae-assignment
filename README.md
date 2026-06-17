# Memorae Assistant: Personal Memory System

This is a smart personal assistant that reads your messages (Slack, WhatsApp, Email) and helps you figure out what to focus on, what you've missed, and what is most urgent.

It is built using **OpenAI gpt-4.1-mini** and is designed to handle over 10,000 messages efficiently.

---

## 🛠 Step 1: Setup (Get it running)

### 1. Requirements
- You need **Python 3.10** or higher installed.
- You need an **OpenAI API Key**.

### 2. Installation
Open your terminal in this folder and run:
```bash
# Install the required libraries
pip install -r requirements.txt

# Set your API Key (Replace 'your-key-here' with your actual key)
export OPENAI_API_KEY='your-key-here'
```

---

## 🚀 Step 2: Run the Assistant

To start talking to the assistant, run this command:
```bash
python main.py
```
**How to use it:**
- Type your question when you see `User Query >`.
- The assistant will give you a **JSON response**. This shows you the **Answer** plus the **Reasoning** (why it picked certain messages and ignored others).
- Type `exit` to stop.

---

## 🧪 Step 3: Run the Tests (Evaluations)

We have three types of tests to prove the system works perfectly:

1. **Accuracy Test (Offline Eval)**: Checks if the AI gets the facts right against a "Golden Dataset."
   ```bash
   python eval.py
   ```
2. **Speed & Health Test (Online Eval)**: Analyzes how fast the system is and how happy users are.
   ```bash
   python online_eval_analyzer.py
   ```
3. **Safety Net (Regression Test)**: Ensures no recent changes broke the core logic.
   ```bash
   python regression_test.py
   ```

---

## 💡 Try These Queries!

Copy and paste these into the assistant to see it in action:

1. **"What should I focus on today?"** (Finds today's top priorities)
2. **"What commitments am I at risk of missing?"** (Finds deadlines that are close)
3. **"Summarize everything related to the UIE proposal."** (Combines all relevant facts)
4. **"What are my upcoming family commitments for the next 3 days?"** (Tests personal vs. work filtering)
5. **"Identify all blockers for UIE data room access."** (Tests precise fact-finding)

---

## 📂 What is in this folder?
- `main.py`: The main program you run.
- `DESIGN_DOC.md`: A deep dive into how the system was built and how it scales.
- `EVALUATION.md`: Details on our 3-tier testing framework.
- `requirements.txt`: The list of Python libraries needed.
