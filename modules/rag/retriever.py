from modules.rag.embedder import embed_query
from modules.rag.chroma_store import query_documents
from modules.core.config import TOP_K


def retrieve(query):
    query_emb = embed_query(query)
    results = query_documents(query_emb, TOP_K)

    documents = results.get("documents", [[]])[0]
    metadatas = results.get("metadatas", [[]])[0]

    print("🔍 Retrieved chunks:", len(documents))

    context_chunks = []
    sources = []

    for doc, meta in zip(documents, metadatas):
        # ✅ Skip empty or whitespace-only chunks
        if not doc or len(doc.strip()) < 20:
            print("⚠️ Skipping empty chunk")
            continue

        context_chunks.append(doc.strip())

        if meta:
            sources.append(f"{meta.get('file')} (chunk {meta.get('chunk')})")

    if not context_chunks:
        print("❌ No valid content in retrieved chunks")
        return "", []

    context = "\n\n".join(context_chunks)
    return context, list(set(sources))