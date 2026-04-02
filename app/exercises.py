from pathlib import Path

import yaml
from pydantic import BaseModel


class Validation(BaseModel):
    mode: str = "unordered"  # unordered | ordered | exact | dml
    verify_query: str | None = None


class Exercise(BaseModel):
    id: str
    title: str
    description: str
    difficulty: int = 1
    expected_output_hint: str | None = None
    hints: list[str] = []
    solution: str
    validation: Validation = Validation()


class Topic(BaseModel):
    id: str
    title: str
    tier: int  # 1=core, 2=full, 3=interview
    description: str
    cheatsheet: str
    exercises: list[Exercise]


# Global store
_topics: dict[str, Topic] = {}


def load_exercises(exercises_dir: Path):
    _topics.clear()
    for path in sorted(exercises_dir.glob("*.yaml")):
        with open(path) as f:
            data = yaml.safe_load(f)
        # Parse validation dicts into Validation objects
        for ex in data.get("exercises", []):
            if isinstance(ex.get("validation"), dict):
                ex["validation"] = Validation(**ex["validation"])
        topic = Topic(**data)
        _topics[topic.id] = topic


def get_topics() -> list[Topic]:
    return list(_topics.values())


def get_topic(topic_id: str) -> Topic | None:
    return _topics.get(topic_id)


def get_exercise(topic_id: str, exercise_id: str) -> Exercise | None:
    topic = _topics.get(topic_id)
    if not topic:
        return None
    for ex in topic.exercises:
        if ex.id == exercise_id:
            return ex
    return None
