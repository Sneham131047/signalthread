from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone

import pandas as pd

TEMPLATES = {
    "neutral": ["Enjoying my {brand} earbuds so far."],
    "complaint": ["{brand} support still hasn't fixed my ticket."],
    "crisis": ["Everyone talking about the {brand} recall — not good."],
}


def generate_posts(n: int = 180) -> pd.DataFrame:
    random.seed(99)
    brands = ["NovaTech", "UrbanWear", "FreshMart"]
    now = datetime.now(timezone.utc)
    rows = []
    for i in range(n):
        risk = random.choices(["neutral", "complaint", "crisis"], weights=[0.6, 0.3, 0.1])[0]
        brand = random.choice(brands)
        rows.append({
            "post_id": f"P-{i:05d}",
            "text": random.choice(TEMPLATES[risk]).format(brand=brand),
            "brand": brand,
            "risk_label": risk,
            "likes": random.randint(0, 3000),
            "reposts": random.randint(0, 400),
            "language": "en",
            "created_at": (now - timedelta(hours=random.randint(0, 48))).isoformat(),
        })
    df = pd.DataFrame(rows)
    df["created_at"] = pd.to_datetime(df["created_at"], utc=True)
    df["engagement"] = df["likes"] + 2 * df["reposts"]
    return df
