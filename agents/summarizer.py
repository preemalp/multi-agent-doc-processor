from core.vertex import call_gemini

MAX_CHARS = 12000  # truncate very long docs to stay within token limits


def summarize(text: str) -> str:
    truncated = text[:MAX_CHARS]
    prompt = f"""You are a document summarizer.

Summarize the following document in 4-6 sentences.
Focus on: the main purpose, key decisions or findings, and any outcomes or next steps.
Be concise and professional.

Document:
\"\"\"
{truncated}
\"\"\"

Summary:"""
    return call_gemini(prompt)
