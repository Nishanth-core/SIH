import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services.chunking_service import chunk_text
from app.services.document_extractor import extract_text
from app.services.quiz_validation_service import validate_questions


def main():
    sample_file = Path("test_material.txt")
    sample_file.write_text(
        """
        Sampling is the process of selecting a subset of units from a population.

        Simple random sampling gives every unit in the population an equal chance of selection.

        Stratified sampling divides a population into groups called strata before sampling.
        """.strip(),
        encoding="utf-8",
    )

    text = extract_text(str(sample_file), "txt")
    print(f"Extracted characters: {len(text)}")

    chunks = chunk_text(text)
    print(f"Generated chunks: {len(chunks)}")

    for index, chunk in enumerate(chunks, start=1):
        print(f"\n--- Chunk {index} ---\n")
        print(chunk)

    sample_questions = [
        {
            "question": "What does simple random sampling provide?",
            "options": [
                "Equal selection probability",
                "No selection probability",
                "Only expert selection",
                "Only geographic selection",
            ],
            "correct_option": 0,
            "explanation": "Simple random sampling gives each unit an equal chance of selection.",
        }
    ]

    validate_questions(sample_questions, 1)
    print("\nValidation: PASS")

    sample_file.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
