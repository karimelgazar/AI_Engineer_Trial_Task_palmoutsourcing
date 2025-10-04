# Task 1: Prompt Reliability - Evaluation Harness

This project is a lean evaluation harness built to measure the response consistency of Google's Gemini LLM.

## 📝 Overview

The harness works by:
1.  Loading a "hand-rolled" set of test cases from `test_cases.json`.
2.  Sending the prompt from each test case to the Gemini API.
3.  Capturing the model's output.
4.  Scoring the output against the `expected_answer` using simple metrics (exact and regex match).
5.  Saving the final report to `evaluation_results.csv`.

## 🧪 Test Set Design

The test set in `test_cases.json` contains 8 cases:

- **Synthetic Cases (50%):** Generated based on explicit rules like simple Q&A and classification.
- **Real-World Edge Cases (25%):** Redacted examples from past work, focusing on tricky scenarios involving ambiguity and negation.
- **Invariance Test (1 case):** A paraphrased/typo version of a synthetic prompt that should not change the answer.
- **Perturbation Test (1 case):** A version of a synthetic prompt with added distractor information that might confuse the model.

## 🚀 How to Run

1.  **Move to the Task Directory:**
    ```bash
    cd task_1_eval_harness
    ```

2.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Set API Key:**
    Create a `.env` file in this directory and add your Gemini API key:
    ```
    GEMINI_API_KEY="YOUR_API_KEY_HERE"
    ```

4.  **Run the Script:**
    ```bash
    python harness.py
    ```

    The script will print results to the console and save a detailed report in `evaluation_results.csv`.

## 📦 Shipping Strategy

- **Ship First (MVP):** The current script is the MVP. It provides immediate, actionable feedback on model consistency for a core set of test cases using simple, reliable metrics (exact/regex match). It can be run manually by engineers to validate changes.
- **Ship Later (Production):** For a production system, I would:
    1.  **Automate Execution:** Integrate this harness into a CI/CD pipeline (e.g., GitHub Actions) to run automatically on every model or prompt change.
    2.  **Enhance Scoring:** Add semantic similarity scoring (e.g., using sentence transformers) to better handle valid but differently worded answers.
    3.  **Expand Test Set:** Continuously expand the test set with real-world failure cases.
    4.  **Add a Dashboard:** Create a simple dashboard (e.g., using Streamlit or a logging tool) to visualize the pass/fail rate over time.
