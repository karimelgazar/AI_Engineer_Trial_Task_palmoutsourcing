# AI Engineer Trial Task Submission (Palm Outsourcing)

This repository contains the solutions for the AI Engineer trial task, divided into two main parts.

## 🌴 Project Structure

- **/task_1_eval_harness**: A lean Python evaluation harness to measure LLM response consistency against a hand-rolled test set.
- **/task_2_rag_api**: A minimal retrieval-augmented answering service built with a FastAPI backend and a Streamlit UI frontend.

## 🧑‍💻 Author

Karim Elgazar

## 🔧 Setup & Installation

To run the projects, first clone the repository:
```bash
git clone https://github.com/karimelgazar/AI_Engineer_Trial_Task_palmoutsourcing
cd AI_Engineer_Trial_Task_palmoutsourcing
```

You will need a Gemini API Key. Create a `.env` file in each task's directory (`task_1_eval_harness` and `task_2_rag_api`) and add your key:

```
GEMINI_API_KEY="YOUR_API_KEY_HERE"
```

Install dependencies for each task by navigating into the respective directory and running:

Bash

```
pip install -r requirements.txt
```

Please see the `README.md` file inside each task directory for specific instructions on how to run the code.
