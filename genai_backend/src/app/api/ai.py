# FILE: src/app/api/ai.py
from fastapi import APIRouter, HTTPException
from app.api.employee import dossier
from app.services.llm_client import llm_client
from app.services.embeddings_service import index_feedback_items, semantic_search
from app.services.bias_service import hybrid_bias_check
from app.services.explainability import make_explainable
import json

router = APIRouter()

@router.post('/analyze')
def analyze(payload: dict):
    employee_id = payload.get('employee_id')
    if not employee_id:
        raise HTTPException(status_code=400, detail='employee_id required')
    dos = dossier(employee_id)
    # multi-pass LLM
    texts = [f.get('comment','') for f in dos['feedback'] if f.get('comment')]
    sentiments = llm_client.sentiment_batch(texts) if texts else []
    for idx, f in enumerate(dos['feedback']):
        if idx < len(sentiments) and isinstance(sentiments, list):
            f['sentiment_analyzed'] = sentiments[idx]
        else:
            f['sentiment_analyzed'] = {'sentiment': f.get('sentiment') or 'unknown', 'confidence': 0.5}
    # themes
    themes_raw = llm_client.extract_themes([f.get('comment','') for f in dos['feedback']])
    try:
        themes = themes_raw if isinstance(themes_raw, dict) else json.loads(themes_raw)
    except:
        themes = {'themes': []}
    # bias
    mgr_comments = [f.get('comment','') for f in dos['feedback'] if f.get('source')=='ManagerEvaluation']
    bias_out = hybrid_bias_check(employee_id, dos.get('kpis', {}), mgr_comments)
    # alignment
    manager_rating = next((f.get('rating') for f in dos['feedback'] if f.get('source')=='ManagerEvaluation'), None)
    manager_comment = next((f.get('comment') for f in dos['feedback'] if f.get('source')=='ManagerEvaluation'), '')
    alignment_raw = llm_client.alignment_check(manager_rating or 'Unknown', manager_comment or '', dos.get('kpis', {}))
    try:
        alignment = alignment_raw if isinstance(alignment_raw, dict) else json.loads(alignment_raw)
    except:
        alignment = {'alignment': 'Ambiguous', 'reason': str(alignment_raw), 'evidence_score': 0.0}
    # summary
    summary_raw = llm_client.consolidated_summary(dos)
    try:
        summary = summary_raw if isinstance(summary_raw, dict) else json.loads(summary_raw)
    except:
        summary = {'summary': str(summary_raw), 'strengths': [], 'areas_of_focus': [], 'recommendation': [], 'confidence': 0.5}
    # embeddings index
    index_feedback_items(dos['feedback'])
    # explainability
    summary = make_explainable(summary, evidence_map=[e.get('source') for e in dos.get('evidence', [])])
    result = {'sentiments': sentiments, 'themes': themes, 'bias': bias_out, 'alignment': alignment, 'ai_summary': summary}
    return {'employee_id': employee_id, 'ai': result}
