import json
import os
import re

import google.generativeai as genai
import pandas as pd
from dotenv import load_dotenv

# Change working directory to the task directory
os.chdir(path=os.path.dirname(os.path.abspath(__file__)))

# Load environment variables from .env file
load_dotenv()


# --- Configuration ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found. Please set it in your .env file.")

genai.configure(api_key=GEMINI_API_KEY)
MODEL_NAME = "gemini-2.5-flash"
TEST_CASES_FILE = "test_cases.json"
RESULTS_FILE = "evaluation_results.csv"

# --- Evaluation Logic ---


def load_test_cases(filename: str) -> list:
    """Loads test cases from a JSON file."""
    try:
        with open(filename, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: Test cases file '{filename}' not found.")
        return []


def run_gemini_prompt(prompt: str) -> str:
    """Sends a prompt to the Gemini API and returns the response."""
    try:
        model = genai.GenerativeModel(MODEL_NAME)
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return f"API Error: {e}"


def score_response(response: str, expected_answer: str) -> dict:
    """Scores the response using simple metrics."""
    # Normalize strings for comparison
    # remove markdown formatting from the LLM response
    norm_response = response.lower().replace("*", "").replace("#", "").replace("_", "").strip()
    norm_expected = expected_answer.lower().strip()

    # Metric 1: Exact Match
    exact_match = 1 if norm_response == norm_expected else 0

    # Metric 2: Regex Match (checks if expected answer is a substring)
    # This is useful when the model is verbose.
    regex_match = 1 if re.search(re.escape(norm_expected), norm_response) else 0

    return {"exact_match": exact_match, "regex_match": regex_match}


def main():
    """Main function to run the evaluation harness."""
    print("Starting evaluation harness...")
    test_cases = load_test_cases(TEST_CASES_FILE)
    if not test_cases:
        return

    results = []
    for i, case in enumerate(test_cases):
        case_id = case.get("case_id", f"unnamed-case-{i}")
        prompt = case.get("prompt")
        expected = case.get("expected_answer")

        print(f"\nRunning test case: {case_id} ({case.get('type')})...")

        if not prompt or not expected:
            print(f"Skipping case {case_id} due to missing prompt or expected answer.")
            continue

        actual_response = run_gemini_prompt(prompt)
        scores = score_response(actual_response, expected)

        result_data = {
            "case_id": case_id,
            "type": case.get("type"),
            "prompt": prompt,
            "expected_answer": expected,
            "actual_response": actual_response,
            **scores,
        }
        results.append(result_data)

        print(f"  -> Expected: '{expected}'")
        print(f"  -> Actual:   '{actual_response}'")
        print(f"  -> Scores:   {scores}")

    # Save results to CSV
    if results:
        df = pd.DataFrame(results)
        df.to_csv(RESULTS_FILE, index=False)
        print(f"\nEvaluation complete. Results saved to '{RESULTS_FILE}'.")


if __name__ == "__main__":
    main()
