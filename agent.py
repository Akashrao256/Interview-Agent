"""Interview agent orchestration layer.

This module coordinates session creation, answer submission, and finalization.
It does not contain CLI logic, transcript persistence, file I/O, or direct
Gemini prompt handling.
"""

from evaluator import InterviewEvaluator
from session import (
    AnswerEvaluation,
    CandidateAnswer,
    InterviewQuestion,
    InterviewSession,
)


class InterviewAgent:
    """Coordinates interview sessions using the configured evaluator."""

    def __init__(self) -> None:
        """Initialize the interview agent with its evaluator dependency."""
        self.evaluator = InterviewEvaluator()

    def start_session(self, candidate_name: str, role: str) -> InterviewSession:
        """Create a new interview session with generated questions.

        Args:
            candidate_name: Name of the candidate being interviewed.
            role: Role the candidate is interviewing for.

        Returns:
            A new interview session populated with generated questions.
        """
        questions = self.evaluator.generate_questions(role)

        return InterviewSession(
            candidate_name=candidate_name,
            role=role,
            questions=questions,
        )

    def submit_answer(
        self,
        session: InterviewSession,
        question: InterviewQuestion,
        answer_text: str,
    ) -> AnswerEvaluation:
        """Submit and evaluate a candidate answer for a session question.

        Args:
            session: The active interview session.
            question: The question being answered.
            answer_text: The candidate's answer text.

        Returns:
            The structured evaluation for the submitted answer.
        """
        answer = CandidateAnswer(
            question_id=question.id,
            answer=answer_text,
        )
        evaluation = self.evaluator.evaluate_answer(
            role=session.role,
            question=question,
            answer=answer,
        )

        session.answers.append(answer)
        session.evaluations.append(evaluation)

        return evaluation

    def finalize_session(self, session: InterviewSession) -> InterviewSession:
        """Generate a final summary and update the interview session.

        Args:
            session: The interview session to finalize.

        Returns:
            The same session updated with final summary fields.
        """
        summary = self.evaluator.generate_final_summary(session)

        session.overall_score = float(summary["overall_score"])
        session.recommendation = str(summary["recommendation"])

        return session
