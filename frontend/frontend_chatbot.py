import streamlit as st
from streamlit_chat import message
import requests
from io import BytesIO

# -----------------------
# Page Config
# -----------------------
st.set_page_config(
    page_title="Lexi Aid- Your Legal Intelligence Assistant",
    page_icon="⚖️",
    layout="wide"
)

# -----------------------
# Sidebar Info
# -----------------------
st.sidebar.image("https://img.icons8.com/color/96/law.png")
st.sidebar.markdown(
    """
    ##  Legal Intelligence Assistant
    This app allows you to:
    - Ask questions to the AI legal chatbot
    - Summarize legal documents (PDF, images)
    - Convert handwritten FIR / notes to digital text
    """
)
st.sidebar.markdown("---")

# -----------------------
# Tabs
# -----------------------
tab1, tab2, tab3 = st.tabs([" Chatbot", " Summarizer", " Handwriting OCR"])

API_URL = "http://127.0.0.1:8000"  # Backend FastAPI URL

# -----------------------
# TAB 1: Chatbot
# -----------------------
with tab1:
    st.markdown("### Ask the Legal AI Chatbot")
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    query = st.text_input("Type your question here...", key="chat_input")
    if st.button("Ask") and query:
        with st.spinner("Generating answer..."):
            try:
                response = requests.post(f"{API_URL}/ask", json={"query": query}).json()
                answer = response.get("answer", "No answer returned.")
            except Exception as e:
                answer = f"[Error] {e}"

        # Store messages
        st.session_state.chat_history.append((query, answer))

    # Display chat messages
    for i, (user_msg, bot_msg) in enumerate(st.session_state.chat_history):
        message(user_msg, is_user=True, key=f"user_{i}")
        message(bot_msg, is_user=False, key=f"bot_{i}")

# -----------------------
# TAB 2: Document Summarizer
# -----------------------
with tab2:
    st.markdown("### Summarize Legal Documents")
    uploaded_file = st.file_uploader("Upload PDF / image file", type=["pdf", "png", "jpg", "jpeg"])
    if uploaded_file:
        st.info("Uploading and summarizing...")
        with st.spinner("Processing document..."):
            try:
                files = {"file": (uploaded_file.name, uploaded_file, uploaded_file.type)}
                response = requests.post(f"{API_URL}/summarize", files=files).json()
                summary = response.get("summary", {})
                st.success(" Summary generated successfully!")

                # Show formatted summary if available
                if "formatted_text" in summary:
                    st.markdown(f"```{summary['formatted_text']}```")
                else:
                    st.json(summary)
            except Exception as e:
                st.error(f"Error: {e}")

# -----------------------
# TAB 3: Handwriting OCR
# -----------------------
# -----------------------
# TAB 3: Handwriting OCR
# -----------------------
with tab3:
    st.markdown("### Convert Handwritten Notes / FIR to Digital Text")
    uploaded_img = st.file_uploader("Upload handwritten image", type=["png", "jpg", "jpeg"], key="ocr")
    if uploaded_img:
        st.image(uploaded_img, caption="Uploaded Image", use_column_width=True)
        if st.button("Extract Text"):
            with st.spinner("Extracting text from handwriting..."):
                try:
                    files = {"file": (uploaded_img.name, uploaded_img, uploaded_img.type)}
                    response = requests.post(f"{API_URL}/handwriting", files=files).json()

                    # Use the correct key returned by backend
                    text = response.get("handwritten_text", "")

                    if text.strip():
                        st.success(" Text extracted successfully!")
                        st.text_area("Extracted Text", text, height=200)
                    else:
                        st.warning(" No text could be extracted.")
                except Exception as e:
                    st.error(f"Error: {e}")
