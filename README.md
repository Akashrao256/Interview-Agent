# Interview Agent

Submission for the Rooman Technologies Junior AI Research Associate 24-Hour AI
Agent Challenge.

Interview Agent is a Python CLI application that generates role-specific
interview questions, accepts candidate answers, evaluates each answer using
Google Gemini, provides per-question feedback, generates a final interview
summary, and saves the completed interview transcript as JSON.

## Features

- Generates exactly five role-specific interview questions.
- Supports fresher and junior-level interviews.
- Evaluates candidate answers using Google Gemini.
- Provides score, strengths, weaknesses, suggestions, and an ideal answer.
- Generates an overall interview score and recommendation.
- Saves the completed interview session as a formatted JSON transcript.
- Uses a modular structure for configuration, prompts, models, evaluation,
  orchestration, and CLI code.

## Project Structure

```text
interview-agent/
|-- .env.example
|-- .gitignore
|-- README.md
|-- agent.py
|-- config.py
|-- evaluator.py
|-- main.py
|-- prompts.py
|-- requirements.txt
|-- session.py
|-- scripts/
|   `-- test_gemini.py
`-- transcripts/
    `-- sample_interview.json
```

## Tech Stack

- Python
- Google Gemini API
- LangChain Google GenAI
- Pydantic
- python-dotenv

## Setup

1. Clone repository

```bash
git clone <repository-url>
cd interview-agent
```

2. Create virtual environment

```bash
python -m venv venv
```

On Windows:

```bash
venv\Scripts\activate
```

On macOS/Linux:

```bash
source venv/bin/activate
```

3. Install requirements

```bash
pip install -r requirements.txt
```

4. Create `.env`

```env
GOOGLE_API_KEY=your_api_key_here
MODEL=gemini-2.5-flash
```

5. Run

```bash
python main.py
```

## Example Workflow

```text
Candidate enters name
|
v
Candidate enters role
|
v
Agent generates five questions
|
v
Candidate answers each question
|
v
Gemini evaluates every answer
|
v
Final summary generated
|
v
Transcript saved
```

## Sample Output

After each answer, the CLI displays:

- Score
- Strengths
- Weaknesses
- Suggestions

After all questions are answered, the CLI displays the final overall score and
recommendation. A formatted transcript JSON file is then generated inside the
`transcripts/` directory.

## Architecture

`config.py`

Loads environment variables, validates the Gemini API key, stores model
configuration, and creates required runtime directories.

`session.py`

Defines the Pydantic data models for interview questions, candidate answers,
answer evaluations, and complete interview sessions.

`prompts.py`

Stores prompt templates for question generation, answer evaluation, and final
summary generation.

`evaluator.py`

Handles all Gemini interaction through LangChain Google GenAI, renders prompts,
parses structured JSON responses, and converts model outputs into Pydantic
models.

`agent.py`

Coordinates the interview flow at the business-logic level. It starts sessions,
submits answers for evaluation, stores results, and finalizes sessions.

`main.py`

Provides the command-line interface. It collects user input, displays feedback,
finalizes the interview, and saves the transcript JSON file.

## Design Decisions

- Pydantic was used to keep session data structured, typed, and easy to
  serialize.
- Prompt templates are separated from evaluation logic so they can be reviewed
  and improved independently.
- `InterviewAgent` handles orchestration so the interview workflow stays
  separate from the CLI and Gemini API details.
- `InterviewEvaluator` handles all Gemini interaction so model calls, JSON
  parsing, and validation are centralized.
- A CLI was chosen instead of a web UI to keep the challenge implementation
  focused, reviewable, and simple to run locally.

## Trade-offs

- The project uses a CLI instead of a frontend for simplicity.
- It depends on the Gemini API, so an internet connection and valid API key are
  required.
- Questions and answers are evaluated sequentially, which keeps the
  implementation easy to understand.
- JSON responses reduce parsing issues, but model output can still require
  validation and error handling.

## Future Improvements

- Streamlit or React UI
- Voice interviews
- Resume-aware interview questions
- Database persistence
- Adaptive follow-up questions
- Export reports as PDF

## License

MIT License
