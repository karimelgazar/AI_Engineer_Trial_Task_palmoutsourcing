import os

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException

# LangChain imports
from langchain_community.vectorstores import FAISS
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from pydantic import BaseModel

# Change working directory to the task directory
os.chdir(path=os.path.dirname(os.path.abspath(__file__)))

# Load environment variables from .env file
load_dotenv()

# --- Configuration & Initialization ---
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY not found. Please set it in your .env file.")

# 1. Small text corpus (our knowledge base)
corpus = [
    "The 'Sphinx' widget is made of pure titanium.",
    "Our warranty for the 'Sphinx' lasts for five years from the date of purchase.",
    "You can purchase the 'Sphinx' widget from our official website or authorized resellers.",
    "The widget weighs 250 grams and its dimensions are 10cm x 5cm x 2cm.",
    "For technical support, please contact our helpline at 1-800-555-TECH.",
    "The 'Sphinx' is not waterproof and should be kept away from moisture.",
    "We offer shipping to North America and Europe.",
    "Returns are accepted within 30 days of purchase, provided the product is in its original condition.",
    "The main competitor is the 'Nova Widget', but the 'Sphinx' has superior battery life.",
    "The product is manufactured in our state-of-the-art facility in Egypt.",
]

# 2. Setup embeddings and FAISS vector store
try:
    print("Initializing embeddings and FAISS vector store...")
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001", google_api_key=GEMINI_API_KEY)
    # The FAISS vector store is created in-memory from our corpus
    vector_store = FAISS.from_texts(texts=corpus, embedding=embeddings)
except Exception as e:
    raise RuntimeError(f"Failed to initialize embeddings or FAISS vector store: {e}")


# --- FastAPI App ---

app = FastAPI(
    title="LangChain RAG Retrieval API",
    description="An API that uses LangChain and FAISS to retrieve text snippets.",
)


class QueryRequest(BaseModel):
    query: str
    top_k: int = 3


class AnswerResponse(BaseModel):
    retrieved_snippets: list[str]
    comment: str


# --- Guardrail ---
# A simple denylist guardrail. It's practical because it's computationally cheap,
# easy to update, and effective at blocking known inappropriate or off-topic queries.
DENYLIST = ["competitor", "nova widget", "politics", "inappropriate_word"]


def is_query_safe(query: str) -> bool:
    """Checks if the query contains any denied keywords."""
    return not any(denied_word in query.lower() for denied_word in DENYLIST)


@app.post("/answer", response_model=AnswerResponse)
def get_answer(request: QueryRequest):
    """
    Retrieves the top-k most relevant text snippets for a given query using FAISS.
    """
    # 1. Apply Guardrail
    if not is_query_safe(request.query):
        raise HTTPException(status_code=400, detail="Query contains restricted terms. Please rephrase your question.")

    # 2. Retrieve documents using FAISS similarity search
    try:
        docs = vector_store.similarity_search(request.query, k=request.top_k)
        retrieved_snippets = [doc.page_content for doc in docs]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error during similarity search: {e}")

    # --- Index Config Comparison Note ---
    # We are using a FAISS index with Gemini embeddings and k=3.
    # - FAISS Index: FAISS is highly efficient for vector similarity search. By default, it uses the L2 (Euclidean) distance,
    #   which is effective for finding the 'closest' documents in the embedding space.
    # - k=3 vs k=5: We chose k=3 to prioritize precision. This provides a smaller, more
    #   focused context to the downstream LLM, reducing noise and the risk of hallucination.
    #   k=5 would increase recall (higher chance of finding the correct snippet) but could
    #   introduce irrelevant information. For this prototype, precision is key.

    return AnswerResponse(
        retrieved_snippets=retrieved_snippets,
        comment=f"Successfully retrieved the top {len(retrieved_snippets)} snippets.",
    )
