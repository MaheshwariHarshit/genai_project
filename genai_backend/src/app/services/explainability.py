# FILE: src/app/services/explainability.py
def make_explainable(obj, evidence_map=None):
    if isinstance(obj, dict):
        obj['_explain'] = {'confidence': obj.get('confidence', 0.5), 'evidence_ids': evidence_map or []}
    return obj
