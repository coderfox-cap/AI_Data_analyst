import os
import json
from openai import OpenAI
import toml

secrets = toml.load(".streamlit/secrets.toml")
api_key = secrets.get("OPENROUTER_API_KEY")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key,
)

model = "openrouter/free"

prompt = f"""
You are a Senior-Level Autonomous AI Data Analyst.

Based on this structured dataset analysis:

{{'dataset_shape': (10, 5), 'numeric_columns': ['A', 'B'], 'categorical_columns': ['C'], 'datetime_columns': []}}

Provide:
- Key Patterns
- Major Drivers
- Risk Signals
- Growth Opportunities
- Operational Inefficiencies
"""

models = [
    "openrouter/free",
    "stepfun/step-3.5-flash:free",
    "liquid/lfm-40b:free",
    "liquid/lfm-2.5-1.2b-instruct:free",
    "nvidia/nemotron-nano-12b-v2-vl:free",
    "qwen/qwen-2.5-coder-32b-instruct:free",
]

for model in models:
    try:
        print(f"\\nTesting INSIGHTS model: {model}")
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=400
        )
        content = response.choices[0].message.content
        print("Response Content:", repr(content[:200] + "..." if content else content))
    except Exception as e:
        print("Error:", e)


