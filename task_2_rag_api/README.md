# Task 2: Retrieval + Guardrails – Lean FastAPI & Streamlit

This project is a prototype of a minimal retrieval-augmented answering service, built with a modern stack.

## 🏛️ Architecture

The system has two main components:
1.  **FastAPI Backend (`api.py`):** An API that accepts a user query and returns the `top-k` most relevant text snippets from an in-memory vector store. This backend uses **LangChain** for orchestration.
2.  **Streamlit Frontend (`app.py`):** A ChatGPT-like user interface that:
    - Takes a user's question.
    - Calls the FastAPI backend to retrieve relevant context.
    - Sends the question and context to the Gemini API to generate a final answer.

## ✨ Features

- **Retrieval:** Uses **LangChain** with **Google's Gemini embeddings** (`models/embedding-001`) and a **FAISS** in-memory vector store to find relevant documents. This is a fast and powerful approach for semantic retrieval.
- **Guardrail:** Implements a simple **denylist** on the FastAPI endpoint. This is a practical choice because it's computationally cheap and effective at blocking known inappropriate queries.
- **UI:** A user-friendly chat interface powered by Streamlit.

## 🚀 How to Run

You need two separate terminals for this task.


1.  **Move to the Task Directory:**
    ```bash
    cd  task_2_rag_api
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

4.  **Terminal 1: Start the FastAPI Backend:**
    ```bash
    uvicorn api:app --reload
    ```
    The API will be available at `http://127.0.0.1:8000`.

5.  **Terminal 2: Run the Streamlit Frontend:**
    ```bash
    streamlit run app.py
    ```
    The web app will open in your browser.

## ⚙️ Design Decisions & Monitoring

- **Index Config (`k=3`, `FAISS`):** I chose **FAISS** for its high-speed similarity search capabilities. The parameter `k=3` was chosen to prioritize **precision** over recall, ensuring the context sent to the LLM is focused and less noisy.

- **Lightweight Monitoring Metrics:** If this were to go to production, I would track:
    1.  **API Latency:** The `p95` and `p99` response times for the `/answer` endpoint. This is crucial for user experience and can be tracked easily with FastAPI middleware.
    2.  **Retrieval Hit Rate:** We could add a simple "was this helpful?" button in the UI. Tracking the percentage of "yes" clicks gives us a direct measure of our retrieval system's quality and helps identify drift if user queries change over time.
