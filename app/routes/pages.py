from fastapi import APIRouter, HTTPException, Request
from fastapi.templating import Jinja2Templates
from pathlib import Path

from app.exercises import get_exercise, get_topic, get_topics

templates = Jinja2Templates(directory=Path(__file__).resolve().parent.parent / "templates")

router = APIRouter()


@router.get("/")
def index(request: Request):
    topics = get_topics()
    tiers = {
        1: {"name": "Core Essentials", "topics": []},
        2: {"name": "Full Coverage", "topics": []},
        3: {"name": "Interview Prep", "topics": []},
    }
    for t in topics:
        tiers[t.tier]["topics"].append(t)
    return templates.TemplateResponse(request, "index.html", {"tiers": tiers})


@router.get("/topic/{topic_id}")
def topic_page(request: Request, topic_id: str):
    topic = get_topic(topic_id)
    if not topic:
        raise HTTPException(404)
    return templates.TemplateResponse(request, "topic.html", {"topic": topic})


@router.get("/exercise/{topic_id}/{exercise_id}")
def exercise_page(request: Request, topic_id: str, exercise_id: str):
    topic = get_topic(topic_id)
    ex = get_exercise(topic_id, exercise_id)
    if not topic or not ex:
        raise HTTPException(404)
    idx = next(i for i, e in enumerate(topic.exercises) if e.id == exercise_id)
    prev_ex = topic.exercises[idx - 1] if idx > 0 else None
    next_ex = topic.exercises[idx + 1] if idx < len(topic.exercises) - 1 else None
    return templates.TemplateResponse(request, "exercise.html", {
        "topic": topic,
        "exercise": ex,
        "prev_ex": prev_ex,
        "next_ex": next_ex,
    })


@router.get("/sandbox")
def sandbox_page(request: Request):
    return templates.TemplateResponse(request, "sandbox.html")
