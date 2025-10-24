import os
import shutil
import time
from fastapi import FastAPI, UploadFile, File, Request
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from openai import OpenAI

# Custom modules
from modules.summarizer import extract_text, extractive_summary
from modules.handwriting import router as handwriting_router

# ────────────────────────────
# Load environment variables
# ────────────────────────────
load_dotenv()  # Load .env from project root

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

if not OPENAI_API_KEY:
    raise ValueError(" OPENAI_API_KEY not found. Make sure .env is present and loaded.")

client = OpenAI(api_key=OPENAI_API_KEY)
print(" OpenAI client initialized successfully.")

# ────────────────────────────
# FastAPI setup
# ────────────────────────────
app = FastAPI(title="Legal Intelligence Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Handwriting OCR router
app.include_router(handwriting_router)

# ────────────────────────────
# Root endpoint
# ────────────────────────────
@app.get("/")
def root():
    return {"message": " Legal Intelligence API running successfully."}

# ────────────────────────────
# CHATBOT endpoint
# ────────────────────────────
@app.post("/ask")
async def ask(request: Request):
    """
    Robust /ask endpoint:
    Accepts JSON with {"query": "your question"}
    """
    query_text = ""

    try:
        data = await request.json()
        query_text = str(data.get("query", "")).strip()
    except Exception:
        return {"answer": "Invalid request: Send JSON with {'query':'your question'}"}

    if not query_text:
        return {"answer": " Query cannot be empty."}

    start_time = time.time()

    # Optional legal context
    context = (
        "The Indian Penal Code (IPC) defines various criminal offenses. "
        "The punishment for theft is provided under Section 379 of the IPC, "
        "which states imprisonment up to 3 years, or fine, or both."
    )

    prompt = f"""
You are a legal assistant. Use Indian laws (IPC, CrPC, Constitution) where relevant.
Context: {context}
Question: {query_text}
Answer clearly and concisely.
"""

    try:
        completion = client.chat.completions.create(
            model=OPENAI_MODEL,
            messages=[
                {"role": "system", "content": "You are a knowledgeable Indian legal expert."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.4,
            timeout=30
        )
        answer = completion.choices[0].message.content.strip()
        latency = round(time.time() - start_time, 3)
        return {"answer": answer, "latency": latency}

    except Exception as e:
        return {"answer": f"[Error] Could not generate answer: {e}"}

# ────────────────────────────
# DOCUMENT SUMMARIZER endpoint
# ────────────────────────────
@app.post("/summarize")
async def summarize(file: UploadFile = File(...)):
    """
    Extracts text and summarizes a legal document.
    Compatible with PDF, DOCX, images.
    """
    temp_path = f"temp_{file.filename}"
    with open(temp_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        text = extract_text(temp_path)
        summary = extractive_summary(text)
        os.remove(temp_path)
        return {"summary": summary}

    except Exception as e:
        if os.path.exists(temp_path):
            os.remove(temp_path)
        return {"summary": {"formatted_text": f"[Error] {e}"}}
