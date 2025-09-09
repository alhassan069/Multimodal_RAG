from fastapi import FastAPI, UploadFile, File, HTTPException
from typing import Annotated
from pathlib import Path
import shutil
from RAG.processor import DocumentProcessor
from RAG.processor import process_pdf
import asyncio


app = FastAPI()

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

processed_files = []
unprocessed_files = []
uploaded_files = []

document_processor = DocumentProcessor()


'''
GET /health             # System status
'''
@app.get("/health")
def health_check():
    return {"status": "ok"}



@app.post("/documents/upload")
def upload_documents(files: Annotated[list[UploadFile], File(description="Multiple files as UploadFile")]):
    if len(files) > 5:  # Limit number of files
        return {"error": "Too many files. Maximum 5 files allowed."}
    
    result = []
    error = []
    for file in files:
        try:
            with open(UPLOAD_DIR / file.filename, "wb") as buffer:
                shutil.copyfileobj(file.file, buffer)
            result.append(file.filename)
        except Exception as e:
            error.append(f"Error uploading file: {file.filename}")

    print(f"Files uploaded successfully: {files}")
    uploaded_files.extend(result)
    asyncio.run(process_documents())
    return {"filenames": result, "error": error}



'''
GET /documents/           # List processed documents
'''
@app.get("/documents/")
def list_documents():
    return {"status": "ok"}


'''
POST /query              # RAG queries
'''
@app.post("/query")
def query(query: str):
    return {"status": "ok"}




async def process_documents():
    print(uploaded_files)
    print("Processing documents...")
    for file in uploaded_files:
        if file.endswith(".pdf"):
            rv = await process_pdf(file=file)
            print(rv)
        elif file.endswith(".docx"):
            document_processor.process_docx(file)
        elif file.endswith(".html"):
            document_processor.process_html(file)
        else:
            unprocessed_files.append(file)
