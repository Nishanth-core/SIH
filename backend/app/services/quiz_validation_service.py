def validate_questions(questions: list[dict], expected_count: int) -> None:
    if not isinstance(questions, list):
        raise ValueError("LLM response must be a list")
    if len(questions) != expected_count:
        raise ValueError(f"Expected {expected_count} questions, received {len(questions)}")

    for index, question in enumerate(questions, start=1):
        if not isinstance(question, dict):
            raise ValueError(f"Question {index} is invalid")

        question_text = question.get("question")
        if not isinstance(question_text, str) or not question_text.strip():
            raise ValueError(f"Question {index} has invalid text")

        options = question.get("options")
        if not isinstance(options, list) or len(options) != 4:
            raise ValueError(f"Question {index} must have exactly 4 options")
        if any(not isinstance(option, str) or not option.strip() for option in options):
            raise ValueError(f"Question {index} contains invalid options")

        correct_option = question.get("correct_option")
        if correct_option not in {0, 1, 2, 3}:
            raise ValueError(f"Question {index} has invalid correct_option")

        source_index = question.get("source_chunk_index")
        if not isinstance(source_index, int) or source_index < 0:
            raise ValueError(f"Question {index} has invalid source_chunk_index")

        explanation = question.get("explanation")
        if not isinstance(explanation, str) or not explanation.strip():
            raise ValueError(f"Question {index} is missing an explanation")
