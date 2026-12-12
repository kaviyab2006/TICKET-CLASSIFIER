"""Text cleaning shared by training and inference."""
import re


def clean(text: str) -> str:
    text = re.sub(r"\{\{.*?\}\}", " ", str(text).lower())  # dataset placeholders
    text = re.sub(r"\S+@\S+|https?://\S+|\d+", " ", text)
    return " ".join(re.sub(r"[^a-z' ]", " ", text).split())
