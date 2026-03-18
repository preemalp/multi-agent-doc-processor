import os
import vertexai
from vertexai.generative_models import GenerativeModel
from dotenv import load_dotenv

load_dotenv()

_model = None

def get_model() -> GenerativeModel:
    global _model
    if _model is None:
        vertexai.init(
            project=os.getenv("GCP_PROJECT_ID"),
            location=os.getenv("GCP_LOCATION", "us-central1"),
        )
        _model = GenerativeModel(os.getenv("GEMINI_MODEL", "gemini-2.0-flash-001"))
    return _model

def call_gemini(prompt: str) -> str:
    model = get_model()
    response = model.generate_content(prompt)
    return response.text.strip()
