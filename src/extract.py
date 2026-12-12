"""Stretch goal: pull order IDs (regex) and product names (spaCy rules)."""
import re

import spacy

PRODUCTS = ["laptop", "phone", "headphones", "blender", "router", "tv", "monitor",
            "keyboard", "camera", "smartwatch", "tablet", "printer"]
nlp = spacy.blank("en")  # no model download needed
nlp.add_pipe("entity_ruler").add_patterns(
    [{"label": "PRODUCT", "pattern": [{"LOWER": p}]} for p in PRODUCTS])
ORDER_ID = re.compile(
    r"(?:\border\s*(?:id|number|no\.?)?\s*[:#-]?\s*|#)([A-Z]{0,4}-?\d{4,12})\b", re.I)


def extract(text: str) -> dict:
    return {"order_ids": ORDER_ID.findall(text),
            "products": sorted({e.text.lower() for e in nlp(text).ents})}
