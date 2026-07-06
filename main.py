"""CLI entry point for the Interview Agent."""

from __future__ import annotations

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any

from agent import InterviewAgent
from config import TRANSCRIPTS_DIR
from session import InterviewSession


def main() -> None:
    """Run the interview agent from the command line."""
    try:
        candidate_name = input("Candidate name: ").strip()
        role = input("Interview role: ").strip()

        if not candidate_name:
            raise ValueError("Candidate name is required.")
        if not role:
            raise ValueError("Interview role is required.")

        agent = InterviewAgent()
        session = agent.start_session(candidate_name=candidate_name, role=role)

        for question in session.questions:
            print(f"\nQuestion {question.id}")
            print(question.question)

            answer_text = input("Answer: ").strip()
            evaluation = agent.submit_answer(
                session=session,
                question=question,
                answer_text=answer_text,
            )

            print(f"\nScore: {evaluation.score}/10")
            print_list("Strengths", evaluation.strengths)
            print_list("Weaknesses", evaluation.weaknesses)
            print_list("Suggestions", evaluation.suggestions)

        finalized_session = agent.finalize_session(session)

        print("\nFinal Interview Summary")
        print(f"Overall Score: {finalized_session.overall_score}/10")
        print(f"Recommendation: {finalized_session.recommendation}")

        transcript_path = save_transcript(finalized_session)
        print(f"\nTranscript saved to: {transcript_path}")

    except Exception as exc:
        print(f"\nError: {exc}")


def print_list(title: str, items: list[str]) -> None:
    """Display a titled list of strings in the CLI."""
    print(f"{title}:")
    if not items:
        print("- None")
        return

    for item in items:
        print(f"- {item}")


def save_transcript(session: InterviewSession) -> Path:
    """Save a completed interview session as formatted JSON.

    Args:
        session: The completed interview session.

    Returns:
        The path to the saved transcript file.
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    candidate_slug = slugify(session.candidate_name)
    transcript_path = (
        TRANSCRIPTS_DIR / f"interview_{candidate_slug}_{timestamp}.json"
    )

    transcript_path.write_text(
        serialize_session(session),
        encoding="utf-8",
    )

    return transcript_path


def serialize_session(session: InterviewSession) -> str:
    """Serialize an interview session as pretty-printed JSON."""
    if hasattr(session, "model_dump_json"):
        return session.model_dump_json(indent=2)

    session_data: dict[str, Any] = session.dict()
    return json.dumps(session_data, indent=2, default=str)


def slugify(value: str) -> str:
    """Convert a candidate name into a safe filename component."""
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", value.strip().lower())
    return slug.strip("_") or "candidate"


if __name__ == "__main__":
    main()
