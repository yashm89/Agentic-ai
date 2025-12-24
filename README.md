# 🗺️ Tavily Search Assistant with Location Agent

A smart search assistant with location-based search and map visualization.

## 🚀 Features

- **Level 1**: LangChain Memory
- **Level 2**: Groq LLM Integration
- **Level 3**: Multi-Tool Agent
- **Level 4**: Location Search with Maps (Coming soon!)

## 📦 Setup

1. **Install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Create `.env` file:**
```bash
cp .env.example .env
```

3. **Add your API keys to `.env`:**
```
TAVILY_API_KEY=your_key_here
GROQ_API_KEY=your_key_here
```

4. **Run the app:**
```bash
streamlit run app.py
```

## 🔐 Security

- API keys are stored in `.env` file (not in code)
- `.env` is in `.gitignore` (won't be pushed to GitHub)

## 📚 Learning Path

- **Level 1**: Memory management
- **Level 2**: LLM integration
- **Level 3**: Agent creation
- **Level 4**: Location services
