# Text Simplifier API

Upload an image that has text in it, and this API will extract the text using OCR and then simplify it using AI. You get back both the original and the simplified version.

Built with FastAPI, Tesseract OCR, and Groq (Llama 3.3 70B). There's also a web UI included if you don't want to use Postman/cURL.

# Architecture

```
                          ┌──────────────┐
                          │   Browser    │
                          │  (Frontend)  │
                          └──────┬───────┘
                                 │  POST /api/process
                                 │  (image upload)
                                 ▼
                          ┌──────────────┐
                          │   FastAPI    │
                          │   Server     │
                          │  (main.py)   │
                          └──────┬───────┘
                                 │
                    ┌────────────┼────────────┐
                    ▼            │            ▼
             ┌────────────┐     │     ┌────────────┐
             │ Tesseract  │     │     │  Groq API  │
             │   OCR      │     │     │ (Llama 3.3 │
             │  (Local)   │     │     │    70B)    │
             └─────┬──────┘     │     └─────┬──────┘
                   │            │           │
                   │  raw text  │           │  simplified text
                   └────────────┼───────────┘
                                │
                                ▼
                          ┌──────────────┐
                          │ JSON Response│
                          └──────────────┘
```

## How It Works

The whole thing is a simple pipeline. When you upload an image, here's what happens behind the scenes:

```
Browser/Postman  →  FastAPI Server  →  Tesseract OCR  →  Groq AI  →  JSON back to you
```

### 1. You upload an image

The server first checks if the file is actually a valid image (JPEG or PNG) and that it's not too big (max 5MB). If everything looks good, it saves the image temporarily with a random UUID name so that two people uploading "photo.jpg" at the same time don't overwrite each other.

This happens in `file_handler.py`.

### 2. Tesseract reads the text

The image gets opened with Pillow and handed off to Tesseract — it's an open-source OCR engine that runs locally on your machine (no internet needed for this part). It looks at the image, figures out where the text is, and returns it as a string.

If there's no readable text in the image, the API tells you with a `400` error instead of returning empty results.

This happens in `ocr_service.py`.

### 3. Groq simplifies the text

The raw text from step 2 gets sent to Groq's API. We're using Llama 3.3 70B, which is a large language model. The system prompt tells it to rewrite the text in simpler, clearer language while keeping the original meaning.

Temperature is set to 0.7 — not too creative, not too rigid. Max 1024 tokens so the response doesn't go on forever.

The API key comes from a `.env` file. It's never hardcoded anywhere in the code.

This happens in `paraphrase_service.py`.

### 4. You get the response

The server sends back a JSON object with the original text, the simplified text, and how long the whole thing took. After that, it deletes the temporary image from disk — this cleanup always happens, even if something went wrong earlier, thanks to a `finally` block.

This happens in `main.py`.

Here's what the response looks like:

```json
{
  "success": true,
  "original_text": "The quick brown fox jumps over the lazy dog.",
  "paraphrased_text": "A fast brown fox leaps over a lazy dog.",
  "processing_time": "2.35s"
}
```

---

## What happens when things go wrong

I tried to make errors helpful rather than cryptic:

- Upload a PDF → `400: Invalid file type. Use JPEG or PNG.`
- Upload a 10MB photo → `400: File too large. Max is 5MB.`
- Upload a blank image → `400: No text found in the image.`
- Tesseract not installed → `500: Tesseract OCR is not installed.`
- Bad API key → `500: Invalid Groq API key.`
- Too many requests → `429: Rate limit exceeded.`

---

## Project Structure

```
Text-Simplifier/
├── main.py                 — the main app, routes, ties everything together
├── ocr_service.py          — talks to Tesseract, extracts text from images
├── paraphrase_service.py   — talks to Groq API, simplifies the text
├── file_handler.py         — validates uploads, saves/deletes temp files
├── static/
│   └── index.html          — the web frontend (drag-and-drop UI)
├── uploads/                — where images are saved temporarily
├── Dockerfile              — for running in a container
├── .env                    — your API key goes here (not committed to git)
├── .env.example            — template so you know what to put in .env
├── requirements.txt        — pip dependencies
└── .gitignore
```

---

## Tech Stack

- **FastAPI** — handles HTTP requests, file uploads, and serves the frontend
- **Tesseract OCR** — the actual OCR engine, runs locally
- **Groq API + Llama 3.3 70B** — cloud AI that rewrites the text in simpler words
- **Pillow** — opens images so Tesseract can read them
- **python-dotenv** — loads the `.env` file
- **Uvicorn** — the server that runs FastAPI

---

## The Frontend

There's a web UI at `http://localhost:8000` that you can use instead of Postman. It has drag-and-drop upload, a loading spinner, and shows the original vs simplified text side by side. It also has a "How it works" section with an architecture diagram. It's dark mode and works on mobile too.

This was a bonus feature — the core assignment only requires the API.

---

## Setup

You need Python 3.8+, Tesseract OCR installed on your machine, and a Groq API key (free from [console.groq.com](https://console.groq.com)).

```bash
git clone https://github.com/Nishchalpr4/Text-Simplifier.git
cd Text-Simplifier

python -m venv venv
venv\Scripts\activate

pip install -r requirements.txt

copy .env.example .env
# open .env and paste your Groq API key

uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Then open `http://localhost:8000`.

If you're on Windows, install Tesseract from [here](https://github.com/UB-Mannheim/tesseract/wiki) and use the default install path (`C:\Program Files\Tesseract-OCR\`).

### Docker

```bash
docker build -t text-simplifier .
docker run -p 8000:8000 --env-file .env text-simplifier
```

---

## API

**Health check:**
```
GET /health → { "status": "healthy", "message": "API is running" }
```

**Process an image:**
```bash
curl -X POST http://localhost:8000/api/process -F "image=@photo.jpg"
```
