from fastapi import APIRouter, Depends, HTTPException, WebSocket, WebSocketDisconnect
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import SessionLocal, get_db
from app.core.dependencies import get_current_user
from app.core.security import decode_token
from app.models.interview import Interview
from app.models.user import User
from app.schemas.interview import InterviewAnswerRequest, InterviewPublic, StartInterviewRequest
from app.services import interview_service as svc

router = APIRouter(tags=["interviews"])


def _public(i: Interview) -> InterviewPublic:
    return InterviewPublic(
        id=i.id,
        interview_id=i.id,
        topic=i.topic,
        difficulty=i.difficulty,
        interview_type=i.interview_type,
        duration_minutes=i.duration_minutes,
        status=i.status,
        current_question=i.current_question,
        questions=list(i.questions or []),
        answers=list(i.answers or []),
        overall_score=i.overall_score,
        strengths=list(i.strengths or []),
        improvements=list(i.improvements or []),
        summary=i.summary,
    )


@router.post("/interviews")
@router.post("/interview/start")
async def start(
    payload: StartInterviewRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    interview = await svc.start_interview(
        db, user, payload.topic, payload.difficulty, payload.type, payload.duration_minutes
    )
    body = _public(interview)
    return {"interview_id": interview.id, **body.model_dump()}


@router.get("/interviews/{interview_id}", response_model=InterviewPublic)
async def get_one(
    interview_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    interview = await db.scalar(select(Interview).where(Interview.id == interview_id, Interview.user_id == user.id))
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    return _public(interview)


@router.post("/interviews/{interview_id}/answer")
async def answer(
    interview_id: str,
    payload: InterviewAnswerRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    interview = await db.scalar(select(Interview).where(Interview.id == interview_id, Interview.user_id == user.id))
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    return await svc.record_answer(db, interview, payload.answer, payload.skipped)


@router.post("/interviews/{interview_id}/complete")
@router.post("/interview/end/interview/{interview_id}")
async def complete(
    interview_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    interview = await db.scalar(select(Interview).where(Interview.id == interview_id, Interview.user_id == user.id))
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    interview = await svc.complete_interview(db, interview)
    return _public(interview)


@router.get("/history")
async def history(user: User = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    rows = await svc.history_for(db, user)
    return [_public(i).model_dump() for i in rows]


@router.get("/report/{interview_id}")
async def report(
    interview_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    interview = await db.scalar(select(Interview).where(Interview.id == interview_id, Interview.user_id == user.id))
    if not interview:
        raise HTTPException(status_code=404, detail="Interview not found")
    answers = interview.answers or []
    n = max(len([a for a in answers if not a.get("skipped")]), 1)
    avg10 = round(sum(float(a.get("score", 0)) for a in answers if not a.get("skipped")) / n, 1)
    return {
        "id": interview.id,
        "topic": interview.topic,
        "score": avg10,
        "maxScore": 10,
        "level": interview.difficulty,
        "questions": len(interview.questions or []),
        "strengths": interview.strengths,
        "gaps": interview.improvements,
        "aiSuggestion": interview.summary,
        "questions_detail": [
            {"q": a.get("question"), "score": a.get("score"), "feedback": a.get("feedback")} for a in answers
        ],
        "overall_score": interview.overall_score,
        "status": interview.status,
    }


@router.websocket("/ws/interview/{interview_id}")
async def interview_ws(websocket: WebSocket, interview_id: str):
    await websocket.accept()
    token = websocket.query_params.get("token")
    if not token:
        auth = websocket.headers.get("authorization") or ""
        if auth.lower().startswith("bearer "):
            token = auth.split(" ", 1)[1]
    user_id = decode_token(token or "")
    if not user_id:
        await websocket.close(code=4401)
        return

    async with SessionLocal() as db:
        interview = await db.scalar(
            select(Interview).where(Interview.id == interview_id, Interview.user_id == user_id)
        )
        if not interview:
            await websocket.close(code=4404)
            return
        qs = interview.questions or []
        if interview.current_question < len(qs):
            await websocket.send_json(
                {
                    "type": "question",
                    "index": interview.current_question,
                    "question": qs[interview.current_question],
                    "timeout_seconds": 45,
                }
            )
        try:
            while True:
                data = await websocket.receive_json()
                kind = data.get("type")
                skipped = kind == "skip" or not str(data.get("text") or data.get("answer") or "").strip()
                text = data.get("text") or data.get("answer")
                if kind == "end":
                    interview = await svc.complete_interview(db, interview)
                    await websocket.send_json({"type": "ended", "report": _public(interview).model_dump()})
                    break
                result = await svc.record_answer(db, interview, text, skipped)
                await websocket.send_json({"type": "evaluation", **result})
                interview = await db.scalar(select(Interview).where(Interview.id == interview_id))
                if not interview or interview.status != "active":
                    await websocket.send_json({"type": "ended", "reason": interview.status if interview else "missing"})
                    break
                qs = interview.questions or []
                if interview.current_question < len(qs):
                    await websocket.send_json(
                        {
                            "type": "question",
                            "index": interview.current_question,
                            "question": qs[interview.current_question],
                            "timeout_seconds": 45,
                        }
                    )
                else:
                    await websocket.send_json({"type": "ended", "report": _public(interview).model_dump()})
                    break
        except WebSocketDisconnect:
            return
