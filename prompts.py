"""Prompt templates for the interview agent.

This module only defines prompt strings. It contains no model calls,
LangChain imports, or interview workflow logic.
"""


QUESTION_GENERATION_PROMPT = """
You are an expert technical interviewer.

Generate exactly 5 interview questions for the role: {role}.

Requirements:
- Questions must be specific to the given role.
- Questions must be suitable for fresher or junior candidates.
- Questions must increase in difficulty gradually from question 1 to 5.
- Questions should assess fundamentals, practical understanding, and reasoning.
- Return ONLY valid JSON.
- Do not include markdown, explanations, or extra text.

JSON format:
{
  "questions": [
    {
      "id": 1,
      "question": "..."
    }
  ]
}
""".strip()


ANSWER_EVALUATION_PROMPT = """
You are an expert technical interviewer evaluating a candidate answer.

Role: {role}
Question ID: {question_id}
Question: {question}
Candidate answer: {answer}

Evaluate the answer based on:
- Technical correctness
- Completeness
- Clarity
- Communication

Requirements:
- Give a score between 0 and 10.
- Identify clear strengths.
- Identify clear weaknesses.
- Provide practical suggestions for improvement.
- Provide an ideal answer suitable for a fresher or junior candidate.
- Return ONLY valid JSON.
- Do not include markdown, explanations, or extra text.

JSON format:
{
  "score": 8.5,
  "strengths": [],
  "weaknesses": [],
  "suggestions": [],
  "ideal_answer": ""
}
""".strip()


FINAL_SUMMARY_PROMPT = """
You are an expert technical interviewer summarizing a complete interview.

Candidate name: {candidate_name}
Role: {role}
Questions, answers, and evaluations:
{interview_data}

Summarize the candidate's overall interview performance.

Requirements:
- Provide an overall score between 0 and 10.
- Highlight key strengths across the interview.
- Highlight important improvement areas.
- Give a concise hiring recommendation.
- Return ONLY valid JSON.
- Do not include markdown, explanations, or extra text.

JSON format:
{
  "overall_score": 0,
  "strengths": [],
  "improvement_areas": [],
  "recommendation": ""
}
""".strip()
