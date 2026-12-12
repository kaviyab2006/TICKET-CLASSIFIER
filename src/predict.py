import pickle
from pathlib import Path

from .extract import extract
from .urgency import urgency

MODEL_PATH = Path(__file__).resolve().parents[1] / "models" / "model.pkl"
THRESHOLD = 0.5  # below this, send to a human


def load_model():
    with MODEL_PATH.open("rb") as f:
        return pickle.load(f)  # only load a model you trained yourself


def analyse(text: str, model) -> dict:
    probs = dict(zip(model.classes_, model.predict_proba([text])[0]))
    best = max(probs, key=probs.get)
    # No known words means the model has nothing to go on.
    known = model[0].transform([text]).nnz > 0
    level, hits = urgency(text)
    return {"category": best, "confidence": float(probs[best]) if known else 0.0,
            "needs_review": not known or probs[best] < THRESHOLD,
            "probabilities": probs, "urgency": level, "keywords": hits,
            **extract(text)}
