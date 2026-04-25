import streamlit as st


def bmi_ui(user_id):
    st.title("⚖️ BMI Calculator")

    st.markdown("Calculate your **Body Mass Index** and understand your fitness category.")

    col1, col2 = st.columns(2)

    with col1:
        weight = st.number_input("Weight (kg)", min_value=1.0, max_value=300.0, value=70.0, step=0.5)

    with col2:
        height = st.number_input("Height (cm)", min_value=50.0, max_value=250.0, value=170.0, step=0.5)

    if st.button("Calculate BMI"):
        height_m = height / 100
        bmi = weight / (height_m ** 2)
        bmi = round(bmi, 2)

        # ✅ BMI Category
        if bmi < 18.5:
            category = "Underweight"
            color = "blue"
            advice = "You need to gain weight. Focus on calorie surplus and strength training."
            emoji = "🔵"
        elif 18.5 <= bmi < 25:
            category = "Normal Weight"
            color = "green"
            advice = "Great! Maintain your current lifestyle with balanced diet and regular exercise."
            emoji = "🟢"
        elif 25 <= bmi < 30:
            category = "Overweight"
            color = "orange"
            advice = "Consider a calorie deficit diet and more cardio to reach a healthy weight."
            emoji = "🟠"
        else:
            category = "Obese"
            color = "red"
            advice = "Consult a doctor. Focus on gradual weight loss through diet and low-impact exercise."
            emoji = "🔴"

        st.divider()

        # ✅ Display Result
        col1, col2 = st.columns(2)
        col1.metric("Your BMI", bmi)
        col2.markdown(f"### {emoji} {category}")

        st.info(f"💡 **Advice:** {advice}")

        st.divider()

        # ✅ BMI Scale Reference
        st.subheader("📊 BMI Scale")

        scale_data = {
            "Category": ["Underweight", "Normal Weight", "Overweight", "Obese"],
            "BMI Range": ["< 18.5", "18.5 – 24.9", "25 – 29.9", "≥ 30"]
        }

        import pandas as pd
        df = pd.DataFrame(scale_data)
        st.table(df)

        # ✅ Save BMI to session for use in other modules
        st.session_state["bmi"] = bmi
        st.session_state["bmi_category"] = category