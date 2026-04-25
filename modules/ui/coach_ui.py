import streamlit as st
from modules.services.progress_service import fetch_progress
from modules.agents.coach_agent import generate_coaching_advice
from modules.core.memory import add_message, get_history, clear_history


# ✅ Suggestions per mode
WORKOUT_SUGGESTIONS = [
    "What should I train today?",
    "How do I build muscle faster?",
    "How many rest days per week?",
    "Best exercises for belly fat?",
    "How do I break a plateau?",
    "Upper body workout for today",
    "How to improve my stamina?",
    "What is a good beginner routine?",
]

DIET_SUGGESTIONS = [
    "What should I eat after workout?",
    "How many calories should I eat daily?",
    "How much protein do I need?",
    "What to eat before a workout?",
    "Best foods for muscle gain?",
    "Best foods for weight loss?",
    "Give me a full day meal plan",
    "What foods should I avoid?",
]

BOTH_SUGGESTIONS = [
    "Give me a complete fitness plan",
    "What should I eat and train today?",
    "Plan my week - workout and diet",
    "I want to lose weight - full plan",
    "I want to build muscle - full plan",
    "Help me as a complete beginner",
    "How do I recover faster?",
    "I have 30 mins/day - full plan",
]


def coach_ui(user_id):
    st.title("🤖 AI Coach")

    # ✅ Goal Input
    goal = st.text_input(
        "🎯 Your Fitness Goal",
        placeholder="e.g. Lose 10kg, Build muscle, Run a marathon, Get fit"
    )

    st.divider()

    # ✅ Mode Selector — the key new feature
    st.subheader("📌 What do you need help with?")

    mode = st.radio(
        "Choose advice type:",
        ["Workout Related 🏋️", "Diet Recommendations 🥗", "Both 💪🥗"],
        horizontal=True,
        key="coach_mode"
    )

    st.divider()

    col1, col2 = st.columns(2)

    # ✅ Mood Selector
    with col1:
        mood = st.selectbox(
            "😊 How are you feeling today?",
            ["", "Energetic 💪", "Tired 😴", "Stressed 😤", "Motivated 🔥", "Lazy 😒", "Sore 😣"],
            key="coach_mood"
        )

    # ✅ Injury Mode
    with col2:
        injury = st.text_input(
            "🤕 Any injury or limitation?",
            placeholder="e.g. Knee pain, Shoulder injury (leave blank if none)",
            key="coach_injury"
        )

    st.divider()

    # ✅ Dynamic Suggestion Chips based on selected mode
    if mode == "Workout Related 🏋️":
        suggestions = WORKOUT_SUGGESTIONS
        chip_label = "💡 Quick Workout Questions:"
    elif mode == "Diet Recommendations 🥗":
        suggestions = DIET_SUGGESTIONS
        chip_label = "💡 Quick Diet Questions:"
    else:
        suggestions = BOTH_SUGGESTIONS
        chip_label = "💡 Quick Full Plan Requests:"

    st.markdown(f"**{chip_label}**")

    cols = st.columns(4)
    for i, suggestion in enumerate(suggestions):
        if cols[i % 4].button(suggestion, key=f"coach_sug_{i}_{mode}"):
            if not goal:
                st.warning("⚠️ Please enter your fitness goal first.")
            else:
                add_message(user_id, "coach", "user", f"[{mode}] {suggestion}")
                progress = fetch_progress(user_id)

                with st.spinner("Coach is thinking..."):
                    reply = generate_coaching_advice(
                        user_id,
                        goal,
                        progress,
                        mood=mood if mood else None,
                        injury=injury if injury else None,
                        mode=mode
                    )

                add_message(user_id, "coach", "assistant", reply)
                st.rerun()

    st.divider()

    # ✅ Clear Chat
    col_title, col_clear = st.columns([6, 1])
    col_title.subheader("💬 Chat")
    if col_clear.button("🗑️ Clear", key="clear_coach"):
        clear_history(user_id, "coach")
        st.rerun()

    # ✅ Chat History with Markdown rendering
    history = get_history(user_id, "coach")

    if not history:
        st.info("Ask your coach a question or tap a suggestion above to get started.")

    for msg in history:
        if msg["role"] == "user":
            content = msg["content"]
            # Strip the mode prefix for cleaner display
            if content.startswith("["):
                bracket_end = content.find("]")
                if bracket_end != -1:
                    content = content[bracket_end + 2:]
            st.markdown(f"🧑 **You:** {content}")
        else:
            st.markdown("🤖 **Coach:**")
            st.markdown(msg["content"])
        st.divider()

    # ✅ Custom Input with dynamic placeholder
    if mode == "Workout Related 🏋️":
        placeholder = "e.g. What exercises should I do today?"
    elif mode == "Diet Recommendations 🥗":
        placeholder = "e.g. What should I eat for breakfast before gym?"
    else:
        placeholder = "e.g. Give me a full plan for today"

    user_input = st.text_input(
        "💬 Ask anything...",
        placeholder=placeholder,
        key="coach_input"
    )

    if st.button("Send 🚀", key="coach_send"):
        if not goal:
            st.warning("⚠️ Please enter your fitness goal first.")
            return

        if not user_input:
            st.warning("⚠️ Please type a message.")
            return

        add_message(user_id, "coach", "user", f"[{mode}] {user_input}")
        progress = fetch_progress(user_id)

        with st.spinner("Coach is thinking..."):
            reply = generate_coaching_advice(
                user_id,
                goal,
                progress,
                mood=mood if mood else None,
                injury=injury if injury else None,
                mode=mode
            )

        add_message(user_id, "coach", "assistant", reply)
        st.rerun()