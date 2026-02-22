# 📝 Text Simplifier API

A FastAPI backend that processes images using **local Tesseract OCR**, paraphrases/simplifies the extracted text via the **Groq AI API** (Llama 3.3 70B), and returns clean JSON results. Includes a stunning built-in web frontend.

---

## Architecture

```
Browser / Postman / cURL
        │
        ▼
   FastAPI Server
        │
   ┌────┴────┐
   │         │
Tesseract   Groq API
 (Local)   (External)
   │         │
   └────┬────┘
        │
    JSON Response
```

---

## Prerequisites

| Requirement | Version |
|---|---|
| **Python** | 3.8+ |
| **Tesseract OCR** | Latest — [Download here](https://github.com/tesseract-ocr/tesseract) |
| **Groq API Key** | Free at [console.groq.com](https://console.groq.com) |

### Install Tesseract OCR (Windows)

1. Download the installer from: https://github.com/UB-Mannheim/tesseract/wiki
2. Run the installer — use the **default path**: `C:\Program Files\Tesseract-OCR\`
3. Verify installation:
   ```bash
   "C:\Program Files\Tesseract-OCR\tesseract.exe" --version
   ```

---

## Installation

### 1. Clone the repository

```bash
git clone <your-repo-url>
cd text-simplifier-api
```

### 2. Create a virtual environment

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
copy .env.example .env
```

Open `.env` and add your Groq API key:

```
GROQ_API_KEY=gsk_your_actual_key_here
```

### 5. Get a Groq API Key

1. Go to [console.groq.com](https://console.groq.com)
2. Sign up / log in
3. Navigate to **API Keys**
4. Create a new key and copy it into your `.env` file

### 6. Create the uploads directory

```bash
mkdir uploads
```

---

## Running the Server

```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Then open **http://localhost:8000** in your browser to use the web UI.

---

## API Documentation

### `GET /health`

Health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "message": "API is running"
}
```

### `POST /api/process`

Upload an image and receive extracted + simplified text.

**Request:**
- Method: `POST`
- Content-Type: `multipart/form-data`
- Body: `image` — file upload (JPEG or PNG, max 5 MB)

**Response (200):**
```json
{
  "success": true,
  "original_text": "The quick brown fox jumps over the lazy dog.",
  "paraphrased_text": "A fast brown fox leaps over a lazy dog.",
  "processing_time": "2.35s"
}
```

**Error Response (4xx / 5xx):**
```json
{
  "detail": "Error description here"
}
```

---

## Example cURL Command

```bash
curl -X POST http://localhost:8000/api/process \
  -F "image=@path/to/your/image.jpg"
```

---

## Testing Checklist

| Test Case | Expected |
|---|---|
| Valid image with text | 200 — returns original + paraphrased text |
| Invalid file type (.pdf, .txt) | 400 — "Invalid file type" |
| File larger than 5 MB | 400 — "File too large" |
| Image with no readable text | 400 — "No text found in image" |
| Invalid/missing API key | 500 — "Invalid Groq API key" |
| Multiple sequential uploads | Each returns correct results |

---

## Troubleshooting

### ❌ `TesseractNotFoundError`

Tesseract OCR is not installed or the path is incorrect.

**Fix:**
1. Install Tesseract from https://github.com/UB-Mannheim/tesseract/wiki
2. Ensure it's installed at `C:\Program Files\Tesseract-OCR\`
3. If installed elsewhere, update the path in `ocr_service.py`:
   ```python
   pytesseract.pytesseract.tesseract_cmd = r'C:\Your\Custom\Path\tesseract.exe'
   ```

### ❌ `Invalid Groq API key`

Your API key is missing or incorrect.

**Fix:**
1. Check your `.env` file has: `GROQ_API_KEY=gsk_...`
2. Make sure there are no spaces or quotes around the key
3. Generate a new key at [console.groq.com](https://console.groq.com)

### ❌ `Invalid file type`

You uploaded a non-image file.

**Fix:** Only `.jpg`, `.jpeg`, and `.png` files are accepted.

### ❌ `File too large`

The uploaded file exceeds 5 MB.

**Fix:** Compress or resize your image before uploading.

### ❌ `No text found in image`

The OCR could not detect any text in the image.

**Fix:**
- Ensure the image contains clearly visible text
- Use a higher quality / resolution image
- Avoid images with heavy background noise

---

## Project Structure

```
text-simplifier-api/
├── main.py               ← FastAPI app + routes
├── ocr_service.py        ← Tesseract OCR text extraction
├── paraphrase_service.py ← Groq AI paraphrasing
├── file_handler.py       ← File validation + cleanup
├── uploads/              ← Temp image storage (gitignored)
├── static/
│   └── index.html        ← Frontend web UI
├── .env                  ← API keys (not committed)
├── .env.example          ← Template for .env
├── requirements.txt      ← Python dependencies
├── README.md             ← This file
└── .gitignore
```

---

## Tech Stack

- **FastAPI** — Python web framework
- **Tesseract OCR** — Local optical character recognition
- **Groq API** — AI text simplification (Llama 3.3 70B Versatile)
- **Pillow** — Image processing
- **python-dotenv** — Environment variable management

---

## License

This project is for educational purposes.
