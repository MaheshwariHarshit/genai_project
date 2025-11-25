# GenAI Manager Backend (Enhanced) - Scaffold

Files created under: /mnt/data/genai_backend_project

Key features:
- FastAPI backend with JWT auth (demo user creation endpoint)
- Data loader reading CSVs from DATA_FOLDER (default ./data). The uploaded hackathon PDF is at: /mnt/data/Hackathon.pdf
- KPI engine with role-normalized percentiles
- LLM client for XYZ provider (configure XYZ_LLM_API_KEY in .env)
- Embeddings service (FAISS optional) with in-memory fallback
- Multi-pass LLM pipeline (sentiment, themes, bias, alignment, summary)
- Bias service, calibration endpoints, gaming detection heuristics
- Export to PDF using reportlab
- Scheduler (APScheduler), cache (cachetools)

Run:
1. python -m venv .venv
2. source ./.venv/Scripts/activate
3. pip install -r requirements.txt
4. uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

Note: This scaffold is a complete starting point. Fill in real LLM API key, provide CSVs in ./data, and enable FAISS if desired.
