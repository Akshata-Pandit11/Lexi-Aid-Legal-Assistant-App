from fastapi import APIRouter, UploadFile, File
from PIL import Image
import pytesseract
import io

# Create a router instance for modular FastAPI
router = APIRouter(tags=["Handwriting OCR"])

@router.post("/handwriting")
async def extract_handwritten_text(file: UploadFile = File(...)):
    """
    Convert uploaded handwritten image (FIR, notes, etc.) to digital text.
    """
    try:
        # Read image bytes from uploaded file
        image_bytes = await file.read()
        image = Image.open(io.BytesIO(image_bytes))

        # Use pytesseract to extract text
        text = pytesseract.image_to_string(image, lang='eng').strip()

        # Handle case if no text detected
        if not text:
            text = "⚠️ No text detected. Make sure the handwriting is clear."

        return {"handwritten_text": text}

    except Exception as e:
        return {"handwritten_text": f"[Error] Could not extract text: {e}"}
