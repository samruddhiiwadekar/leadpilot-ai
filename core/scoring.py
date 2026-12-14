import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from core import db

ROOT = Path(__file__).resolve().parent.parent
MODEL_DIR = ROOT / "models"
MODEL_PATH = MODEL_DIR / "lead_model.pkl"
METRICS_PATH = MODEL_DIR / "metrics.json"
DATA_PATH = ROOT / "data" / "training_leads.csv"

CAT = ["source"]
NUM = ["budget", "company_size", "website_minutes", "emails_opened"]
FEATURES = CAT + NUM


def make_synthetic(n=1500, seed=42) -> pd.DataFrame:
    """Synthetic training data: engaged, high-budget, referred leads convert more."""
    rng = np.random.default_rng(seed)
    source = rng.choice(db.SOURCES, n)
    budget = rng.choice([5000, 10000, 25000, 50000, 100000, 250000], n)
    company_size = rng.choice([1, 5, 10, 50, 200], n)
    minutes = rng.uniform(0, 40, n).round(1)
    opened = rng.integers(0, 11, n)
    bonus = pd.Series(source).map({
        "Referral": 1.0, "Event": 0.5, "LinkedIn": 0.3, "Website": 0.2,
        "Google Ads": 0.0, "Instagram": -0.2, "Cold Call": -0.6}).values
    z = (-3.5 + 0.07 * minutes + 0.22 * opened
         + 0.8 * np.log10(budget / 5000) + 0.15 * np.log10(company_size) + bonus)
    p = 1 / (1 + np.exp(-z))
    converted = (rng.random(n) < p).astype(int)
    return pd.DataFrame({
        "source": source, "budget": budget, "company_size": company_size,
        "website_minutes": minutes, "emails_opened": opened, "converted": converted})


def build_pipeline(model) -> Pipeline:
    pre = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), CAT),
        ("num", StandardScaler(), NUM)])
    return Pipeline([("pre", pre), ("model", model)])


def train() -> dict:
    MODEL_DIR.mkdir(exist_ok=True)
    DATA_PATH.parent.mkdir(exist_ok=True)
    df = make_synthetic()
    df.to_csv(DATA_PATH, index=False)

    X, y = df[FEATURES], df["converted"]
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)

    candidates = {
        "Logistic Regression": LogisticRegression(max_iter=1000),
        "Random Forest": RandomForestClassifier(n_estimators=200, random_state=42),
    }
    accuracies, best_name, best_acc, best_pipe = {}, None, -1, None
    for name, model in candidates.items():
        pipe = build_pipeline(model).fit(X_tr, y_tr)
        acc = accuracy_score(y_te, pipe.predict(X_te))
        accuracies[name] = round(float(acc), 4)
        if acc > best_acc:
            best_name, best_acc, best_pipe = name, acc, pipe

    imp = permutation_importance(best_pipe, X_te, y_te, n_repeats=10, random_state=42)
    metrics = {
        "best_model": best_name,
        "accuracies": accuracies,
        "importance": dict(zip(FEATURES, [round(float(v), 4) for v in imp.importances_mean])),
        "confusion_matrix": confusion_matrix(y_te, best_pipe.predict(X_te)).tolist(),
        "train_rows": int(len(X_tr)),
        "test_rows": int(len(X_te)),
        "data_type": "synthetic",
    }
    joblib.dump(best_pipe, MODEL_PATH)
    METRICS_PATH.write_text(json.dumps(metrics, indent=2))
    return metrics


def load_metrics():
    return json.loads(METRICS_PATH.read_text()) if METRICS_PATH.exists() else None


def label_for(score: int) -> str:
    return "Hot" if score >= 70 else "Warm" if score >= 40 else "Cold"


def score_all() -> int:
    if not MODEL_PATH.exists():
        raise FileNotFoundError("Model not trained yet. Click 'Train model' first.")
    pipe = joblib.load(MODEL_PATH)
    df = db.get_leads()
    if df.empty:
        return 0
    proba = pipe.predict_proba(df[FEATURES])[:, 1]
    scores = (proba * 100).round().astype(int)
    with db.get_conn() as conn:
        for lead_id, s in zip(df["id"], scores):
            conn.execute("UPDATE leads SET score=?, label=? WHERE id=?",
                         (int(s), label_for(int(s)), int(lead_id)))
    return len(df)