# Service Call Recording Analysis

Interactive web application for analyzing HVAC service call recordings with AI-powered compliance checks and sales insights.

## 🚀 Live Demo

[View Analysis](https://your-username.github.io/Takehome/web/)

## 📁 Project Structure

```
Takehome/
├── web/                    # Static web application (for deployment)
│   ├── index.html
│   ├── styles.css
│   ├── app.js
│   └── example.json        # Analysis output with transcript
├── trans.py           # Audio transcription (AssemblyAI)
├── insight.py         # LLM analysis (OpenAI)
└── utterances_clean.json  # Cleaned transcript data
```

## 🛠️ Setup & Usage

### Prerequisites
- Python 3.8+
- AssemblyAI API key
- OpenAI API key

### Installation
```bash
pip install requests openai
```

### 1. Transcribe Audio
```bash
# Set API key in trans.py
python trans.py
# Outputs: utterances_clean.json
```

### 2. Generate Analysis
```bash
export OPENAI_API_KEY="your-key"
python insight.py
# Outputs: web/example.json
```

### 3. Preview Locally
```bash
cd web
python -m http.server 8000
# Visit http://localhost:8000
```

## 📊 Analysis Features

- **Compliance Check**: 6 key stages (Introduction, Diagnosis, Solution, Upsell, Maintenance, Closing)
- **Coverage Rating**: Good/Partial/Missed for each stage
- **Evidence-Based**: Timestamped quotes from transcript
- **Sales Insights**: Signals, positives, and missed opportunities
- **Call Type Classification**: Automatic categorization

## 🎨 Technology Stack

- **Frontend**: Vanilla JS, CSS (dark theme)
- **Transcription**: AssemblyAI (speaker diarization)
- **Analysis**: OpenAI GPT-4o (structured JSON output)
- **Deployment**: GitHub Pages (static hosting)

## 📝 Assignment Context

This is a take-home assignment for analyzing service call recordings. The goal is to evaluate technician performance and identify sales opportunities through:
- Automated transcription
- AI-powered compliance analysis
- Clear, reviewable web interface

## 🔒 Data Privacy

Audio files and API keys are excluded from version control. Only processed analysis results are included.

## 📄 License

Created for educational/assignment purposes.
