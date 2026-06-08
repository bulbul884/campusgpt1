from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import shutil
import os

from document_loader import load_document
from chunking import chunk_text
from embedding import create_embeddings
from vector_store import store_vectors
from rag import generate_response

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



BASE_DIR = os.path.dirname(os.path.abspath(__file__))

UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


@app.get("/")
def home():
    return {"message": "Campus GPT Backend Running"}


@app.post("/upload")
async def upload_document(file: UploadFile = File(...)):

    file_path = f"{UPLOAD_FOLDER}/{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    text = load_document(file_path)

    chunks = chunk_text(text)

    embeddings = create_embeddings(chunks)

    store_vectors(chunks, embeddings)

    return {
        "message": "Document uploaded and processed successfully"
    }


@app.get("/query")
def query_chatbot(question: str):

    answer = generate_response(question)

    return {
        "question": question,
        "answer": answer
    }