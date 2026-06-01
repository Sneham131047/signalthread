from __future__ import annotations

import httpx
import pandas as pd

from shared.config import MOCK_SOCIAL_URL


def scrape_posts(base_url: str = MOCK_SOCIAL_URL, limit: int = 200) -> pd.DataFrame:
    try:
        with httpx.Client(timeout=30.0) as client:
            resp = client.get(f"{base_url}/api/posts", params={"limit": limit})
            resp.raise_for_status()
        df = pd.DataFrame(resp.json())
    except httpx.HTTPError:
        from signalthread.synthetic import generate_posts
        return generate_posts(limit)
    df["created_at"] = pd.to_datetime(df["created_at"], utc=True)
    df["engagement"] = df["likes"] + 2 * df["reposts"]
    return df
