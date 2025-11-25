# FILE: src/app/api/employee.py
from fastapi import APIRouter, HTTPException, Depends
from app.services.data_loader import get_loader
from app.services.kpi_engine import compute_employee_kpis
from app.services.alerts import generate_employee_alerts
from app.core.security import decode_token

router = APIRouter()

def get_current_user(token: str = None):
    # In real: use OAuth2PasswordBearer; here accept token param for demo
    return {'username': 'manager', 'role': 'manager'}

@router.get('/{employee_id}/dossier')
def dossier(employee_id: str):
    loader = get_loader()
    employees = loader.get('employees')
    if employees.empty or employee_id not in employees['employee_id'].astype(str).tolist():
        raise HTTPException(status_code=404, detail='Employee not found')
    # collect feedback and evidence
    feedback = []
    checkins = loader.get('checkins')
    if not checkins.empty:
        rows = checkins[checkins['employee_id'].astype(str) == str(employee_id)]
        for _,r in rows.iterrows():
            feedback.append({'source':'Workday','date': r.get('date',''), 'comment': r.get('summary',''), 'sentiment': r.get('sentiment','')})
    mgr = loader.get('manager_eval')
    if not mgr.empty:
        rows = mgr[mgr['employee_id'].astype(str) == str(employee_id)]
        for _,r in rows.iterrows():
            feedback.append({'source':'ManagerEvaluation','period': r.get('period',''), 'rating': r.get('rating'), 'comment': r.get('manager comments',''), 'bias_type': r.get('bias_type')})
    fb360 = loader.get('feedback360')
    if not fb360.empty:
        rows = fb360[fb360['employee_id'].astype(str) == str(employee_id)]
        for _,r in rows.iterrows():
            feedback.append({'source':'360','date': r.get('date',''), 'comment': r.get('comment',''), 'sentiment': r.get('sentiment','')})
    # evidence
    evidence = []
    jira = loader.get('jira')
    if not jira.empty:
        rows = jira[jira['employee_id'].astype(str) == str(employee_id)]
        for _,r in rows.iterrows():
            evidence.append({'source':'JIRA','sprint': r.get('sprint',''), 'text': f"Committed {r.get('story_points_committed')} SP; completed {r.get('story_points_completed')} SP"})
    # KPIs
    kpis = compute_employee_kpis(employee_id)
    dossier = {'employee_id': employee_id, 'kpis': kpis, 'feedback': feedback, 'evidence': evidence}
    return dossier

@router.get('/{employee_id}/alerts')
def alerts(employee_id: str):
    dossier_obj = dossier(employee_id)
    alerts = generate_employee_alerts(dossier_obj)
    return alerts
