# Tavily Search Tool

Simple search tool using Tavily API with LangChain and Streamlit UI.

## Project Structure

```
Taivly/
├── app.py              # Frontend - Streamlit UI
├── search_service.py   # Backend - Business Logic
├── requirements.txt    # Dependencies
└── README.md
```

## Files

### `search_service.py` (Business Logic)
- `TavilySearchService` class
- `search()` - Performs Tavily search
- `format_results()` - Formats raw results
- Singleton pattern for service instance

### `app.py` (Frontend UI)
- Streamlit page configuration
- Custom CSS styling
- UI render functions:
  - `render_header()`
  - `render_search_box()`
  - `render_user_query()`
  - `render_results()`
  - `render_footer()`
- `main()` - Application entry point

## Setup

```bash
pip install -r requirements.txt
```

## Run

```bash
streamlit run app.py
```

## Features

- Clean separation of concerns (UI vs Business Logic)
- Search the web using Tavily API
- Beautiful dark-themed Streamlit UI
- Powered by LangChain
