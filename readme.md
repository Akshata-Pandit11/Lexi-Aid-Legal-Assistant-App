# ⚖️ Legal Intelligence Assistant

A full-stack Python application that combines **AI-powered legal chatbot**, **document summarization**, and **handwritten text extraction (OCR)** into a single interface. Built with **Streamlit** (frontend) and **FastAPI** (backend).

---

## **Features**

### 1. 💬 Legal AI Chatbot
- Ask questions related to law and legal procedures.
- AI responds intelligently using a GPT-powered backend.
- Interactive chat interface with user and bot messages.

### 2. 📄 Legal Document Summarizer
- Upload PDFs or images of legal documents.
- Summarizes key information: case title, court, judges, case numbers, and a paragraph summary.
- Supports scanned or image-based PDFs using OCR.

### 3. 📝 Handwriting OCR
- Convert handwritten FIRs, notes, or documents into digital text.
- Upload images (PNG, JPG, JPEG) and get editable text.

---

## **Project Structure**

trial/
│
├── backend/
│ ├── main.py # FastAPI backend
│ ├── modules/
│ │ ├── summarizer.py # Document summarization logic
│ │ └── handwriting.py # Handwritten OCR logic
│ └── requirements.txt # Backend dependencies
│
├── frontend/
│ └── frontend_chatbot.py # Streamlit frontend
│
└── README.md