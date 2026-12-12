"""Download data, compare two models, evaluate, and save the best one."""
import argparse
import json
import pickle
import urllib.request
from pathlib import Path

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, classification_report,
                             confusion_matrix, f1_score)
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import make_pipeline

from src.preprocess import clean

URL = ("https://raw.githubusercontent.com/bitext/customer-support-llm-chatbot-training-dataset/"
       "main/data/Bitext_Sample_Customer_Support_Training_Dataset_27K_responses-v11.csv")
TEAMS = {"INVOICE": "Billing & Payments", "PAYMENT": "Billing & Payments",
         "REFUND": "Billing & Payments", "CANCEL": "Billing & Payments",
         "ACCOUNT": "Account Access", "ORDER": "Orders & Delivery",
         "SHIPPING": "Orders & Delivery", "DELIVERY": "Orders & Delivery",
         "CONTACT": "General & Feedback", "FEEDBACK": "General & Feedback",
         "SUBSCRIPTION": "General & Feedback"}


def load(args):
    path = Path(args.data)
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        urllib.request.urlretrieve(URL, path)
    df = pd.read_csv(path)
    labels = df[args.label_col]
    if args.label_col == "category":
        labels = labels.replace(TEAMS)
    df = pd.DataFrame({"text": df[args.text_col], "label": labels}).dropna()
    # Remove duplicates AFTER cleaning so the same text cannot be in train and test.
    return df[~df.text.map(clean).duplicated()]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/bitext.csv")
    ap.add_argument("--text-col", default="instruction")
    ap.add_argument("--label-col", default="category")
    args = ap.parse_args()
    df = load(args)
    X_tr, X_te, y_tr, y_te = train_test_split(
        df.text, df.label, test_size=0.2, stratify=df.label, random_state=42)

    def build(clf):
        return make_pipeline(TfidfVectorizer(preprocessor=clean, ngram_range=(1, 2),
                                             min_df=2, sublinear_tf=True), clf)

    models = {"Logistic Regression": build(LogisticRegression(
        max_iter=1000, C=5, class_weight="balanced")),
        "Naive Bayes": build(MultinomialNB(alpha=0.1))}
    cv = {n: cross_val_score(m, X_tr, y_tr, cv=5, scoring="f1_macro").mean()
          for n, m in models.items()}
    best = max(cv, key=cv.get)  # chosen on training data only
    model = models[best].fit(X_tr, y_tr)
    pred = model.predict(X_te)
    result = {"rows_after_dedup": len(df), "train": len(X_tr), "test": len(X_te),
              "cv_macro_f1": cv, "chosen": best,
              "test_accuracy": accuracy_score(y_te, pred),
              "test_macro_f1": f1_score(y_te, pred, average="macro")}
    report = classification_report(y_te, pred, digits=3)
    if args.data == "data/bitext.csv":
        ch = pd.read_csv("tests/challenge_tickets.csv")
        cp = model.predict(ch.text)
        result["challenge_accuracy"] = accuracy_score(ch.category, cp)
        result["challenge_macro_f1"] = f1_score(ch.category, cp, average="macro")
        ch.assign(predicted=cp)[cp != ch.category].to_csv(
            "reports/challenge_errors.csv", index=False)
    Path("reports").mkdir(exist_ok=True)
    Path("models").mkdir(exist_ok=True)
    Path("reports/metrics.json").write_text(json.dumps(result, indent=2))
    Path("reports/classification_report.txt").write_text(report)
    pd.DataFrame(confusion_matrix(y_te, pred, labels=model.classes_),
                 index=model.classes_, columns=model.classes_
                 ).to_csv("reports/confusion_matrix.csv")
    with open("models/model.pkl", "wb") as f:
        pickle.dump(model, f)
    print(json.dumps(result, indent=2), report, sep="\n")


if __name__ == "__main__":
    main()
