# SignalThread

Social stream NLP: topic clustering and brand-risk scoring.

## Stack
- **Scraping:** httpx, BeautifulSoup, FastAPI mock source
- **Pipeline:** bronze/silver Parquet, data quality checks
- **ML:** See `requirements.txt`

## Quick start

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
pip install -r requirements.txt

# Optional mock API (port 8003)
uvicorn mock_server.social_server:app --port 8003

python -m signalthread.run
streamlit run dashboard/app.py
```

Metrics and models are written under `data/metrics/` and `data/models/`.

## License
MIT
