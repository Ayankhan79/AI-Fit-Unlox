import streamlit as st
from modules.core.config import MAX_HISTORY


def _get_key(user_id, module):
    return f"{module}_history_{user_id}"


def get_history(user_id, module):
    key = _get_key(user_id, module)
    return st.session_state.get(key, [])


def add_message(user_id, module, role, content):
    key = _get_key(user_id, module)

    if key not in st.session_state:
        st.session_state[key] = []

    st.session_state[key].append({
        "role": role,
        "content": content
    })

    # limit history
    st.session_state[key] = st.session_state[key][-MAX_HISTORY:]


def clear_history(user_id, module):
    key = _get_key(user_id, module)
    st.session_state[key] = []