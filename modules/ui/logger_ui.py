import streamlit as st
from datetime import datetime, date
import pandas as pd
from modules.services.progress_service import log_progress, fetch_progress, fetch_weight, log_weight


# ── Workout type presets ───────────────────────────────────────────────────────
WORKOUT_TYPES = [
    "Custom", "Running 🏃", "Cycling 🚴", "Swimming 🏊", "Weight Training 🏋️",
    "HIIT", "Yoga 🧘", "Pilates", "Crossfit", "Boxing 🥊",
    "Jump Rope", "Walking 🚶", "Rowing", "Elliptical", "Stretching"
]

INTENSITY_LABELS = {"Low": 1, "Medium": 2, "High": 3, "Very High": 4}

MUSCLE_GROUPS = [
    "Chest", "Back", "Shoulders", "Biceps", "Triceps",
    "Core / Abs", "Glutes", "Quads", "Hamstrings", "Calves", "Full Body"
]


def logger_ui(user_id):
    st.title("📝 Workout Logger")

    tab_log, tab_history, tab_weight = st.tabs(["➕ Log Workout", "📅 History", "⚖️ Weight Log"])

    # ─────────────────────────────────────────────────────────────────────────
    # TAB 1 — Log a workout
    # ─────────────────────────────────────────────────────────────────────────
    with tab_log:
        st.markdown("#### New Workout Entry")

        col1, col2 = st.columns(2)

        with col1:
            log_date = st.date_input(
                "📅 Date",
                value=date.today(),
                max_value=date.today(),
                key="log_date"
            )
            log_time = st.time_input(
                "🕐 Time",
                value=datetime.now().time(),
                key="log_time"
            )

        with col2:
            workout_type = st.selectbox("🏷️ Workout Type", WORKOUT_TYPES, key="log_type")
            if workout_type == "Custom":
                workout_name = st.text_input(
                    "Custom Workout Name",
                    placeholder="e.g. Morning Jog",
                    key="log_custom_name"
                )
            else:
                workout_name = workout_type

        st.markdown("---")
        col3, col4, col5 = st.columns(3)

        with col3:
            duration_mins = st.number_input(
                "⏱️ Duration (mins)",
                min_value=1, max_value=600, value=30, step=5,
                key="log_duration"
            )

        with col4:
            calories = st.number_input(
                "🔥 Calories Burned",
                min_value=0, max_value=5000, value=200, step=10,
                key="log_calories"
            )

        with col5:
            intensity = st.selectbox(
                "⚡ Intensity",
                list(INTENSITY_LABELS.keys()),
                index=1,
                key="log_intensity"
            )

        # Muscle groups
        muscle_groups = st.multiselect(
            "💪 Muscle Groups Worked",
            MUSCLE_GROUPS,
            key="log_muscles"
        )

        # Distance (only for cardio types)
        cardio_types = ["Running 🏃", "Cycling 🚴", "Swimming 🏊", "Walking 🚶", "Rowing"]
        if workout_type in cardio_types:
            distance_km = st.number_input(
                "📏 Distance (km)",
                min_value=0.0, max_value=500.0, value=0.0, step=0.5,
                key="log_distance"
            )
        else:
            distance_km = 0.0

        # Sets / Reps (for strength)
        strength_types = ["Weight Training 🏋️", "Crossfit", "Custom"]
        if workout_type in strength_types:
            col6, col7 = st.columns(2)
            with col6:
                sets = st.number_input("Sets", min_value=0, max_value=100, value=0, step=1, key="log_sets")
            with col7:
                reps = st.number_input("Reps (per set)", min_value=0, max_value=200, value=0, step=1, key="log_reps")
        else:
            sets, reps = 0, 0

        # Mood before/after
        col8, col9 = st.columns(2)
        with col8:
            mood_before = st.select_slider(
                "😴 Energy Before",
                options=["Very Low", "Low", "Neutral", "Good", "Energized"],
                value="Neutral",
                key="log_mood_before"
            )
        with col9:
            mood_after = st.select_slider(
                "😊 Feeling After",
                options=["Exhausted", "Tired", "Okay", "Good", "Great"],
                value="Good",
                key="log_mood_after"
            )

        notes = st.text_area(
            "📝 Notes (optional)",
            placeholder="e.g. Increased bench press by 5kg, felt strong today...",
            height=100,
            key="log_notes"
        )

        # PR toggle
        is_pr = st.checkbox("🏆 Personal Record (PR) achieved today!", key="log_pr")

        st.markdown("")
        if st.button("✅ Save Workout", type="primary", use_container_width=True):
            name = workout_name.strip() if workout_type == "Custom" else workout_type.strip()
            if not name:
                st.error("Please enter a workout name.")
            else:
                # Build rich notes string
                extra_parts = []
                if duration_mins:
                    extra_parts.append(f"Duration: {duration_mins} mins")
                if intensity:
                    extra_parts.append(f"Intensity: {intensity}")
                if muscle_groups:
                    extra_parts.append(f"Muscles: {', '.join(muscle_groups)}")
                if distance_km > 0:
                    extra_parts.append(f"Distance: {distance_km} km")
                if sets > 0 and reps > 0:
                    extra_parts.append(f"Sets x Reps: {sets}x{reps}")
                extra_parts.append(f"Energy before: {mood_before} | Feeling after: {mood_after}")
                if is_pr:
                    extra_parts.append("🏆 PR Day!")
                if notes.strip():
                    extra_parts.append(notes.strip())

                full_notes = " | ".join(extra_parts)

                # Use chosen date + time
                log_datetime = datetime.combine(log_date, log_time).strftime("%Y-%m-%d %H:%M:%S")

                # Use the existing log_progress but override date manually
                from database.progress_repo import save_progress
                entry = {
                    "date": log_datetime,
                    "workout": name,
                    "calories": calories,
                    "notes": full_notes
                }
                save_progress(user_id, entry)

                st.success(f"✅ Workout logged: **{name}** — {calories} cal burned!")
                st.balloons()

    # ─────────────────────────────────────────────────────────────────────────
    # TAB 2 — History with date filter
    # ─────────────────────────────────────────────────────────────────────────
    with tab_history:
        st.markdown("#### Workout History")

        data = fetch_progress(user_id)

        if not data:
            st.info("No workouts logged yet. Go log your first one!")
        else:
            df = pd.DataFrame(data)
            df["date"] = pd.to_datetime(df["date"])
            df["date_only"] = df["date"].dt.date
            df["calories"] = pd.to_numeric(df["calories"], errors="coerce").fillna(0)

            # Date range filter
            col_f1, col_f2 = st.columns(2)
            min_date = df["date_only"].min()
            max_date = df["date_only"].max()

            with col_f1:
                from_date = st.date_input("From", value=min_date, min_value=min_date, max_value=max_date, key="hist_from")
            with col_f2:
                to_date = st.date_input("To", value=max_date, min_value=min_date, max_value=max_date, key="hist_to")

            # Workout type filter
            all_types = sorted(df["workout"].unique().tolist())
            selected_types = st.multiselect("Filter by Workout Type", all_types, default=all_types, key="hist_type_filter")

            filtered = df[
                (df["date_only"] >= from_date) &
                (df["date_only"] <= to_date) &
                (df["workout"].isin(selected_types))
            ].sort_values("date", ascending=False)

            st.markdown(f"**{len(filtered)} entries** in selected range — **{int(filtered['calories'].sum())} cal** total")
            st.markdown("---")

            for _, row in filtered.iterrows():
                with st.expander(f"📅 {row['date'].strftime('%b %d, %Y %H:%M')}  —  🏋️ {row['workout']}  —  🔥 {int(row['calories'])} cal"):
                    st.write(f"**Notes:** {row['notes'] if row['notes'] else '—'}")

            # Summary chart
            if len(filtered) > 1:
                st.markdown("#### 🔥 Calories Burned")
                chart_df = filtered.groupby("date_only")["calories"].sum().reset_index()
                chart_df = chart_df.rename(columns={"date_only": "Date", "calories": "Calories"})
                st.bar_chart(chart_df.set_index("Date"))

    # ─────────────────────────────────────────────────────────────────────────
    # TAB 3 — Weight Log
    # ─────────────────────────────────────────────────────────────────────────
    with tab_weight:
        st.markdown("#### Weight Tracker")

        col_w1, col_w2 = st.columns(2)
        with col_w1:
            w_date = st.date_input("📅 Date", value=date.today(), max_value=date.today(), key="wt_date")
        with col_w2:
            w_val = st.number_input("⚖️ Weight (kg)", min_value=1.0, max_value=300.0, step=0.1, value=70.0, key="wt_val")

        body_fat = st.number_input(
            "📊 Body Fat % (optional)",
            min_value=0.0, max_value=100.0, step=0.1, value=0.0, key="wt_bf"
        )
        w_notes = st.text_input("📝 Note (optional)", placeholder="e.g. Morning weigh-in", key="wt_note")

        if st.button("💾 Save Weight Entry", use_container_width=True):
            # Save weight via existing service
            log_weight(user_id, w_val)
            st.success(f"Weight {w_val} kg logged for {w_date}!")
            st.rerun()

        st.markdown("---")
        weight_data = fetch_weight(user_id)

        if weight_data and len(weight_data) >= 2:
            df_w = pd.DataFrame(weight_data)
            df_w["date"] = pd.to_datetime(df_w["date"])
            df_w = df_w.sort_values("date")

            # Stats
            current = df_w["weight"].iloc[-1]
            start = df_w["weight"].iloc[0]
            delta = round(current - start, 1)
            delta_str = f"+{delta}" if delta > 0 else str(delta)

            c1, c2, c3 = st.columns(3)
            c1.metric("Current Weight", f"{current} kg")
            c2.metric("Starting Weight", f"{start} kg")
            c3.metric("Total Change", f"{delta_str} kg")

            st.markdown("#### Weight Over Time")
            df_w = df_w.rename(columns={"date": "Date", "weight": "Weight (kg)"})
            st.line_chart(df_w.set_index("Date")["Weight (kg)"])

            st.markdown("#### All Entries")
            st.dataframe(
                df_w[["Date", "Weight (kg)"]].sort_values("Date", ascending=False),
                use_container_width=True
            )

        elif weight_data and len(weight_data) == 1:
            st.info("Log at least 2 entries to see your trend chart.")
        else:
            st.info("No weight entries yet. Log your first one above!")