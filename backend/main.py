"""
RegIQ - Person 1 Module: Upload + Extraction
----------------------------------------------
Owns: PDF upload UI, backend upload API, text extraction.
Deliverable: "Upload PDF -> see extracted text"

API Contract (must match what Person 2 expects as input):
    POST /upload
    Request:  multipart/form-data, field name "file"
    Response: { "text": "...", "filename": "...", "pages": int }
"""

import io
import os
import uuid
import logging
from typing import Optional

import pdfplumber
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------

app = FastAPI(title="RegIQ - Upload & Extraction Service")

# Allow the frontend (running on a different port during dev) to call this API.
# In production, replace "*" with your actual frontend domain.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("upload-service")

# Simple in-memory store so other teammates can fetch extracted text by id
# if they're testing the pipeline before full integration.
# (Swap for a real DB / shared storage later if needed.)
EXTRACTED_DOCS: dict[str, dict] = {}

MAX_FILE_SIZE_MB = 20


# ---------------------------------------------------------------------------
# Response models (this IS the contract Person 2 will rely on)
# ---------------------------------------------------------------------------

class UploadResponse(BaseModel):
    doc_id: str
    filename: str
    pages: int
    text: str


class ErrorResponse(BaseModel):
    error: str


# ---------------------------------------------------------------------------
# Core extraction logic
# ---------------------------------------------------------------------------

def extract_text_from_pdf(file_bytes: bytes) -> tuple[str, int]:
    """
    Extracts all text from a PDF's bytes using pdfplumber.
    Returns (full_text, page_count).
    """
    full_text_parts = []
    try:
        with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
            page_count = len(pdf.pages)
            for i, page in enumerate(pdf.pages):
                page_text = page.extract_text() or ""
                full_text_parts.append(
                    f"\n--- Page {i + 1} ---\n{page_text}"
                )
    except Exception as e:
        logger.exception("PDF parsing failed")
        raise ValueError(f"Could not parse PDF: {e}")

    full_text = "\n".join(full_text_parts).strip()
    return full_text, page_count


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.get("/")
def health_check():
    return {"status": "ok", "service": "upload-extraction"}


@app.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    """
    Accepts a PDF file, extracts its text, and returns it.
    This is THE handoff point to Person 2 (AI Analysis).
    """

    # --- Validation ---
    if file.content_type != "application/pdf" and not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    file_bytes = await file.read()

    size_mb = len(file_bytes) / (1024 * 1024)
    if size_mb > MAX_FILE_SIZE_MB:
        raise HTTPException(
            status_code=400,
            detail=f"File too large ({size_mb:.1f}MB). Max allowed is {MAX_FILE_SIZE_MB}MB."
        )

    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")

    # --- Extraction ---
    try:
        text, pages = extract_text_from_pdf(file_bytes)
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e))

    if not text:
        raise HTTPException(
            status_code=422,
            detail="No extractable text found. This PDF may be a scanned image "
                   "(would need OCR, which is out of scope for this module)."
        )

    # --- Store + respond ---
    doc_id = str(uuid.uuid4())
    EXTRACTED_DOCS[doc_id] = {
        "filename": file.filename,
        "pages": pages,
        "text": text,
    }

    logger.info(f"Extracted {len(text)} chars from {pages} pages -> doc_id={doc_id}")

    return UploadResponse(
        doc_id=doc_id,
        filename=file.filename,
        pages=pages,
        text=text,
    )


@app.get("/document/{doc_id}", response_model=UploadResponse)
def get_document(doc_id: str):
    """
    Lets Person 2 (or anyone) fetch a previously extracted document by id,
    useful during Stage 2 pair-integration testing.
    """
    doc = EXTRACTED_DOCS.get(doc_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    return UploadResponse(doc_id=doc_id, **doc)


if __name__ == "__main__":
    import uvicorn
    import webbrowser
    import threading
    def open_browser():
        import time
        time.sleep(1.5)
        webbrowser.open("file:///D:/regiq-p1/frontend/upload.html")
    threading.Thread(target=open_browser, daemon=True).start()
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
