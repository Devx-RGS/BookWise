---
title: BookWise AI
emoji: 📚
colorFrom: green
colorTo: blue
sdk: gradio
app_file: hf_app.py
pinned: false
---

# BookWise AI

> Your Intelligent Library Assistant — powered by AI Agents, RAG Caching, and Live Internet Search.

![Python](https://img.shields.io/badge/Python-3.10+-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-3.x-lightgrey?logo=flask)
![Groq](https://img.shields.io/badge/LLM-Groq%20120B-orange)
![ChromaDB](https://img.shields.io/badge/VectorDB-ChromaDB-green)

## What is BookWise AI?

BookWise AI is an **Agentic AI application** that recommends books based on any topic. It uses:

- **Groq (120B LLM)** as the AI brain for understanding queries and generating responses
- **Google Books API** as the live data source for fetching real book data
- **ChromaDB** as a local vector database for intelligent caching (RAG)
- **LangGraph** for orchestrating the AI agent's tool-calling workflow
- **Flask** for the web interface with a premium dark-mode chat UI

### How It Works (Intelligent Caching)

```
User asks for books



  Check ChromaDB    Is this topic already cached?
  (Local Cache)



   Cache
    Hit?

    Yes    No


   Return  Call Google
   cached  Books API
   books

          Save results
          to ChromaDB


          Return fresh
          books to user
```

## Tech Stack

| Layer           | Technology                 |
| --------------- | -------------------------- |
| Language        | Python 3.10+               |
| Web Framework   | Flask                      |
| AI/LLM          | Groq (openai/gpt-oss-120b) |
| Agent Framework | LangGraph                  |
| Vector Database | ChromaDB (Persistent)      |
| External API    | Google Books API v1        |
| Frontend        | HTML + CSS + JavaScript    |

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/BookWise.git
cd BookWise
```

### 2. Create Virtual Environment

```bash
python -m venv venv

# Windows
.\venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup API Keys

```bash
# Copy the example env file
cp .env.example .env
```

Edit `.env` and add your actual API keys:

- **Groq API Key**: Get it from [https://console.groq.com/keys](https://console.groq.com/keys)
- **Google Books API Key**: Get it from [Google Cloud Console](https://console.cloud.google.com/apis)

### 5. Run the Application

```bash
python app.py
```

Open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

## Project Structure

```
BookWise/
 app.py              # Flask web server (routes, session management)
 smart_agent.py      # AI Agent logic (LangGraph + Tool + ChromaDB)
 requirements.txt    # Python dependencies
 .env                # API keys (NOT tracked by git)
 .env.example        # Template for required env variables
 .gitignore          # Git ignore rules
 templates/
    index.html      # Chat UI (dark mode)
 static/
    css/
       style.css   # Premium styling
    js/
        app.js      # Chat logic & interactions
 chroma_db/          # Local vector database (auto-created)
```

## Features

- **AI Agent** with autonomous tool-calling capability
- **Intelligent RAG Caching** — avoids redundant API calls
- **Live Internet Search** via Google Books API
- **Premium Chat Interface** with dark mode
- **Per-user session history** — no data leaks between users
- **Blazing fast** responses via Groq's LPU hardware

## License

MIT License
