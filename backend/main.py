from fastapi import FastAPI, UploadFile, File, HTTPException
import pdfplumber
import os
from transformers import pipeline

app = FastAPI()

# Load free local AI model
generator = pipeline(
    "text-generation",  # Use text-generation, works on transformers locally
    model="google/flan-t5-base"
)

# Function to extract text from PDF
def extract_text(file_path):
    text = ""
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".pdf":
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
    else:
        raise ValueError("Only PDF files are supported.")

    if not text.strip():
        raise ValueError("No readable text found in PDF.")

    return text

# API endpoint
@app.post("/process/")
async def process(file: UploadFile = File(...), grade: int = 6):
    try:
        # Save uploaded file
        contents = await file.read()
        with open("temp.pdf", "wb") as f:
            f.write(contents)

        # Extract text
        text = extract_text("temp.pdf")

        # Prompt for AI
        prompt = f"""
Task: Simplify the text below for a Grade {grade} student.
After simplifying, provide:

1. 5 bullet point notes.
2. 5 simple question and answer pairs.

Text:
{text[:800]}
"""

        # Generate result
        result = generator(prompt, max_length=400, do_sample=True)

        return {"result": result[0]["generated_text"]}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))