import json
import re
from core.vertex import call_gemini

MAX_CHARS = 12000


def extract(text: str) -> dict:
    truncated = text[:MAX_CHARS]
    prompt = f"""You are a structured data extractor.

Extract the following fields from the document below and return ONLY valid JSON.
Do not include any explanation, markdown, or code fences — just raw JSON.

Fields to extract:
- "entities": list of people, companies, and organisations mentioned
- "dates": list of dates or time periods mentioned
- "amounts": list of monetary values or quantities mentioned
- "key_topics": list of 3-7 main topics or themes
- "document_type": one of [contract, report, invoice, email, proposal, meeting_notes, other]

Document:
\"\"\"
{truncated}
\"\"\"

JSON:"""

    raw = call_gemini(prompt)

    # Strip any accidental markdown fences
    raw = re.sub(r"```(?:json)?", "", raw).strip().rstrip("`").strip()

    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Fallback: return partial structure with raw text
        return {
            "entities": [],
            "dates": [],
            "amounts": [],
            "key_topics": [],
            "document_type": "other",
            "raw_extraction": raw,
        }
