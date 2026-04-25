import streamlit as st
from modules.services.auth_service import register_user, login_user


def auth_ui():

    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

    #MainMenu, footer {visibility: hidden;}

    .stApp {
        background: #0a0a0f;
    }

    .stTabs [data-baseweb="tab-list"] {
        background: rgba(255,255,255,0.04) !important;
        border-radius: 12px !important;
        padding: 4px !important;
        border: 1px solid rgba(255,255,255,0.06) !important;
        gap: 0 !important;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 9px !important;
        font-family: 'Syne', sans-serif !important;
        font-weight: 600 !important;
        font-size: 0.88rem !important;
        letter-spacing: 0.04em !important;
        color: #5a5a6e !important;
        background: transparent !important;
        padding: 0.55rem 1.5rem !important;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #FF6B35, #FF9A3C) !important;
        color: #fff !important;
        box-shadow: 0 4px 14px rgba(255,107,53,0.35) !important;
    }
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] {
        display: none !important;
    }

    .stTextInput > div > div > input {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.1) !important;
        border-radius: 10px !important;
        color: #e8e8f0 !important;
        font-family: 'DM Sans', sans-serif !important;
        font-size: 0.95rem !important;
        padding: 0.7rem 1rem !important;
    }
    .stTextInput > div > div > input:focus {
        border-color: rgba(255,107,53,0.5) !important;
        box-shadow: 0 0 0 3px rgba(255,107,53,0.12) !important;
    }
    .stTextInput > label {
        font-family: 'DM Sans', sans-serif !important;
        font-size: 0.78rem !important;
        font-weight: 500 !important;
        letter-spacing: 0.08em !important;
        text-transform: uppercase !important;
        color: #6b6b82 !important;
    }

    div[data-testid="column"] .stButton > button {
        background: linear-gradient(135deg, #FF6B35 0%, #FF9A3C 100%) !important;
        border: none !important;
        border-radius: 11px !important;
        color: #fff !important;
        font-family: 'Syne', sans-serif !important;
        font-weight: 700 !important;
        font-size: 0.9rem !important;
        letter-spacing: 0.06em !important;
        padding: 0.7rem 1.5rem !important;
        width: 100% !important;
        margin-top: 1.2rem !important;
        box-shadow: 0 6px 20px rgba(255,107,53,0.3) !important;
        text-transform: uppercase !important;
    }
    div[data-testid="column"] .stButton > button:hover {
        box-shadow: 0 10px 28px rgba(255,107,53,0.45) !important;
        transform: translateY(-1px) !important;
    }
    </style>
    """, unsafe_allow_html=True)

    # ── Brand header ──────────────────────────────────────────
    st.markdown("""
    <div style="text-align:center; padding: 3rem 0 2rem;">
        <div style="font-size:3.2rem; filter: drop-shadow(0 0 24px rgba(255,107,53,0.7)); margin-bottom:0.4rem;">💪</div>
        <div style="font-family:'Syne',sans-serif; font-weight:800; font-size:2.4rem;
                    letter-spacing:-0.03em;
                    background: linear-gradient(135deg, #FF6B35 0%, #FF9A3C 60%, #FFD166 100%);
                    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
                    background-clip: text; line-height:1.1; margin-bottom:0.4rem;">
            AI FITNESS
        </div>
        <div style="font-size:0.8rem; color:#3d3d55; letter-spacing:0.14em;
                    text-transform:uppercase; font-family:'DM Sans',sans-serif;">
            Your intelligent training partner
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Card (centered column) ────────────────────────────────
    left, mid, right = st.columns([1, 2, 1])
    with mid:
        st.markdown("""
        <div style="background: rgba(255,255,255,0.03);
                    border: 1px solid rgba(255,255,255,0.07);
                    border-radius: 20px; padding: 2rem 2rem 1.5rem;
                    box-shadow: 0 24px 60px rgba(0,0,0,0.5),
                                inset 0 1px 0 rgba(255,255,255,0.07);">
        """, unsafe_allow_html=True)

        tab1, tab2 = st.tabs(["Sign In", "Create Account"])

        with tab1:
            st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
            u = st.text_input("Username", key="login_user", placeholder="Enter your username")
            p = st.text_input("Password", type="password", key="login_pass", placeholder="Enter your password")

            if st.button("Sign In →", key="login_btn"):
                if not u or not p:
                    st.error("Please fill in both fields.")
                else:
                    uid = login_user(u, p)
                    if uid:
                        st.session_state["user_id"] = uid
                        st.rerun()
                    else:
                        st.error("Invalid username or password.")

        with tab2:
            st.markdown("<div style='height:0.5rem'></div>", unsafe_allow_html=True)
            u = st.text_input("Username", key="reg_user", placeholder="Choose a unique username")
            p = st.text_input("Password", type="password", key="reg_pass", placeholder="Min 6 characters")

            if st.button("Create Account →", key="reg_btn"):
                if not u or not p:
                    st.error("Please fill in both fields.")
                elif len(p) < 6:
                    st.error("Password must be at least 6 characters.")
                else:
                    uid = register_user(u, p)
                    if uid:
                        st.success("Account created! Head to Sign In.")
                    else:
                        st.error("Username already taken. Try another.")

        st.markdown("</div>", unsafe_allow_html=True)

    # ── Footer ────────────────────────────────────────────────
    st.markdown("""
    <div style="text-align:center; margin-top:2rem; font-size:0.75rem;
                color:#2a2a3a; font-family:'DM Sans',sans-serif; letter-spacing:0.04em;">
        Powered by AI &nbsp;·&nbsp; Your data stays private
    </div>
    """, unsafe_allow_html=True)