
import json
from typing import Any

from gemini_service import call_gemini


def parse_json_response(raw_text: str) -> dict[str, Any]:
    cleaned = raw_text.strip()

    if cleaned.startswith("```"):
        cleaned = cleaned.split("\n", 1)[-1]

        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise RuntimeError(
            "Gemini ka response valid JSON nahi tha. Dobara try karo."
        ) from exc

    if not isinstance(parsed, dict):
        raise RuntimeError("Gemini response ka format expected format mein nahi hai.")

    return parsed


def analyze_paper(paper_text: str, difficulty: str) -> dict[str, Any]:
    prompt = f"""You are an expert AI Research Paper Analyst.
Analyze the research paper and return ONLY valid JSON. Do not add markdown fences.

Target audience difficulty level: {difficulty}
- Beginner: simple, jargon-free language with helpful analogies.
- Undergraduate: clear academic language suitable for a CSE college student.
- Researcher: precise technical terminology and methodological rigor.

Use this exact JSON structure:
{{
    "title": "Detected paper title or filename",
    "problemStatement": "2-4 sentences explaining the problem being solved",
    "methodology": "3-5 sentences explaining the proposed method, model, or algorithm",
    "keyFindings": ["Finding 1", "Finding 2", "Finding 3"],
    "limitations": ["Limitation 1", "Limitation 2"],
    "citations": {{
        "ieee": "Formatted IEEE citation",
        "apa": "Formatted APA citation"
    }}
}}

Do not invent paper metadata, results, metrics, or author names.
Use [Not specified] for missing details.

Research Paper Text:
{paper_text}"""

    return parse_json_response(call_gemini(prompt, json_output=True))


def generate_questions(paper_text: str, difficulty: str) -> list[dict[str, str]]:
    prompt = f"""You are a college professor preparing viva/exam questions from a research paper.

Difficulty level: {difficulty}.

Generate 5 useful questions with concise answers and a short direct quote
or section reference as evidence.

Base every answer and evidence item strictly on the supplied paper.
Do not invent quotes.

Return ONLY valid JSON, no markdown fences, with this structure:
{{
    "questions": [
        {{
            "question": "Question text",
            "answer": "Clear answer based strictly on the paper",
            "evidence": "Short quote or section reference from the paper"
        }}
    ]
}}

Research Paper Text:
{paper_text}"""

    data = parse_json_response(call_gemini(prompt, json_output=True))
    questions = data.get("questions", [])

    if not isinstance(questions, list):
        raise RuntimeError("Gemini ne questions ka expected format return nahi kiya.")

    return questions


def chat_with_paper(paper_text: str, question: str) -> str:
    prompt = f"""You are a strict, evidence-based Research Paper Assistant.

Answer the user's question using ONLY the provided research paper text.

Rules:
1. If the answer is not in the paper, reply exactly: "Not mentioned in the paper."
2. Include a short "Source Evidence:" line quoting relevant wording from the paper.
3. Do not invent page numbers, quotes, facts, or citations.
4. Keep the answer clear and concise.

Research Paper Text:
{paper_text}

User Question: {question}"""

    return call_gemini(prompt)
