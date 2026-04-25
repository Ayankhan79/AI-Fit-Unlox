from modules.agents.llm_client import call_llm


def _build_workout_prompt(goal, history_text, mood, injury, has_history):
    if not has_history:
        return f"""
You are an expert fitness coach. The user needs a WORKOUT plan.

User Goal: {goal}
Mood Today: {mood or "Not specified"}
Injury / Limitation: {injury or "None"}
Workout History: No history yet — treat as a beginner.

YOUR TASK — Respond with ONLY workout advice:
1. **Beginner Workout Plan** — suggest specific exercises with sets and reps
2. **Weekly Routine** — how many days and which muscle groups
3. **Key Tips** — form, rest, progression
4. **Motivation** — one strong motivational line

STRICT RULES:
- Do NOT mention food, diet, or nutrition at all
- Focus only on exercises, sets, reps, rest periods
- Adjust intensity based on mood if provided
- Avoid any exercises involving the injured area
"""
    else:
        return f"""
You are an expert fitness coach. The user needs WORKOUT feedback and advice.

User Goal: {goal}
Mood Today: {mood or "Not specified"}
Injury / Limitation: {injury or "None"}

Recent Workout History (last 5 sessions):
{history_text}

YOUR TASK — Respond with ONLY workout advice:
1. **Workout Feedback** — analyze the recent sessions specifically (mention actual workouts they did)
2. **What to Improve** — specific changes to their routine based on what you see
3. **Next Workout** — give exact exercises, sets, reps for their next session
4. **Recovery Tips** — rest, sleep, muscle recovery (no food/diet)
5. **Motivation** — personalized to their goal and mood

STRICT RULES:
- Do NOT mention food, diet, macros, or nutrition at all
- Reference their actual logged workouts by name
- Adjust next workout intensity based on their mood today
- Skip or replace any exercise that involves the injured area
- Be specific — no vague generic advice
"""


def _build_diet_prompt(goal, history_text, mood, injury, has_history):
    if not has_history:
        return f"""
You are an expert sports nutritionist and diet coach. The user needs DIET advice.

User Goal: {goal}
Mood Today: {mood or "Not specified"}
Injury / Limitation: {injury or "None"}
Workout History: No history yet — give general diet plan for their goal.

YOUR TASK — Respond with ONLY diet and nutrition advice:
1. **Calorie Target** — estimated daily calories for their goal (surplus/deficit/maintenance)
2. **Macros Breakdown** — protein, carbs, fat in grams
3. **Meal Plan** — suggest breakfast, lunch, dinner, snacks with specific foods
4. **Best Foods for Goal** — top 5 foods they should eat
5. **Foods to Avoid** — what to cut out
6. **Hydration** — daily water intake recommendation
7. **Timing** — when to eat (pre/post workout meals)

STRICT RULES:
- Do NOT mention any exercises, workouts, or training at all
- Give specific food names — not vague like "eat healthy"
- Consider any injury for anti-inflammatory food suggestions if relevant
- Adjust energy recommendations based on mood if provided
- Be practical and realistic with meal suggestions
"""
    else:
        return f"""
You are an expert sports nutritionist and diet coach. The user needs DIET advice.

User Goal: {goal}
Mood Today: {mood or "Not specified"}
Injury / Limitation: {injury or "None"}

Recent Workout Activity (use this to estimate calorie needs):
{history_text}

YOUR TASK — Respond with ONLY diet and nutrition advice:
1. **Calorie Needs** — based on their workout intensity and goal, estimate daily calories
2. **Macros Breakdown** — protein, carbs, fat in grams (based on activity level)
3. **Pre-Workout Meal** — what to eat before training
4. **Post-Workout Meal** — what to eat after training for recovery
5. **Full Day Meal Plan** — breakfast, lunch, dinner, snacks with specific foods
6. **Supplements** — if any are recommended for their goal (optional)
7. **Hydration** — daily water intake based on activity

STRICT RULES:
- Do NOT mention any exercises, workouts, or training plans
- Use their actual workout data to estimate calorie burn and needs
- Give specific food names and portions — not vague advice
- If they burned high calories (e.g. 500+), reflect that in the meal plan
- Be practical — suggest foods that are easy to prepare
"""


