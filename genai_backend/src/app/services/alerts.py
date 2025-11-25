# FILE: src/app/services/alerts.py
from app.services.kpi_engine import compute_employee_kpis
from app.services.data_loader import get_loader

def generate_employee_alerts(dossier):
    alerts = []
    kpis = dossier.get('kpis', {})
    # thin manager comments
    mgr_comments = [f for f in dossier.get('feedback',[]) if f.get('source') == 'ManagerEvaluation']
    if mgr_comments and all((not (c.get('comment') or '').strip()) for c in mgr_comments):
        alerts.append({'title': 'Weak manager comments', 'summary': 'Manager rating present but comments are too short or missing', 'level': 'warn'})
    if kpis.get('velocity',0) < 5:
        alerts.append({'title': 'Low velocity', 'summary': 'Velocity below threshold', 'level': 'warn'})
    # red flags
    rfdf = get_loader().get('red_flags')
    red_terms = rfdf['red flag term'].tolist() if rfdf is not None and not rfdf.empty and 'red flag term' in rfdf.columns else []
    for f in dossier.get('feedback',[]):
        c = f.get('comment','') or ''
        for term in red_terms:
            if term and term.lower() in c.lower():
                alerts.append({'title': 'Red flag language', 'summary': 'Potentially unprofessional term found', 'level': 'danger'})
                break
    return alerts
