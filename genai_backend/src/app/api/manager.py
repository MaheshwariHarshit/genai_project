# FILE: src/app/api/manager.py
from fastapi import APIRouter
from app.services.kpi_engine import compute_team_kpis
from app.services.data_loader import get_loader
from app.api.employee import dossier
from app.core.config import settings

router = APIRouter()

@router.get('/{manager_id}/overview')
def manager_overview(manager_id: str):
    loader = get_loader()
    employees = loader.get('employees')
    if employees.empty:
        return {'team': [], 'kpis': {}, 'alerts': [], 'dataset_pdf': settings.HACKATHON_PDF}
    team_df = employees[employees['manager_id'] == str(manager_id)] if 'manager_id' in employees.columns else employees
    team_list = []
    me = loader.get('manager_eval')
    for _, r in team_df.iterrows():
        eid = str(r['employee_id'])
        # simple trend via manager_eval
        h1 = h2 = None
        if not me.empty:
            rows = me[me['employee_id'].astype(str) == eid]
            for _,rr in rows.iterrows():
                p = str(rr.get('period','')).lower()
                if 'h1' in p: h1 = rr.get('rating')
                if 'h2' in p: h2 = rr.get('rating')
        trend = 'stable'
        try:
            if h1 and h2:
                trend = 'improving' if str(h2) > str(h1) else 'declining' if str(h2) < str(h1) else 'stable'
        except:
            trend = 'stable'
        team_list.append({'employee_id': eid, 'name': r.get('name'), 'role': r.get('role'), 'rating': h2 or h1, 'trend': trend})
    kpis = compute_team_kpis(manager_id)
    alerts = []
    for t in team_list:
        d = dossier(t['employee_id'])
        if d['kpis'].get('velocity',0) < 5:
            alerts.append({'employee_id': t['employee_id'], 'title': 'Low velocity', 'summary': 'Low velocity', 'level': 'warn'})
    return {'team': team_list, 'kpis': kpis, 'alerts': alerts, 'dataset_pdf': settings.HACKATHON_PDF}
