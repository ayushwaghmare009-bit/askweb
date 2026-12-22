# AskWeb: Professional Research Chatbot

Searches Wikipedia and the web, reads the pages and writes a short answer with numbered citations
and a source-agreement score.

## Features
- Sign up and log in; greets you by name and time of day
- Wikipedia and live web search, with streaming answers and clickable citations
- Source-agreement score: how many sources back the answer (trusted sites count more)
- Politely declines personal messages and sticks to professional, informational questions
- Works with Groq, Google Gemini or a local Ollama model

## Workflow

![Workflow](workflow.png)

1. **Login:** the user signs up or logs in and is greeted according to the time of day.
2. **Filter:** each message is checked. Greetings, personal messages and distress messages get a fixed reply; only professional questions continue.
3. **Search:** the question is rewritten as a search query, then Wikipedia and the web are searched at the same time.
4. **Read:** the top pages are downloaded and cleaned into plain text.
5. **Answer:** the AI writes an answer using only those sources, with citations such as [1] and [2].
6. **Check:** the AI marks each source as supporting, contradicting or unrelated, and a score is calculated. Trusted sites such as Wikipedia, `.gov` and `.edu` count 1.5 times.
7. **Display:** the answer, source cards and the score are shown to the user.

## Tech stack
Python, Flask, SQLite, Requests, BeautifulSoup, OpenAI-compatible LLM APIs (Groq, Gemini, Ollama), HTML, CSS, JavaScript

## Setup (Windows)
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env

Fill in `.env`, then:

    python test_logic.py
    python app.py

Open http://127.0.0.1:5002

## Limitations
- The score measures agreement between sources. It does not guarantee an answer is true.
- Some sites block page reading, so only a snippet is used.
- Keep `.env` private. It is ignored by Git.
