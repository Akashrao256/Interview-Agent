"""Gemini-powered evaluation utilities for the interview agent.

This module owns model initialization, prompt rendering, JSON parsing, and
conversion of model responses into the project's Pydantic data models.
It intentionally does not contain CLI, transcript, or workflow code.
"""

from __future__ import annotations

import json
from typing import Any

from langchain_google_genai import ChatGoogleGenerativeAI

from config import GOOGLE_API_KEY, MODEL
from prompts import (
    ANSWER_EVALUATION_PROMPT,
    FINAL_SUMMARY_PROMPT,
    QUESTION_GENERATION_PROMPT,
)
from session import (
    AnswerEvaluation,
    CandidateAnswer,
    InterviewQuestion,
    InterviewSession,
)


class GeminiEvaluationError(ValueError):
    """Raised when Gemini returns output that cannot be parsed or validated."""


class InterviewEvaluator:
    """Service for generating and evaluating interview content with Gemini."""

    def __init__(self) -> None:
        """Initialize the Gemini chat model from application configuration."""
        self.llm = ChatGoogleGenerativeAI(
            model=MODEL,
            google_api_key=GOOGLE_API_KEY,
            temperature=0,
        )

    def generate_questions(self, role: str) -> list[InterviewQuestion]:
        """Generate exactly five role-specific interview questions.

        Args:
            role: The role being interviewed for.

        Returns:
            A list of generated interview questions.

        Raises:
            GeminiEvaluationError: If Gemini returns invalid JSON or an invalid
                question payload.
        """
        prompt = self._render_prompt(QUESTION_GENERATION_PROMPT, role=role)
        data = self._invoke_json(prompt)

        questions = data.get("questions")
        if not isinstance(questions, list):
            raise GeminiEvaluationError(
                "Question generation response must contain a 'questions' list."
            )

        try:
            parsed_questions = [
                InterviewQuestion(**question) for question in questions
            ]
        except Exception as exc:
            raise GeminiEvaluationError(
                "Failed to validate generated interview questions."
            ) from exc

        if len(parsed_questions) != 5:
            raise GeminiEvaluationError(
                "Gemini must return exactly 5 interview questions."
            )

        return parsed_questions

    def evaluate_answer(
        self,
        role: str,
        question: InterviewQuestion,
        answer: CandidateAnswer,
    ) -> AnswerEvaluation:
        """Evaluate one candidate answer for one interview question.

        Args:
            role: The role being interviewed for.
            question: The interview question being answered.
            answer: The candidate's answer to the question.

        Returns:
            A structured answer evaluation.

        Raises:
            GeminiEvaluationError: If Gemini returns invalid JSON or an invalid
                evaluation payload.
        """
        prompt = self._render_prompt(
            ANSWER_EVALUATION_PROMPT,
            role=role,
            question_id=str(question.id),
            question=question.question,
            answer=answer.answer,
        )
        data = self._invoke_json(prompt)
        data["question_id"] = question.id

        try:
            return AnswerEvaluation(**data)
        except Exception as exc:
            raise GeminiEvaluationError(
                f"Failed to validate evaluation for question {question.id}."
            ) from exc

    def generate_final_summary(self, session: InterviewSession) -> dict[str, Any]:
        """Generate a final JSON summary for a completed interview session.

        Args:
            session: The interview session to summarize.

        Returns:
            A dictionary containing the final summary fields.

        Raises:
            GeminiEvaluationError: If Gemini returns invalid JSON or omits
                required summary fields.
        """
        interview_data = self._to_jsonable(session)
        prompt = self._render_prompt(
            FINAL_SUMMARY_PROMPT,
            candidate_name=session.candidate_name,
            role=session.role,
            interview_data=json.dumps(interview_data, indent=2),
        )
        data = self._invoke_json(prompt)

        required_fields = {
            "overall_score",
            "strengths",
            "improvement_areas",
            "recommendation",
        }
        missing_fields = required_fields - data.keys()
        if missing_fields:
            missing = ", ".join(sorted(missing_fields))
            raise GeminiEvaluationError(
                f"Final summary response is missing required fields: {missing}."
            )

        return data

    def _invoke_json(self, prompt: str) -> dict[str, Any]:
        """Invoke Gemini and parse the response content as a JSON object."""
        response = self.llm.invoke(prompt)
        content = self._extract_response_text(response)
        data = self._parse_json_object(content)

        if not isinstance(data, dict):
            raise GeminiEvaluationError("Gemini response must be a JSON object.")

        return data

    @staticmethod
    def _extract_response_text(response: Any) -> str:
        """Extract text content from a LangChain chat response."""
        content = getattr(response, "content", response)

        if isinstance(content, str):
            return content

        if isinstance(content, list):
            text_parts: list[str] = []
            for item in content:
                if isinstance(item, str):
                    text_parts.append(item)
                elif isinstance(item, dict) and isinstance(item.get("text"), str):
                    text_parts.append(item["text"])
            if text_parts:
                return "\n".join(text_parts)

        raise GeminiEvaluationError("Gemini response did not contain text content.")

    @staticmethod
    def _parse_json_object(content: str) -> dict[str, Any]:
        """Parse a JSON object from model output without using unsafe eval."""
        cleaned = content.strip()

        if cleaned.startswith("```"):
            cleaned = cleaned.removeprefix("```json").removeprefix("```").strip()
            cleaned = cleaned.removesuffix("```").strip()

        try:
            parsed = json.loads(cleaned)
        except json.JSONDecodeError as exc:
            raise GeminiEvaluationError(
                "Failed to parse Gemini response as valid JSON."
            ) from exc

        if not isinstance(parsed, dict):
            raise GeminiEvaluationError("Parsed Gemini response is not a JSON object.")

        return parsed

    @staticmethod
    def _render_prompt(template: str, **values: str) -> str:
        """Replace known placeholders without touching literal JSON braces."""
        rendered = template
        for key, value in values.items():
            rendered = rendered.replace("{" + key + "}", value)
        return rendered

    @staticmethod
    def _to_jsonable(model: InterviewSession) -> dict[str, Any]:
        """Convert a Pydantic model into a JSON-serializable dictionary."""
        if hasattr(model, "model_dump"):
            return model.model_dump(mode="json")

        return model.dict()
