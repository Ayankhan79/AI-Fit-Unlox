from modules.agents.llm_client import call_llm


def generate_workout_plan(user_id, goal, days, mood=None, injury=None):
    try:
        # ✅ Build mood context
        mood_text = f"\nUser's current mood: {mood}. Adjust intensity accordingly." if mood else ""

        # ✅ Build injury context
        injury_text = f"\nUser has an injury/limitation: {injury}. Completely avoid exercises that involve this area." if injury else ""

        prompt = f"""
Create a {days}-day workout plan.

Goal: {goal}
{mood_text}
{injury_text}

Include:
- Exercises with Sets/Reps
- Rest days
- Warm-up and cool-down
- Adjust intensity based on mood if provided
- Skip or replace exercises that affect any mentioned injury
"""

        return call_llm(
            user_id,
            module="planner",
            prompt=prompt,
            system_prompt="You are a professional fitness trainer. Always personalize plans based on mood and injury constraints."
        )

    except Exception as e:
        return f"Trainer error: {str(e)}"