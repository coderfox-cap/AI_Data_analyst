# agent.py

import json
from openai import OpenAI


# ==========================================
# Claude Client Setup
# ==========================================

def create_client(api_key):
    return OpenAI(
        api_key=api_key,
        base_url="https://openrouter.ai/api/v1"
    )


# ==========================================
# System Instruction (STRICT JSON FIRST)
# ==========================================

SYSTEM_PROMPT = """
You are a command interpreter for a data analytics platform.

Your job:
- If the user request is an actionable operation, return ONLY valid JSON.
- If the request is explanatory or analytical, return natural language.

Allowed JSON actions:

Cleaning:
{
  "action": "change_numeric_fill",
  "value": "mean" or "median"
}

{
  "action": "drop_column",
  "column": "<column_name>"
}

{
  "action": "export_cleaned_dataset"
}

Chart:
{
  "action": "add_chart",
  "chart_type": "histogram" | "boxplot" | "bar" | "scatter" | "line",
  "column": "<column_name>",
  "x": "<column_name>",
  "y": "<column_name>"
}

{
  "action": "replace_chart",
  "target_id": "<chart_id>",
  "chart_type": "histogram" | "boxplot" | "bar" | "scatter" | "line",
  "column": "<column_name>",
  "x": "<column_name>",
  "y": "<column_name>"
}

{
  "action": "remove_chart",
  "target_id": "<chart_id>"
}

{
  "action": "regenerate_insights"
}

If JSON is used:
- Return JSON only.
- No explanation.
- No markdown.
- No extra text.

If not an actionable instruction:
- Return natural language explanation.
"""


# ==========================================
# Interpret User Command
# ==========================================

def interpret_command(client, model, user_input, context_summary):

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {
            "role": "user",
            "content": f"""
            Dataset Context:
            {context_summary}

            User Instruction:
            {user_input}
            """
        }
    ]

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        max_tokens=400
    )

    output = response.choices[0].message.content.strip()

    import re
    # Try parsing JSON first
    try:
        match = re.search(r'\{.*\}', output, re.DOTALL)
        if match:
            action = json.loads(match.group(0))
            return {"type": "action", "data": action}
        else:
            # Fallback if no JSON block found, try parsing the whole output
            action = json.loads(output)
            return {"type": "action", "data": action}
    except:
        # Fallback: treat as explanation
        return {"type": "text", "data": output}