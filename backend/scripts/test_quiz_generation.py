import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services.quiz_generation_service import QuizGenerationService
from app.services.quiz_validation_service import validate_questions


def main():
    context = """
    Sampling is the process of selecting a subset of units from a population.

    Simple random sampling gives every unit in the population an equal chance of selection.

    Stratified sampling divides a population into groups called strata before sampling.
    """

    service = QuizGenerationService()
    questions = service.generate_mcqs(
        context=context,
        question_count=3,
        difficulty="medium",
    )

    validate_questions(questions, 3)
    print(f"Generated {len(questions)} questions.")

    for index, question in enumerate(questions, start=1):
        print(f"\nQuestion {index}:")
        print(question["question"])
        for option_index, option in enumerate(question["options"]):
            print(f"{option_index}: {option}")
        print("Correct:", question["correct_option"])
        print("Explanation:", question["explanation"])


if __name__ == "__main__":
    main()
