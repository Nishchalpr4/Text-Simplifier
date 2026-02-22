import time
import logging
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware

from file_handler import validate_and_save, cleanup
from ocr_service import extract_text
from paraphrase_service import paraphrase_text

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Text Simplifier API",
    description="Upload an image, extract text via OCR, and get a simplified version using AI.",
    version="1.0.0"
)

# CORS middleware — allow all origins so the frontend can talk to the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files directory
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def serve_frontend():
    """Serve the frontend HTML page."""
    return FileResponse("static/index.html")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "message": "API is running"}


@app.post("/api/process")
async def process_image(image: UploadFile = File(...)):
    """
    Process an uploaded image:
    1. Validate and save the file
    2. Extract text using Tesseract OCR
    3. Paraphrase/simplify the text using Groq AI
    4. Return the results as JSON
    """
    start = time.time()
    file_path = None

    try:
        logger.info(f"Processing upload: {image.filename}")

        # Step 1: Validate and save file
        file_path = await validate_and_save(image)
        logger.info(f"File saved to: {file_path}")

        # Step 2: Extract text via OCR
        original_text = extract_text(file_path)
        logger.info(f"OCR extracted {len(original_text)} characters")

        # Step 3: Paraphrase text via Groq
        paraphrased_text = await paraphrase_text(original_text)
        logger.info("Paraphrasing complete")

        # Calculate processing time
        processing_time = f"{time.time() - start:.2f}s"

        return {
            "success": True,
            "original_text": original_text,
            "paraphrased_text": paraphrased_text,
            "processing_time": processing_time
        }

    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise

    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"An unexpected error occurred: {str(e)}"
        )

    finally:
        # Always cleanup the uploaded file
        if file_path:
            cleanup(file_path)
            logger.info(f"Cleaned up: {file_path}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
