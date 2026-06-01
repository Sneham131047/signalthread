"""Run SignalThread. Start mock server: uvicorn mock_sources.social_server:app --port 8003"""

from signalthread.ml_train import train_all
from signalthread.pipeline import run_pipeline
from signalthread.scrape import scrape_posts


def main() -> None:
    print("SignalThread: ingesting social stream...")
    raw = scrape_posts()
    silver = run_pipeline(raw)
    print(f"  Clean posts: {len(silver)}")
    print("Training topic clusters + risk classifier...")
    metrics = train_all(silver)
    print("  Metrics:", metrics)


if __name__ == "__main__":
    main()
