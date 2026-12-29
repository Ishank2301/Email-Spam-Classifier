"""Train a compact, reproducible browser and Streamlit model from UCI SMS."""
import json
import sys
from pathlib import Path
from zipfile import ZipFile
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report, f1_score
from sklearn.model_selection import train_test_split

with ZipFile(sys.argv[1]) as archive:
    data = archive.read("SMSSpamCollection").decode("utf-8")
rows = {}
for line in data.splitlines():
    label, text = line.split("\t", 1)
    rows[text.strip().lower()] = int(label == "spam")
train, test, y, truth = train_test_split(list(rows), list(rows.values()), test_size=0.2,
                                         stratify=list(rows.values()), random_state=42)
features = TfidfVectorizer(token_pattern=r"[a-z]{2,}", min_df=5)
classifier = LogisticRegression(C=4, class_weight="balanced", max_iter=500)
classifier.fit(features.fit_transform(train), y)
predicted = classifier.predict(features.transform(test))
print(classification_report(truth, predicted))
assert f1_score(truth, predicted) > .80
result = {"bias": float(classifier.intercept_[0]), "terms": {
    word: [float(features.idf_[j]), float(classifier.coef_[0, j])]
    for word, j in features.vocabulary_.items()
}}
Path("web/model.json").write_text(json.dumps(result, sort_keys=True), encoding="utf-8")
