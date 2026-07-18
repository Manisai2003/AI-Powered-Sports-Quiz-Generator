# 🏆 AI-Powered Sports Quiz Generator

A Retrieval-Augmented Generation (RAG) app that generates fact-grounded, multiple-choice
sports quizzes by combining:

- **ChromaDB** — a local vector database of historical sports facts
- **DuckDuckGo Search** — live web results for recent news/events
- **Google Gemini** (free tier, no card required) — the LLM that writes the quiz using only the retrieved context

## Setup

1. **Create and activate a virtual environment**

   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate

   # macOS / Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies**

   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. **Add your API key**

   Get a free Gemini API key at https://aistudio.google.com/apikey (no credit card needed).

   Copy `.env.example` to `.env` and paste it in:

   ```bash
   cp .env.example .env
   ```

   ```
   GEMINI_API_KEY=your_new_gemini_key_here
   ```

   ⚠️ Never commit `.env` to GitHub. It's already listed in `.gitignore`.

4. **Run the app**

   ```bash
   streamlit run app.py
   ```

   Streamlit will open the app in your browser (usually at `http://localhost:8501`).

## How it works

1. On first run, `data/sports_facts.json` is vectorized and stored in `chroma_db/`.
2. When you click **Generate Fresh Quiz**, the app:
   - Queries ChromaDB for relevant historical facts about the selected sport
   - Searches the live web via DuckDuckGo for recent news
   - Combines both into a single context block
   - Sends that context + a JSON schema instruction to the LLM
   - Parses the structured JSON response into question cards
3. Click **Check Answer** under each question to see if you got it right, with
   an explanation grounded in the retrieved context.
4. Expand **Inspect Ground Truth** to see exactly what context the LLM was given —
   useful for auditing whether the quiz is actually grounded in real facts.

## Adding more facts

Edit `data/sports_facts.json` and add more `{"sport": ..., "fact": ...}` entries.
Delete the `chroma_db/` folder afterward so it gets rebuilt with the new data
(the app only populates the collection once, when it's empty).

## Troubleshooting

- **SQLite version error**: run `pip install pysqlite3-binary`, then uncomment the
  3-line workaround at the very top of `src/database.py`.
- **LLM output won't parse**: the app already uses Gemini's structured output mode
  (`response_mime_type="application/json"` + a `response_schema`) for reliable parsing.
- **API key errors**: double check `.env` exists, is spelled `GEMINI_API_KEY`, and
  that you've activated your virtual environment before running Streamlit.
- **Quota/rate-limit errors on Gemini's free tier**: the free tier has per-minute
  request limits. If you hit one, wait a minute and try again, or reduce how often
  you click "Generate Fresh Quiz."
