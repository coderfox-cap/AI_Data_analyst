# 🧠 AI Data Intelligence Platform

An AI-powered data analytics tool that automatically cleans, analyzes, visualizes, and generates strategic insights from any dataset — all in one place.

Built with **Python**, **Streamlit**, **Plotly**, and **free-tier LLMs** via OpenRouter.

---

## ✨ Features

### 📊 Smart Data Cleaning
- Auto-detects missing values, duplicates, and constant columns
- Fills numeric gaps using mean/median, categorical gaps using mode
- Full transparency with a detailed cleaning log

### 📈 Auto-Generated Charts
- Histograms for numeric distributions
- Bar charts for categorical breakdowns
- Correlation heatmaps
- Time-series trend lines
- Charts generated automatically based on your data's structure

### 💡 AI-Powered Insights
- Sends structured analysis to an LLM with a crafted prompt
- Surfaces key patterns, risk signals, major drivers, and growth opportunities
- Retry mechanism across 5 free models for reliability

### 🎯 Strategic Recommendations
- Separate AI call generates 3-5 actionable business recommendations
- Based on the insights, not just raw data

### 🤖 Built-in Chat Assistant
- AI chatbot on every page
- Natural language commands: *"remove the bar chart"*, *"change fill to mean"*
- AI converts your text to structured JSON actions and executes them

---

## 🏗️ Architecture

```
Upload CSV/Excel → Auto Clean → Statistical Analysis → Chart Generation → AI Insights → AI Recommendations
```

| File | Purpose |
|---|---|
| `app.py` | Main Streamlit app, sidebar navigation, page routing, CSS |
| `cleaning.py` | Data cleaning pipeline (missing values, duplicates, constants) |
| `analysis.py` | Statistical analysis (numeric summary, correlations, time-series) |
| `charts.py` | Chart generation and rendering with Plotly |
| `insights.py` | AI insights & recommendations with retry mechanism |
| `agent.py` | Chat assistant command interpreter (NL → JSON actions) |
| `state_manager.py` | Streamlit session state initialization |

---

## 🔧 Tech Stack

| Technology | Role |
|---|---|
| **Python** | Core language |
| **Streamlit** | Frontend & backend framework |
| **Plotly** | Interactive chart rendering |
| **Pandas** | Data processing & analysis |
| **OpenRouter API** | Free-tier LLM access |
| **OpenAI SDK** | API client for OpenRouter |

---

## 🚀 Getting Started

### Prerequisites
- Python 3.8+
- An OpenRouter API key ([get one free](https://openrouter.ai/))

### Installation

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/ai-data-intelligence.git
cd ai-data-intelligence

# Install dependencies
pip install streamlit pandas plotly openai

# Add your API key
mkdir .streamlit
echo '[secrets]' > .streamlit/secrets.toml
echo 'OPENROUTER_API_KEY = "your-api-key-here"' >> .streamlit/secrets.toml

# Run the app
streamlit run app.py
```

---

## 📸 How It Works

1. **Upload** any CSV or Excel file on the Overview page
2. **View** auto-cleaned data with metrics and cleaning log
3. **Explore** auto-generated charts on the Analysis page
4. **Read** AI-generated insights on the Insights page
5. **Get** strategic recommendations on the Recommendations page
6. **Chat** with the AI assistant on any page to make modifications

---

## 🔑 Key Technical Decisions

### AI Model Retry Mechanism
Free-tier models on OpenRouter can return empty responses unpredictably. The platform implements an automatic retry system that cycles through 5 different free models until one returns actual content:

```python
FALLBACK_MODELS = [
    "openrouter/free",
    "stepfun/step-3.5-flash:free",
    "liquid/lfm-2.5-1.2b-instruct:free",
    "arcee-ai/trinity-mini:free",
    "nvidia/nemotron-3-nano-30b-a3b:free",
]
```

### Chat Assistant as Command Interpreter
The assistant uses a system prompt that instructs the AI to return either:
- **JSON** for actionable commands (add chart, drop column, etc.)
- **Natural language** for explanatory questions

This pattern keeps the app deterministic — the AI decides *what* to do, and the app handles *how* to do it.

---

## 📄 License

This project is open source and available under the [MIT License](LICENSE).

---

## 🤝 Connect

If you found this useful or have ideas for improvements, feel free to open an issue or connect with me on LinkedIn!
