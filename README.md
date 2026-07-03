# RegIQ — Person 1: Upload + Extraction

This is your full module: PDF upload UI → backend API → text extraction.

## Files

| File | What it is |
|---|---|
| `main.py` | FastAPI backend — handles `/upload`, extracts text with pdfplumber |
| `requirements.txt` | Python dependencies |
| `upload.html` | Frontend upload UI (open directly in a browser, or serve it) |

## API Contract (DO NOT change this without telling Aditi/Person 2)

```
POST /upload
  Request:  multipart/form-data, field "file" (a PDF)
  Response: {
    "doc_id": "uuid-string",
    "filename": "circular.pdf",
    "pages": 3,
    "text": "...extracted text..."
  }
```

This `text` field is exactly what Person 2 will feed into her `/analyze`
endpoint. If you change the shape of this response, tell her immediately.

---

## How to run it — step by step

### 1. Set up Python environment

```bash
cd backend
python3 -m venv venv
source venv/bin/activate        # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Start the backend server

```bash
python3 main.py
```

You should see:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
```

Leave this terminal running.

### 3. Test it's alive

Open a new terminal (or your browser) and hit:
```
http://localhost:8000
```
You should get `{"status":"ok","service":"upload-extraction"}`.

You can also test interactively at the auto-generated docs page:
```
http://localhost:8000/docs
```
This gives you a UI where you can upload a PDF and see the response —
useful before you've even built/connected the frontend.

### 4. Open the frontend

Just open `upload.html` directly in your browser (double-click it, or
`open upload.html` / drag into Chrome).

It's already configured to call `http://localhost:8000` — make sure
that matches wherever your backend is actually running.

### 5. Try it

- Drag a PDF onto the drop zone (or click to browse)
- Click "Extract text →"
- You should see the extracted text appear below, with page count and
  character count

There's also a "Run with sample regulation" button — that's a canned
demo (no real upload) for when you want to show the UI without a real
PDF on hand, e.g. during a live demo if wifi is bad.

---

## What "done" looks like for Stage 1

- [ ] Backend starts with no errors
- [ ] `/upload` accepts a PDF and returns `{doc_id, filename, pages, text}`
- [ ] Non-PDF files are rejected with a clear error
- [ ] Empty/corrupt PDFs return a sensible error, not a crash
- [ ] Frontend shows the extracted text after upload
- [ ] Frontend shows a loading state while extracting
- [ ] Frontend shows a readable error if upload fails

## Stage 2 — handing off to Person 2 (Aditi)

Once both of you are ready to connect:
1. Confirm she's expecting `{ text: string }` (or the full response — ask her which)
2. In `upload.html`, after a successful extraction, instead of just
   `console.log`-ing the result, call her `/analyze` endpoint with
   `data.text` as the payload
3. Test end-to-end: PDF in → see her structured JSON output

## Known limitations (tell the team)

- **Scanned/image-only PDFs won't extract any text** — pdfplumber only
  reads text that's actually embedded in the PDF, not pixels. Adding
  OCR (e.g. `pytesseract`) is possible but out of scope unless the
  team decides it's needed for the demo.
- **CORS is wide open (`*`)** in the backend for now — fine for local
  dev, tighten before any real deployment.
- File size capped at 20MB — adjust `MAX_FILE_SIZE_MB` in `main.py` if needed.
