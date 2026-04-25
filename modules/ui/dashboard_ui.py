import streamlit as st
import pandas as pd
import time
from modules.services.progress_service import (
    fetch_progress,
    get_streak,
    needs_rest,
    get_calorie_progress,
    fetch_weight,
    log_weight
)
from modules.agents.llm_client import call_llm


# ── Motivation Quote ──────────────────────────────────────────────────────────

def get_motivation_quote(user_id):
    key = f"motivation_quote_{user_id}"

    if key not in st.session_state:
        with st.spinner("Fetching your daily spark..."):
            quote = call_llm(
                user_id=user_id,
                module="motivation",
                prompt="Give me one short powerful fitness motivation quote. Just the quote, no explanation, no author.",
                system_prompt="You are a fitness motivator. Return only a single motivational quote under 20 words."
            )
            st.session_state[key] = quote

    return st.session_state[key]


def dashboard_ui(user_id):
    st.title("📊 Dashboard")

    # ── Motivation Quote Card ─────────────────────────────────────────────────
    quote = get_motivation_quote(user_id)

    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@1,600&family=DM+Sans:wght@400;500&display=swap');

    .quote-card {{
        background: linear-gradient(135deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
        border: 1px solid rgba(255,107,53,0.25);
        border-radius: 18px;
        padding: 2rem 2.2rem 1.6rem;
        position: relative;
        overflow: hidden;
        margin-bottom: 0.5rem;
    }}
    .quote-card::before {{
        content: '"';
        position: absolute;
        top: -10px;
        left: 18px;
        font-family: 'Playfair Display', serif;
        font-size: 7rem;
        line-height: 1;
        color: rgba(255,107,53,0.15);
        pointer-events: none;
    }}
    .quote-card::after {{
        content: '';
        position: absolute;
        bottom: 0; right: 0;
        width: 180px; height: 180px;
        border-radius: 50%;
        background: radial-gradient(circle, rgba(255,107,53,0.08) 0%, transparent 70%);
        pointer-events: none;
    }}
    .quote-text {{
        font-family: 'Playfair Display', serif;
        font-style: italic;
        font-size: 1.22rem;
        font-weight: 600;
        color: #e8e8f0;
        line-height: 1.65;
        position: relative;
        z-index: 1;
        margin-bottom: 1rem;
    }}
    .quote-label {{
        font-family: 'DM Sans', sans-serif;
        font-size: 0.72rem;
        font-weight: 500;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        color: rgba(255,107,53,0.7);
    }}
    </style>

    <div class="quote-card">
        <div class="quote-text">{quote}</div>
        <div class="quote-label">Daily Motivation</div>
    </div>
    """, unsafe_allow_html=True)

    if st.button("🔄 New Quote"):
        key = f"motivation_quote_{user_id}"
        # Clear the cached quote AND the memory so LLM gives a fresh one
        st.session_state.pop(key, None)
        # Also clear the motivation history so it doesn't repeat
        mem_key = f"motivation_history_{user_id}"
        st.session_state.pop(mem_key, None)
        st.rerun()

    st.divider()

    # ── Stats Row ─────────────────────────────────────────────────────────────
    streak = get_streak(user_id)
    rest_needed, rest_msg = needs_rest(user_id)
    data = fetch_progress(user_id)
    total_workouts = len(data) if data else 0
    total_calories = sum(e.get("calories", 0) for e in data) if data else 0

    col1, col2, col3 = st.columns(3)
    col1.metric("🔥 Workout Streak", f"{streak} day(s)")
    col2.metric("🏋️ Total Workouts", total_workouts)
    col3.metric("🔥 Total Calories Burned", f"{total_calories} cal")

    st.divider()

    # ── Rest Day ──────────────────────────────────────────────────────────────
    if rest_needed:
        st.warning(rest_msg)
    else:
        st.success(rest_msg)

    st.divider()

    # ── Calorie Goal ──────────────────────────────────────────────────────────
    st.subheader("🎯 Today's Calorie Goal")
    today_cal, goal_cal = get_calorie_progress(user_id, daily_goal=500)

    goal_input = st.number_input(
        "Set Daily Calorie Burn Goal",
        min_value=100, max_value=5000, value=500, step=50, key="calorie_goal"
    )

    today_cal, _ = get_calorie_progress(user_id, daily_goal=goal_input)
    progress = min(today_cal / goal_input, 1.0)

    st.progress(progress)
    st.write(f"**{today_cal} / {goal_input} cal** burned today")

    if today_cal >= goal_input:
        st.success("🎉 Daily calorie goal reached!")
    else:
        st.write(f"*{goal_input - today_cal} cal remaining*")

    st.divider()

    # ── Weight Progress ───────────────────────────────────────────────────────
    st.subheader("⚖️ Weight Progress")
    weight_data = fetch_weight(user_id)

    with st.expander("Log Today's Weight"):
        w = st.number_input("Weight (kg)", min_value=1.0, max_value=300.0, step=0.5, key="weight_log")
        if st.button("Save Weight"):
            log_weight(user_id, w)
            st.success("Weight logged!")
            st.rerun()

    if weight_data and len(weight_data) > 1:
        df_w = pd.DataFrame(weight_data)
        df_w = df_w.rename(columns={"date": "Date", "weight": "Weight (kg)"})
        st.line_chart(df_w.set_index("Date")["Weight (kg)"])
    elif weight_data:
        st.info("Log at least 2 entries to see the chart.")
    else:
        st.info("No weight data yet. Log your weight above.")

    st.divider()

    # ── Calories Chart ────────────────────────────────────────────────────────
    if data and len(data) > 1:
        st.subheader("🔥 Calories Burned Over Time")
        df = pd.DataFrame(data)
        df["calories"] = pd.to_numeric(df["calories"], errors="coerce").fillna(0)
        df = df.rename(columns={"date": "Date", "calories": "Calories"})
        st.bar_chart(df.set_index("Date")["Calories"])
        st.divider()

    # ── Recent Workouts ───────────────────────────────────────────────────────
    if not data:
        st.info("No workouts logged yet. Head to the Logger!")
        return

    st.subheader("📋 Recent Workouts")
    for e in reversed(data[-5:]):
        st.write(f"📅 {e['date']}")
        st.write(f"🏋️ {e['workout']}")
        st.write(f"🔥 {e['calories']} cal")
        st.write(f"📝 {e['notes']}")
        st.divider()