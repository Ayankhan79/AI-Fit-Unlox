import os
import sys
import streamlit as st

# Fix imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# ENV fix
os.environ["TOKENIZERS_PARALLELISM"] = "false"

# UI imports
from modules.ui.auth_ui import auth_ui
from modules.ui.dashboard_ui import dashboard_ui
from modules.ui.logger_ui import logger_ui
from modules.ui.planner_ui import planner_ui
from modules.ui.coach_ui import coach_ui
from modules.ui.rag_ui import rag_ui
from modules.ui.bmi_ui import bmi_ui  # ✅ New BMI module

# CONFIG
st.set_page_config(
    page_title="AI Fitness Assistant",
    page_icon="💪",
    layout="wide"
)

# SESSION
if "user_id" not in st.session_state:
    st.session_state["user_id"] = None


def safe_call(func, *args):
    try:
        func(*args)
    except Exception as e:
        st.error(f"Error in {func.__name__}: {str(e)}")
        st.exception(e)


# AUTH FLOW
if not st.session_state["user_id"]:
    safe_call(auth_ui)

else:
    user_id = st.session_state["user_id"]

    # ✅ Sidebar Navigation with icons
    st.sidebar.title("💪 AI Fitness")
    st.sidebar.markdown("---")

    menu = st.sidebar.radio(
        "Navigate",
        [
            "📊 Dashboard",
            "📋 Planner",
            "📝 Logger",
            "🤖 Coach",
            "📄 Chat with PDF",
            "⚖️ BMI Calculator",   # ✅ New
            "🚪 Logout"
        ]
    )

    st.sidebar.markdown("---")
    st.sidebar.caption(f"Logged in as `{user_id[:8]}...`")

    if menu == "📊 Dashboard":
        safe_call(dashboard_ui, user_id)

    elif menu == "📋 Planner":
        safe_call(planner_ui, user_id)

    elif menu == "📝 Logger":
        safe_call(logger_ui, user_id)

    elif menu == "🤖 Coach":
        safe_call(coach_ui, user_id)

    elif menu == "📄 Chat with PDF":
        safe_call(rag_ui, user_id)

    elif menu == "⚖️ BMI Calculator":
        safe_call(bmi_ui, user_id)   # ✅ New

    elif menu == "🚪 Logout":
        st.session_state.clear()
        st.success("Logged out successfully!")
        st.rerun()