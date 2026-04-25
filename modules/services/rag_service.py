from modules.rag.ingestion import ingest_file
from modules.rag.retriever import retrieve
from modules.agents.llm_client import call_llm
from modules.core.memory import add_message


# ---------------- FILE PROCESSING ----------------
def process_file(file):
    try:
        ingest_file(file)
        return True, "File processed and stored in vector DB"
    except Exception as e:
        return False, f"Processing error: {str(e)}"


# ---------------- QUERY RAG ----------------
def query_rag(user_id, query):
    try:
        # Retrieve context from ChromaDB
        context, sources = retrieve(query)

        # If nothing found
        if not context or context.strip() == "":
            return "No relevant information found in your documents.", []

        # Prompt for LLM (STRICT grounding)
        prompt = f"""
You MUST answer using ONLY the provided context.

If the answer is not in the context, say:
"I couldn't find this in the uploaded documents."

-------------------
Context:
{context}
-------------------

Question:
{query}

Answer clearly and concisely.
"""

        # Call LLM with memory
        answer = call_llm(
            user_id=user_id,
            module="rag",
            prompt=prompt,
            system_prompt="You are a strict document-based QA assistant. Do not hallucinate."
        )

        return answer, sources

    except Exception as e:
        return f"RAG error: {str(e)}", []


# ---------------- OPTIONAL: DIRECT CHAT PIPELINE ----------------
def rag_chat(user_id, query):
    """
    Full pipeline:
    - stores user message
    - gets answer
    - stores assistant reply
    """

    add_message(user_id, "rag", "user", query)

    answer, sources = query_rag(user_id, query)

    # Attach sources nicely
    if sources:
        source_text = "\n".join([f"- {s}" for s in sources])
        answer = f"{answer}\n\nSources:\n{source_text}"

    add_message(user_id, "rag", "assistant", answer)

    return answer