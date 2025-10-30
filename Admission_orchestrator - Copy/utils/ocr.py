from typing import Dict, Any


try:
    import pytesseract
    import cv2
    from pdf2image import convert_from_path
    from PIL import Image
except Exception:
    pytesseract = None
    cv2 = None
    convert_from_path = None
    Image = None


def extract_text_from_docs(docs: Dict[str, Any]) -> Dict[str, str]:
    """docs expects mapping like {"transcript": "/path/to/file.pdf", ...}
    In this prototype, we accept raw text too and pass-through.
    """
    out: Dict[str, str] = {}
    for key, val in docs.items():
        if isinstance(val, str) and val.endswith(".txt"):
            try:
                with open(val, "r", encoding="utf-8") as f:
                    out[key] = f.read()
            except Exception:
                out[key] = ""
        elif isinstance(val, str) and val.lower().endswith((".png", ".jpg", ".jpeg")) and pytesseract and cv2:
            try:
                img = cv2.imread(val)
                gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
                out[key] = pytesseract.image_to_string(gray)
            except Exception:
                out[key] = ""
        elif isinstance(val, str) and val.lower().endswith(".pdf") and convert_from_path and pytesseract:
            try:
                pages = convert_from_path(val)
                text = []
                for p in pages:
                    text.append(pytesseract.image_to_string(p))
                out[key] = "\n".join(text)
            except Exception:
                out[key] = ""
        else:
            # If it's already text (e.g., submitted from API), pass through
            if isinstance(val, str):
                out[key] = val
            else:
                out[key] = ""
    return out