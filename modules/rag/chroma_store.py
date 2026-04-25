import chromadb
from chromadb.config import Settings
from modules.core.config import CHROMA_DIR, COLLECTION_NAME

# Persistent client
client = chromadb.Client(
    Settings(persist_directory=CHROMA_DIR)
)

collection = client.get_or_create_collection(
    name=COLLECTION_NAME
)


def add_documents(ids, documents, embeddings, metadatas):
    collection.add(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )


def query_documents(query_embedding, top_k=4):
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=top_k
    )
    return results


def delete_by_file(filename):
    collection.delete(where={"file": filename})


def get_all_files():
    data = collection.get()
    files = set()

    for meta in data.get("metadatas", []):
        if meta and "file" in meta:
            files.add(meta["file"])

    return list(files)