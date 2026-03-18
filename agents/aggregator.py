from datetime import datetime


def aggregate(summary: str, extracted: dict, qa: dict) -> dict:
    """Combine outputs from all sub-agents into a single structured result."""
    return {
        "summary": summary,
        "extracted_data": extracted,
        "qa_answers": qa,
        "metadata": {
            "aggregated_at": datetime.now().isoformat(),
            "agents_used": ["summarizer", "extractor", "qa_agent"],
        },
    }
