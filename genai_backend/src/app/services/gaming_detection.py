# FILE: src/app/services/gaming_detection.py
from app.services.data_loader import get_loader
import numpy as np
def detect_gaming(emp_id):
    loader = get_loader()
    gh = loader.get('github')
    if gh is None or gh.empty: return []
    rows = gh[gh['employee_id'].astype(str) == str(emp_id)]
    alerts = []
    # detect PR bursts: many small PRs in short period
    if 'created_at' in rows.columns:
        rows['created_at'] = rows['created_at'].astype(str)
    if not rows.empty:
        commits = rows.get('commits', [])
        if commits is not None and hasattr(commits, 'sum') and commits.sum() > 1000:
            alerts.append({'type':'commit_burst', 'note':'Very high commit volume; inspect for low-quality commits', 'confidence':0.6})
    return alerts
