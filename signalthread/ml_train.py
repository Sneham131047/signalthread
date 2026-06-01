from __future__ import annotations

import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.metrics import f1_score, silhouette_score
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

from shared.config import MODELS_DIR
from shared.storage import save_metrics

try:
    from sentence_transformers import SentenceTransformer
    import hdbscan

    HAS_EMBEDDINGS = True
except ImportError:
    HAS_EMBEDDINGS = False
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.cluster import KMeans


def embed_texts(texts: list[str]) -> np.ndarray:
    if HAS_EMBEDDINGS:
        model = SentenceTransformer("all-MiniLM-L6-v2")
        return model.encode(texts, show_progress_bar=False)
    vectorizer = TfidfVectorizer(max_features=512, ngram_range=(1, 2))
    dense = vectorizer.fit_transform(texts).toarray()
    return np.asarray(dense, dtype=np.float32)


def cluster_topics(embeddings: np.ndarray) -> np.ndarray:
    if HAS_EMBEDDINGS and len(embeddings) > 10:
        clusterer = hdbscan.HDBSCAN(min_cluster_size=5, metric="euclidean")
        return clusterer.fit_predict(embeddings)
    n_clusters = min(8, max(2, len(embeddings) // 20))
    km = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
    return km.fit_predict(embeddings)


def train_risk_classifier(df: pd.DataFrame, embeddings: np.ndarray) -> dict:
    le = LabelEncoder()
    y = le.fit_transform(df["risk_label"])
    engagement = df[["likes", "reposts", "engagement"]].values
    X = np.hstack([embeddings, engagement])

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y,
    )
    clf = LGBMClassifier(n_estimators=200, learning_rate=0.05, random_state=42)
    clf.fit(X_train, y_train)
    pred = clf.predict(X_test)
    macro_f1 = float(f1_score(y_test, pred, average="macro"))

    out_dir = MODELS_DIR / "signalthread"
    out_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(clf, out_dir / "risk_classifier.joblib")
    joblib.dump(le, out_dir / "label_encoder.joblib")
    return {"macro_f1": macro_f1}


def train_all(df: pd.DataFrame) -> dict:
    texts = df["text"].tolist()
    embeddings = embed_texts(texts)
    clusters = cluster_topics(embeddings)
    df = df.copy()
    df["topic_cluster"] = clusters

    sil = float("nan")
    if len(set(clusters)) > 1 and (clusters >= 0).sum() > 10:
        mask = clusters >= 0
        if mask.sum() > 10 and len(set(clusters[mask])) > 1:
            sil = float(silhouette_score(embeddings[mask], clusters[mask]))

    risk_metrics = train_risk_classifier(df, embeddings)
    metrics = {"silhouette": sil, **risk_metrics, "embedding_backend": "sentence-transformers" if HAS_EMBEDDINGS else "tfidf"}
    save_metrics("signalthread", "training", metrics)
    return metrics