def _build_both_prompt(goal, history_text, mood, injury, has_history):
    if not has_history:
        return f"""
You are an expert AI fitness coach and sports nutritionist. The user wants BOTH workout and diet advice.

User Goal: {goal}
Mood Today: {mood or "Not specified"}
Injury / Limitation: {injury or "None"}
Workout History: No history yet — treat as a beginner.

YOUR TASK — Give a complete fitness + nutrition response:

## 🏋️ WORKOUT PLAN
1. **Beginner Routine** — exercises with sets and reps
2. **Weekly Schedule** — which days to train which muscle groups
3. **Key Form Tips**

## 🥗 DIET PLAN
4. **Daily Calorie Target** — for their goal
5. **Macros** — protein, carbs, fat in grams
6. **Meal Plan** — breakfast, lunch, dinner, snacks with specific foods
7. **Pre & Post Workout Meals**

## 💡 OVERALL TIPS
8. **Top 3 Tips** — to achieve their goal faster
9. **Motivation** — one strong personalized line

STRICT RULES:
- Keep workout and diet sections clearly separated with headers
- Adjust everything based on mood and injury
- Be specific — exact exercises, exact foods, exact numbers
"""
    else:
        return f"""
You are an expert AI fitness coach and sports nutritionist. The user wants BOTH workout and diet advice.

User Goal: {goal}
Mood Today: {mood or "Not specified"}
Injury / Limitation: {injury or "None"}

Recent Workout History (last 5 sessions):
{history_text}

YOUR TASK — Give a complete fitness + nutrition response:

## 🏋️ WORKOUT FEEDBACK & NEXT STEPS
1. **Feedback** — analyze their recent sessions specifically (name the actual workouts)
2. **Improvements** — what to change in their routine
3. **Next Workout** — exact exercises, sets, reps
4. **Recovery** — rest and muscle recovery tips

## 🥗 DIET RECOMMENDATIONS
5. **Calorie Needs** — based on their activity level and goal
6. **Macros Breakdown** — protein, carbs, fat in grams
7. **Pre & Post Workout Meals** — specific foods
8. **Full Day Meal Plan** — breakfast, lunch, dinner, snacks
9. **Foods to Prioritize & Avoid**

## 💡 COMBINED TIPS
10. **Top 3 Actionable Tips** — for fastest progress
11. **Motivation** — personalized to their goal and mood

STRICT RULES:
- Keep workout and diet sections clearly separated with headers
- Reference their actual logged workouts by name
- Adjust intensity and calorie recommendations based on mood
- Avoid exercises and suggest anti-inflammatory foods for injury if applicable
- Give specific numbers — no vague advice
"""


def generate_coaching_advice(user_id, goal, progress_data, mood=None, injury=None, mode="Workout Related 🏋️"):
    try:
        has_history = bool(progress_data)

        history_text = ""
        if has_history:
            recent = progress_data[-5:]
            history_text = "\n".join([
                f"• {e.get('date', '')} | Workout: {e.get('workout', '')} | Calories Burned: {e.get('calories', 0)} cal | Notes: {e.get('notes', '-')}"
                for e in recent
            ])

        # ✅ Route to correct prompt based on mode
        if mode == "Workout Related 🏋️":
            prompt = _build_workout_prompt(goal, history_text, mood, injury, has_history)
            system_prompt = (
                "You are an expert fitness coach. You ONLY give workout, exercise, "
                "training, and recovery advice. You NEVER mention food, diet, or nutrition. "
                "Always be specific with exercise names, sets, reps, and rest periods."
            )

        elif mode == "Diet Recommendations 🥗":
            prompt = _build_diet_prompt(goal, history_text, mood, injury, has_history)
            system_prompt = (
                "You are an expert sports nutritionist. You ONLY give diet, nutrition, "
                "meal planning, and hydration advice. You NEVER mention exercises or workout plans. "
                "Always be specific with food names, portions, calories, and macros."
            )

        else:  # Both
            prompt = _build_both_prompt(goal, history_text, mood, injury, has_history)
            system_prompt = (
                "You are an expert AI fitness coach AND sports nutritionist. "
                "You give both workout and diet advice in clearly separated sections. "
                "Always use the headers provided. Be specific with exercise names, sets, reps, "
                "food names, portions, calories, and macros. Never be vague."
            )

        return call_llm(
            user_id,
            module="coach",
            prompt=prompt,
            system_prompt=system_prompt
        )

    except Exception as e:
        return f"Coach error: {str(e)}"