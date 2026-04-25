from modules.euriai_client import euriai_chat
from modules.core.memory import get_history


def call_llm(user_id, module, prompt, system_prompt):
    history = get_history(user_id, module)

    messages = [{"role": "system", "content": system_prompt}]

    if history:
        messages.extend(history)

    messages.append({"role": "user", "content": prompt})

    return euriai_chat(messages)