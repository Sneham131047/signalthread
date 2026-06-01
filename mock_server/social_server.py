"""Mock social stream API for SignalThread (run: uvicorn mock_sources.social_server:app --port 8003)."""

from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone

from fastapi import FastAPI

app = FastAPI(title="Mock Social Stream")

TEMPLATES = {
    "neutral": [
        "Just tried the new {brand} headphones — decent sound for the price.",
        "Anyone else waiting for the {brand} spring sale?",
    ],
    "complaint": [
        "My {brand} order arrived damaged again. Support hasn't replied in 3 days.",
        "Seriously frustrated with {brand} billing — charged twice this month.",
    ],
    "crisis": [
        "Boycott {brand} until they address the safety recall publicly.",
        "#{brand}Scandal is trending — this is not going away.",
    ],
}
BRANDS = ["NovaTech", "UrbanWear", "FreshMart", "HomeBase"]


def _posts(n: int = 150) -> list[dict]:
    now = datetime.now(timezone.utc)
    posts = []
    for i in range(n):
        risk = random.choices(["neutral", "complaint", "crisis"], weights=[0.62, 0.28, 0.10])[0]
        brand = random.choice(BRANDS)
        text = random.choice(TEMPLATES[risk]).format(brand=brand)
        posts.append({
            "post_id": f"P-{i:05d}",
            "text": text,
            "brand": brand,
            "risk_label": risk,
            "likes": random.randint(0, 5000 if risk == "crisis" else 800),
            "reposts": random.randint(0, 1200 if risk == "crisis" else 200),
            "language": "en",
            "created_at": (now - timedelta(hours=random.randint(0, 72))).isoformat(),
        })
    return posts


@app.get("/api/posts")
def get_posts(limit: int = 150):
    return _posts(limit)[:limit]
