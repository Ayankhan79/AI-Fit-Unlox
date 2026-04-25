import streamlit as st
from modules.services.rag_service import process_file, query_rag
from modules.core.memory import add_message, get_history, clear_history
from modules.rag.chroma_store import get_all_files, delete_by_file


# ✅ Suggested questions for PDF chat
PDF_SUGGESTIONS = [
    "Summarize this document",
    "What are the key points?",
    "What exercises are mentioned?",
    "What diet advice is given?",
    "What are the main recommendations?",
    "List all the topics covered",
]


def rag_ui(user_id):
    st.title("📄 Chat with PDF")

    st.markdown("Upload any fitness document, research paper, or diet guide — then **ask questions** about it!")

    st.divider()

    # -------- FILE UPLOAD --------
    st.subheader("📁 Upload Document")

    file = st.file_uploader(
        "Upload a PDF or TXT file",
        type=["pdf", "txt"],
        help="Supported formats: PDF, TXT"
    )

    if file:
        col1, col2 = st.columns([3, 1])
        col1.write(f"📄 **{file.name}** ({round(file.size / 1024, 1)} KB)")

        if col2.button("⚡ Process File"):
            with st.spinner("Reading and indexing your document..."):
                success, msg = process_file(file)

            if success:
                st.success(f"✅ {msg}")
            else:
                st.error(f"❌ {msg}")

    st.divider()

    # -------- FILE LIST --------
    files = get_all_files()

    if files:
        st.subheader("📚 Documents in Knowledge Base")

        for f in files:
            col1, col2 = st.columns([4, 1])
            col1.markdown(f"📄 {f}")

            if col2.button("🗑️ Delete", key=f"del_{f}"):
                st.session_state[f"confirm_delete_{f}"] = True

            if st.session_state.get(f"confirm_delete_{f}"):
                st.warning(f"Are you sure you want to delete **{f}**?")
                c1, c2 = st.columns(2)

                if c1.button("✅ Yes, Delete", key=f"yes_{f}"):
                    delete_by_file(f)
                    st.session_state.pop(f"confirm_delete_{f}", None)
                    st.success("File deleted.")
                    st.rerun()

                if c2.button("❌ Cancel", key=f"no_{f}"):
                    st.session_state.pop(f"confirm_delete_{f}", None)
                    st.rerun()
    else:
        st.info("No documents uploaded yet. Upload a PDF above to get started.")

    st.divider()

    # -------- SUGGESTIONS --------
    if files:
        st.markdown("**💡 Quick Questions — tap to ask:**")

        cols = st.columns(3)
        for i, suggestion in enumerate(PDF_SUGGESTIONS):
            if cols[i % 3].button(suggestion, key=f"rag_sug_{i}"):
                add_message(user_id, "rag", "user", suggestion)

                with st.spinner("Searching your documents..."):
                    answer, sources = query_rag(user_id, suggestion)

                if sources:
                    source_text = "\n".join([f"- {s}" for s in sources])
                    answer = f"{answer}\n\n**Sources:**\n{source_text}"

                add_message(user_id, "rag", "assistant", answer)
                st.rerun()

    st.divider()

    # -------- CHAT HISTORY --------
    col1, col2 = st.columns([6, 1])
    col1.subheader("💬 Chat")

    if col2.button("🗑️ Clear", key="clear_rag"):
        clear_history(user_id, "rag")
        st.rerun()

    history = get_history(user_id, "rag")

    if not history:
        st.info("Ask a question about your uploaded documents below.")

    for msg in history:
        if msg["role"] == "user":
            st.markdown(f"🧑 **You:** {msg['content']}")
        else:
            st.markdown("🤖 **Assistant:**")
            st.markdown(msg["content"])
        st.divider()

    # -------- QUERY INPUT --------
    query = st.text_input(
        "💬 Ask anything about your documents...",
        placeholder="e.g. What exercises are recommended for beginners?",
        key="rag_query"
    )

    if st.button("Ask 🚀", key="rag_ask"):
        if not query:
            st.warning("Please type a question.")
            return

        if not files:
            st.warning("Please upload a document first.")
            return

        add_message(user_id, "rag", "user", query)

        with st.spinner("Searching your documents..."):
            answer, sources = query_rag(user_id, query)

        if sources:
            source_text = "\n".join([f"- {s}" for s in sources])
            answer = f"{answer}\n\n**Sources:**\n{source_text}"

        add_message(user_id, "rag", "assistant", answer)
        st.rerun()