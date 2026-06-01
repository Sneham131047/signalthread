from __future__ import annotations

import hashlib
import re

import pandas as pd

from shared.quality import assert_non_empty
from shared.storage import write_bronze, write_silver

EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
PHONE_RE = re.compile(r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b")


def redact_pii(text: str) -> str:
    text = EMAIL_RE.sub("[EMAIL]", text)
    return PHONE_RE.sub("[PHONE]", text)


def minhash_dedupe(df: pd.DataFrame, text_col: str = "text") -> pd.DataFrame:
    """Lightweight near-dedup using normalized text hash."""
    def norm(s: str) -> str:
        return " ".join(s.lower().split())

    seen: set[str] = set()
    keep = []
    for idx, row in df.iterrows():
        h = hashlib.md5(norm(str(row[text_col])).encode()).hexdigest()
        if h not in seen:
            seen.add(h)
            keep.append(idx)
    return df.loc[keep].reset_index(drop=True)


def run_pipeline(raw: pd.DataFrame, project: str = "signalthread") -> pd.DataFrame:
    write_bronze(raw, project, "social_api")
    cleaned = raw.copy()
    cleaned["text"] = cleaned["text"].astype(str).map(redact_pii)
    cleaned = minhash_dedupe(cleaned)
    assert_non_empty(cleaned, "signalthread_silver")
    write_silver(cleaned, project, "posts_clean")
    return cleaned
