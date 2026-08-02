import re
from datetime import UTC, datetime


def to_snake_case(text: str) -> str:
    text = text.replace("-", " ")
    text = re.sub(r"([A-Z]+)", r" \1", text)
    text = re.sub(r"([A-Z][a-z]+)", r" \1", text)
    text = re.sub(r"([0-9]+)", r" \1", text)
    text = re.sub(r"([A-Z]+)\s+([0-9]+)", r"\1\2", text)
    text = "_".join(text.split())
    return text.lower()


def utcnow() -> datetime:
    return datetime.now(tz=UTC)
