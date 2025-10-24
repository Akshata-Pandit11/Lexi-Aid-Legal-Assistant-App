# backend/modules/summarizer.py
import re
import fitz  # PyMuPDF
from textwrap import fill
from PIL import Image
import pytesseract
import io

def extract_text(file_path):
    """Extract text from PDF (or images in PDF)."""
    try:
        doc = fitz.open(file_path)
        text = ""
        for page in doc:
            page_text = page.get_text()
            if not page_text.strip():
                for img_index, img in enumerate(page.get_images(full=True)):
                    xref = img[0]
                    base_image = doc.extract_image(xref)
                    image_bytes = base_image["image"]
                    image = Image.open(io.BytesIO(image_bytes))
                    page_text += pytesseract.image_to_string(image, lang='eng')
            text += page_text
        doc.close()
        return text
    except Exception as e:
        return f"[Error extracting text]: {e}"

def extractive_summary(text):
    """Create a structured + paragraph summary."""
    clean_text = re.sub(r"\s+", " ", text)

    case_title_match = re.search(r"(.+?vs\.?.+?)(?:on|dated|$)", clean_text, re.IGNORECASE)
    court_match = re.search(r"IN THE (.+?) AT", clean_text, re.IGNORECASE)
    date_match = re.search(r"DATED THIS THE (.+?)(?:DAY|,|$)", clean_text)
    judges = re.findall(r"THE HON'?BLE.*?JUSTICE\s+[A-Z\s]+", clean_text)
    case_numbers = re.findall(r"W\.?A\.?\.?NO\.\s*\d+/\d+", clean_text)

    summary_table = {
        "Case Title": case_title_match.group(1).strip() if case_title_match else "Not Found",
        "Court": court_match.group(1).strip().title() if court_match else "Not Found",
        "Date": date_match.group(1).strip().title() if date_match else "Not Found",
        "Judges": "; ".join(judges) if judges else "Not Found",
        "Case Numbers": ", ".join(case_numbers[:5]) + ("..." if len(case_numbers) > 5 else "") if case_numbers else "Not Found",
    }

    paragraph = (
        f"This case titled **{summary_table['Case Title']}** was heard in the "
        f"**High Court of {summary_table['Court']}**, on **{summary_table['Date']}**. "
        f"The bench comprised {summary_table['Judges']}. "
        f"The petitions included {summary_table['Case Numbers']}. "
        f"The matter primarily concerns land acquisition under the KIADB Act. "
        f"The judgment discusses responsibilities and decisions of both parties."
    )

    formatted_text = "\n" + "="*80 + "\n"
    formatted_text += " STRUCTURED SUMMARY\n" + "="*80 + "\n"
    for k, v in summary_table.items():
        formatted_text += f"{k:<15}: {v}\n"
    formatted_text += "="*80 + "\n\n"
    formatted_text += "  PARAGRAPH SUMMARY\n" + "="*80 + "\n"
    formatted_text += fill(paragraph, width=100) + "\n"
    formatted_text += "="*80 + "\n"

    return {"structured_summary": summary_table, "paragraph_summary": paragraph, "formatted_text": formatted_text}
