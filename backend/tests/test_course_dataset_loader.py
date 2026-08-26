from pathlib import Path

from app.services.seed import load_course_rows_from_csv


def test_load_course_rows_from_csv_normalizes_real_dataset_columns(tmp_path: Path):
    csv_path = tmp_path / "dataset.csv"
    csv_path.write_text(
        "course_id,title,description,domain,course_url\n"
        "101,Sample Course,Example description,Statistical,https://example.com/course/101\n",
        encoding="utf-8-sig",
    )

    rows = load_course_rows_from_csv(csv_path)

    assert len(rows) == 1
    assert rows[0]["external_id"] == "101"
    assert rows[0]["title"] == "Sample Course"
    assert rows[0]["description"] == "Example description"
    assert rows[0]["department"] == "Statistical"
    assert rows[0]["url"] == "https://example.com/course/101"
