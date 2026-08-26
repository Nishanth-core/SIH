from app.models.course import Course
from app.services.embedding_service import EmbeddingService


def build_course_text(course: Course) -> str:
    return (
        f"Course title: {course.title}\n\n"
        f"Description:\n{course.description or ''}\n\n"
        f"Provider:\n{course.provider.value if getattr(course.provider, 'value', None) is not None else str(course.provider or '')}\n\n"
        f"Course type:\n{course.course_type.value if getattr(course.course_type, 'value', None) is not None else str(course.course_type or 'course')}\n\n"
        f"Difficulty:\n{course.level.value if getattr(course.level, 'value', None) is not None else str(course.level or 'beginner')}\n\n"
        f"Department:\n{course.department or 'General'}\n\n"
        f"Language:\n{course.language}"
    ).strip()


async def generate_course_embedding(course: Course) -> list[float]:
    service = EmbeddingService()
    text = build_course_text(course)
    embeddings = service.embed_documents([text])
    return embeddings[0]
