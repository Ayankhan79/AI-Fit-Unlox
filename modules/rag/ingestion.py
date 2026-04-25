import os
import uuid

from modules.core.config import RAG_DATA_DIR
from modules.rag.embedder import embed_texts
from modules.rag.utils import chunk_text
from modules.rag.chroma_store import add_documents, delete_by_file

from pypdf import PdfReader
import pytesseract
from pdf2image import convert_from_bytes

# ✅ Cross-platform Tesseract path fix — set TESSERACT_PATH in your .env if needed
tesseract_path = os.getenv("TESSERACT_PATH", "/usr/bin/tesseract")
pytesseract.pytesseract.tesseract_cmd = tesseract_path

def extract_text_from_pdf(file):
    try:
        reader = PdfReader(file)
        text = ""

        for page in reader.pages:
            content = page.extract_text()
            if content:
                text += content + "\n"

        # ✅ Clean null bytes that come from unicode-encoded PDFs
        text = text.replace('\x00', '')

        if text.strip() and len(text.strip()) > 50:
            print("✅ PDF text extracted normally, length:", len(text))
            return text

        print("⚠️ pypdf returned empty or too short, trying OCR...")

    except Exception as e:
        print("PDF error:", e)

    # OCR fallback
    try:
        print("⚠️ Using OCR...")
        images = convert_from_bytes(file.getvalue())

        text = ""
        for img in images:
            text += pytesseract.image_to_string(img)

        return text

    except Exception as e:
        print("OCR failed:", e)

    return None


def extract_text(file):
    if file.type == "text/plain":
        return file.getvalue().decode("utf-8")

    if file.type == "application/pdf":
        return extract_text_from_pdf(file)

    return None

def ingest_file(file):
    filename = file.name
    delete_by_file(filename)

    path = os.path.join(RAG_DATA_DIR, filename)
    with open(path, "wb") as f:
        f.write(file.getbuffer())

    text = extract_text(file)

    if not text or len(text.strip()) < 50:  # ✅ guard against empty extraction
        print("❌ No usable text extracted")
        return

    # ✅ Clean extracted text
    import re
    text = re.sub(r'\x00', '', text)           # remove null bytes
    text = re.sub(r'[^\x20-\x7E\n]', ' ', text)  # remove non-ASCII garbage
    text = re.sub(r'\s{3,}', '\n', text)       # collapse excessive whitespace

    print("📄 Cleaned text length:", len(text))

    chunks = chunk_text(text)

    # ✅ Filter out empty or too-short chunks before embedding
    chunks = [c for c in chunks if len(c.strip()) > 30]

    print("🔹 Valid chunks to store:", len(chunks))

    if not chunks:
        print("❌ All chunks were empty after cleaning")
        return

    embeddings = embed_texts(chunks)
    ids = [str(uuid.uuid4()) for _ in chunks]
    metadatas = [{"file": filename, "chunk": i} for i in range(len(chunks))]

    add_documents(ids, chunks, embeddings, metadatas)
    print("✅ Stored in ChromaDB:", filename)
