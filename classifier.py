"""Evaluate the exported TF-IDF logistic model without loading pickle files."""
import json
import math
import re
from collections import Counter
from pathlib import Path

MODEL = json.loads(Path(__file__).with_name("web").joinpath("model.json").read_text())


def score(text):
    counts = Counter(re.findall("[a-z]{2,}", text.lower()))
    terms = MODEL["terms"]
    values = {k: count * terms[k][0] for k, count in counts.items() if k in terms}
    norm = math.sqrt(sum(v * v for v in values.values()))
    if not norm:
        return None
    z = MODEL["bias"] + sum(v * terms[k][1] for k, v in values.items()) / norm
    return 1 / (1 + math.exp(-z))
