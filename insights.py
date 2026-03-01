# insights.py

import json


# ==========================================
# Build Context for LLM (Compact & Structured)
# ==========================================

def build_insight_context(analysis_results):

    overview = analysis_results["overview"]
    numeric_summary = analysis_results["numeric_summary"]
    top_corr = analysis_results["top_correlations"]
    time_series = analysis_results["time_series_info"]

    context = {
        "dataset_shape": overview["shape"],
        "numeric_columns": overview["numeric_columns"],
        "categorical_columns": overview["categorical_columns"],
        "datetime_columns": overview["datetime_columns"],
    }

    if numeric_summary is not None and not isinstance(numeric_summary, dict):
        context["numeric_summary"] = numeric_summary.head(10).to_dict()

    cat_summary = analysis_results.get("categorical_summary")
    if cat_summary:
        context["categorical_summary"] = cat_summary

    if top_corr is not None:
        context["top_correlations"] = top_corr.to_dict(orient="records")

    if time_series:
        context["time_series_detected"] = time_series

    missing = analysis_results.get("missing")
    if missing is not None and not missing.empty:
        context["missing_values"] = missing.to_dict()

    return context


# ==========================================
# Fallback Models (tried in order)
# ==========================================

FALLBACK_MODELS = [
    "openrouter/free",
    "stepfun/step-3.5-flash:free",
    "liquid/lfm-2.5-1.2b-instruct:free",
    "arcee-ai/trinity-mini:free",
    "nvidia/nemotron-3-nano-30b-a3b:free",
]


def _call_with_retry(client, primary_model, messages, max_tokens=500):
    """Try primary_model first, then fallback models until one returns content."""

    models_to_try = [primary_model] + [m for m in FALLBACK_MODELS if m != primary_model]

    for model in models_to_try:
        try:
            print(f"[AI] Trying model: {model}")
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                max_tokens=max_tokens
            )
            content = response.choices[0].message.content
            if content and content.strip():
                print(f"[AI] ✅ Got response from: {model}")
                return content.strip()
            else:
                print(f"[AI] ⚠ Empty response from: {model}, trying next...")
        except Exception as e:
            print(f"[AI] ❌ Error from {model}: {e}, trying next...")

    return None


# ==========================================
# Generate Insights
# ==========================================

def generate_insights(client, model, analysis_results):

    context = build_insight_context(analysis_results)

    prompt = f"""
    You are an expert Data Analyst and Business Strategist.

    I have uploaded a dataset. After cleaning it, I ran a statistical analysis. 
    Here is the structured summary of the dataset:

    {context}

    Based ONLY on this data, provide a comprehensive analysis.
    Do not use generic filler words. Format your response clearly with headings and bullet points.
    
    Provide:
    1. Key Patterns (What stands out in the distributions or correlations?)
    2. Major Drivers (Which variables seem to impact others the most?)
    3. Risk Signals (Are there alarming trends or data anomalies?)
    4. Growth Opportunities (Where is there room for improvement or expansion?)
    5. Operational Inefficiencies (What data points suggest wasted resources or time?)
    """

    messages = [{"role": "user", "content": prompt}]
    result = _call_with_retry(client, model, messages, max_tokens=500)

    if result:
        return result
    else:
        return "⚠ AI returned empty response. All models failed."


# ==========================================
# Generate Recommendations
# ==========================================

def generate_recommendations(client, model, insights_text):

    prompt = f"""
    You are an expert Data Strategist.

    A data analyst has provided the following key insights from a dataset:
    
    {insights_text}
    
    Based ONLY on these insights, provide 3 to 5 clear, strategic business recommendations.
    Format your response as a bulleted list.
    Do not decline the request, and do not explain what you are going to do—just provide the recommendations.
    """

    messages = [{"role": "user", "content": prompt}]
    result = _call_with_retry(client, model, messages, max_tokens=400)

    if result:
        return result
    else:
        return "⚠ AI returned empty response for recommendations. All models failed."