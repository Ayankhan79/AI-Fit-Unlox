import streamlit as st
from modules.services.planner_service import generate_plan, fetch_plan


# ✅ Suggestion chips for Planner
PLANNER_SUGGESTIONS = [
    "5-day plan for weight loss",
    "3-day beginner full body plan",
    "6-day muscle building split",
    "4-day plan for improving stamina",
    "Home workout plan no equipment",
    "Plan for busy people (30 min/day)",
    "Upper-lower body split 4 days",
    "Plan for women toning up",
]


def planner_ui(user_id):
    st.title("📋 Workout Planner")

    goal = st.text_input("🎯 Your Goal", placeholder="e.g. Lose fat, Build muscle, Improve endurance")

    col1, col2 = st.columns(2)

    with col1:
        days = st.slider("📅 Days per week", 1, 7, 3)

    with col2:
        # ✅ Mood Selector
        mood = st.selectbox(
            "😊 Current Mood",
            ["", "Energetic 💪", "Tired 😴", "Stressed 😤", "Motivated 🔥", "Lazy 😒", "Sore 😣"]
        )

    # ✅ Injury Mode
    injury = st.text_input(
        "🤕 Any injury or limitation?",
        placeholder="e.g. Lower back pain, Wrist injury (leave blank if none)"
    )

    st.divider()

    # ✅ Suggestion Chips
    st.markdown("**💡 Quick Plan Ideas — tap to generate:**")

    cols = st.columns(4)
    for i, suggestion in enumerate(PLANNER_SUGGESTIONS):
        if cols[i % 4].button(suggestion, key=f"plan_sug_{i}"):
            with st.spinner("Generating your workout plan..."):
                generate_plan(
                    user_id,
                    goal=suggestion,
                    days=days,
                    mood=mood if mood else None,
                    injury=injury if injury else None
                )
            st.success("Plan generated!")
            st.rerun()

    st.divider()

    # ✅ Generate Button
    if st.button("⚡ Generate My Plan", key="gen_plan"):
        if not goal:
            st.warning("Please enter your fitness goal.")
            return

        with st.spinner("Building your personalized workout plan..."):
            generate_plan(
                user_id,
                goal=goal,
                days=days,
                mood=mood if mood else None,
                injury=injury if injury else None
            )

        st.success("✅ Plan Generated!")
        st.rerun()

    # ✅ Display Plan
    plan = fetch_plan(user_id)

    if plan:
        st.divider()

        meta_col1, meta_col2, meta_col3 = st.columns(3)
        meta_col1.markdown(f"**🎯 Goal:** {plan.get('goal', '-')}")
        meta_col2.markdown(f"**📅 Days:** {plan.get('days', '-')}")
        meta_col3.markdown(f"**😊 Mood:** {plan.get('mood', 'Not set') or 'Not set'}")

        if plan.get("injury"):
            st.warning(f"🤕 Injury noted: {plan.get('injury')}")

        st.divider()
        st.markdown(plan["routine"])

        # ✅ Download Plan
        plan_text = (
            f"Goal: {plan.get('goal', '')}\n"
            f"Days: {plan.get('days', '')}\n"
            f"Mood: {plan.get('mood', 'N/A')}\n"
            f"Injury Note: {plan.get('injury', 'None')}\n\n"
            f"{plan.get('routine', '')}"
        )

        st.download_button(
            label="📥 Download Plan as TXT",
            data=plan_text,
            file_name="workout_plan.txt",
            mime="text/plain"
        )