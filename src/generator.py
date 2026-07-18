import json
from google import genai
from google.genai import types
from src.config import GEMINI_API_KEY
from src.database import query_historic_facts
from src.search import get_live_news_context


def compile_quiz_data(sport, difficulty, num_questions=4):
    """
    1. Gathers context from ChromaDB (historical facts).
    2. Gathers context from DuckDuckGo (live news).
    3. Blends them inside a grounded prompt.
    4. Calls Gemini in JSON mode and returns parsed questions + raw context.

    Returns:
        questions (list[dict]): each dict has keys
            "question", "options" (dict A-D), "correct_answer", "explanation"
        unified_context (str): the raw RAG context used, for auditing.
    """
    # --- Retrieval step ---
    db_query = f"{sport} history cup championships rules records"
    db_matches = query_historic_facts(sport=sport, query_text=db_query, n_results=3)
    db_context = "\n".join(db_matches) if db_matches else "No offline historic data recorded."

    web_context = get_live_news_context(sport)

    unified_context = (
        f"=== HISTORICAL FACTS ===\n{db_context}\n\n"
        f"=== LIVE INTERNET NEWS ===\n{web_context}"
    )

    # --- Generation step ---
    client = genai.Client(api_key=GEMINI_API_KEY)

    system_instruction = (
        "You are an expert sports quiz creator. Write multiple-choice quiz questions "
        "relying strictly on the provided Context. Do not invent facts that are not "
        "present in the Context. If facts are scarce, make reasonable general-knowledge "
        "questions about the sport itself, but never contradict the Context.\n\n"
        f"CONTEXT:\n{unified_context}"
    )

    user_prompt = (
        f"Generate exactly {num_questions} unique multiple-choice questions for the sport: {sport}.\n"
        f"Difficulty target: {difficulty}."
    )

    # JSON schema Gemini should conform to, for reliable structured parsing
    response_schema = {
        "type": "object",
        "properties": {
            "questions": {
                "type": "array",
                "items": {
                    "type": "object",
                    "properties": {
                        "question": {"type": "string"},
                        "options": {
                            "type": "object",
                            "properties": {
                                "A": {"type": "string"},
                                "B": {"type": "string"},
                                "C": {"type": "string"},
                                "D": {"type": "string"},
                            },
                            "required": ["A", "B", "C", "D"],
                        },
                        "correct_answer": {
                            "type": "string",
                            "enum": ["A", "B", "C", "D"],
                        },
                        "explanation": {"type": "string"},
                    },
                    "required": ["question", "options", "correct_answer", "explanation"],
                },
            }
        },
        "required": ["questions"],
    }

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=user_prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            response_mime_type="application/json",
            response_schema=response_schema,
            temperature=0.7,
        ),
    )

    raw_text = response.text

    try:
        parsed = json.loads(raw_text)
        questions = parsed.get("questions", [])
    except (json.JSONDecodeError, AttributeError) as e:
        print(f"Failed to parse LLM JSON output: {e}")
        questions = []

    return questions, unified_context
