from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.database import db
from app.exercises import get_exercise, get_topic, get_topics

router = APIRouter(prefix="/api")


class SqlRequest(BaseModel):
    sql: str


@router.get("/topics")
def list_topics():
    topics = get_topics()
    return [
        {
            "id": t.id,
            "title": t.title,
            "tier": t.tier,
            "description": t.description,
            "exercise_count": len(t.exercises),
        }
        for t in topics
    ]


@router.get("/topics/{topic_id}")
def topic_detail(topic_id: str):
    topic = get_topic(topic_id)
    if not topic:
        raise HTTPException(404, "Topic not found")
    return {
        "id": topic.id,
        "title": topic.title,
        "tier": topic.tier,
        "description": topic.description,
        "cheatsheet": topic.cheatsheet,
        "exercises": [
            {"id": e.id, "title": e.title, "difficulty": e.difficulty}
            for e in topic.exercises
        ],
    }


@router.get("/exercises/{topic_id}/{exercise_id}")
def exercise_detail(topic_id: str, exercise_id: str):
    ex = get_exercise(topic_id, exercise_id)
    if not ex:
        raise HTTPException(404, "Exercise not found")
    return {
        "id": ex.id,
        "title": ex.title,
        "description": ex.description,
        "difficulty": ex.difficulty,
        "expected_output_hint": ex.expected_output_hint,
        "hints": ex.hints,
        "hint_count": len(ex.hints),
    }


@router.post("/execute")
def execute_sql(req: SqlRequest):
    if not req.sql.strip():
        raise HTTPException(400, "Empty SQL")
    return db.execute(req.sql)


@router.post("/validate/{topic_id}/{exercise_id}")
def validate_answer(topic_id: str, exercise_id: str, req: SqlRequest):
    ex = get_exercise(topic_id, exercise_id)
    if not ex:
        raise HTTPException(404, "Exercise not found")
    if not req.sql.strip():
        raise HTTPException(400, "Empty SQL")
    return db.execute_for_validation(
        user_sql=req.sql,
        solution_sql=ex.solution,
        mode=ex.validation.mode,
        verify_query=ex.validation.verify_query,
    )


@router.get("/solution/{topic_id}/{exercise_id}")
def reveal_solution(topic_id: str, exercise_id: str):
    ex = get_exercise(topic_id, exercise_id)
    if not ex:
        raise HTTPException(404, "Exercise not found")
    return {"solution": ex.solution}


@router.post("/reset")
def reset_database():
    db.reset()
    return {"status": "ok"}


@router.get("/schema")
def get_schema():
    return db.get_schema()
