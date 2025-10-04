import os

import google.generativeai as genai
import requests
import streamlit as st
from dotenv import load_dotenv

# Change working directory to the task directory
os.chdir(path=os.path.dirname(os.path.abspath(__file__)))

# Load environment variables
load_dotenv()

# --- Configuration ---
st.set_page_config(page_title="RAG Demo", page_icon="🤖")

# Configure Gemini API
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    GEMINI_MODEL = genai.GenerativeModel("gemini-2.5-flash")
else:
    GEMINI_MODEL = None

FASTAPI_URL = "http://127.0.0.1:8000/answer"

# --- Helper Functions ---


def retrieve_context(query: str) -> list[str]:
    """Calls the FastAPI backend to retrieve relevant context."""
    try:
        response = requests.post(FASTAPI_URL, json={"query": query, "top_k": 3})
        response.raise_for_status()  # Raise an exception for bad status codes
        return response.json().get("retrieved_snippets", [])
    except requests.exceptions.RequestException as e:
        st.error(f"Could not connect to the retrieval API: {e}")
        return []


def generate_response(query: str, context: list[str]) -> str:
    """Generates a response using Gemini with the retrieved context."""
    if not GEMINI_MODEL:
        return "Gemini API key not configured. Please set it in your .env file."

    if not context:
        return "I could not find any relevant information to answer your question."

    context_str = "\n".join(f"- {item}" for item in context)

    prompt = f"""
    Based ONLY on the following context, answer the user's question.
    If the context does not contain the answer, say "I don't have enough information to answer that."

    Context:
    {context_str}

    \n\nQuestion: {query}
    """

    try:
        response = GEMINI_MODEL.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"An error occurred with the Gemini API: {e}"


# --- Streamlit UI ---

st.title("🤖 RAG-powered Q&A Assistant")
st.caption("This app uses a FastAPI backend for retrieval and Google Gemini for generation.")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Handle user input
if prompt := st.chat_input("Ask a question about the 'Sphinx' widget"):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            retrieved_context = retrieve_context(prompt)
            response = generate_response(prompt, retrieved_context)
            st.markdown(response)

            if retrieved_context:
                with st.expander("Show Retrieved Context"):
                    st.json(retrieved_context)

    st.session_state.messages.append({"role": "assistant", "content": response})

if not GEMINI_API_KEY:
    st.warning("Please add your Gemini API Key to a `.env` file to enable the chatbot.", icon="⚠️")
