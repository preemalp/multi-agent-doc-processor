from core.vertex import call_gemini

MAX_CHARS = 12000

PRESET_QUESTIONS = [
    "What is the main purpose or objective of this document?",
    "What are the key action items or next steps mentioned?",
    "Are there any risks, concerns, or issues raised?",
    "Who are the key stakeholders or decision makers involved?",
    "What is the overall conclusion or outcome?",
]


def answer_questions(text: str, questions: list[str] = None) -> dict:
    """
    Answer a list of questions about the document.
    Uses PRESET_QUESTIONS by default; pass custom questions to override.
    """
    truncated = text[:MAX_CHARS]
    qs = questions or PRESET_QUESTIONS
    results = {}

    for question in qs:
        prompt = f"""You are a document analyst. Answer the question below based only on the document provided.
If the answer is not present in the document, say "Not mentioned in the document."
Be concise — 1-3 sentences maximum.

Document:
\"\"\"
{truncated}
\"\"\"

Question: {question}

Answer:"""
        results[question] = call_gemini(prompt)

    return results
