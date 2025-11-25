# FILE: src/app/services/kpi_engine.py
import numpy as np
import pandas as pd
from app.services.data_loader import get_loader
from scipy import stats

loader = get_loader()

ROLE_THRESHOLDS = {
    'frontend': {'velocity_p90': 60, 'velocity_p50': 30},
    'backend': {'velocity_p90': 70, 'velocity_p50': 35},
    'sre': {'velocity_p90': 40, 'velocity_p50': 15},
    'qa': {'velocity_p90': 30, 'velocity_p50': 10},
    'default': {'velocity_p90': 50, 'velocity_p50': 25}
}

def compute_employee_kpis(emp_id: str):
    data = loader
    jira = data.get('jira')
    defects = data.get('defects')
    recognition = data.get('recognition')
    github = data.get('github')
    rto = data.get('rto')
    emp_id = str(emp_id)
    kpis = {}
    j = jira[jira['employee_id'] == emp_id] if not jira.empty else pd.DataFrame()
    kpis['velocity'] = int(j['story_points_completed'].sum()) if not j.empty else 0
    kpis['committed'] = int(j['story_points_committed'].sum()) if not j.empty else 0
    kpis['spillover_ratio'] = float(j['spillover_points'].sum() / max(j['story_points_committed'].sum(),1)) if not j.empty else 0.0
    d = defects[defects.get('employee_id',pd.Series()).astype(str) == emp_id] if not defects.empty else pd.DataFrame()
    total_sp = kpis['velocity']
    kpis['defect_density'] = (len(d) / total_sp * 100) if total_sp>0 else None
    r = recognition[recognition.get('employee_id',pd.Series()).astype(str) == emp_id] if not recognition.empty else pd.DataFrame()
    kpis['recognition_count'] = int(len(r)) if not r.empty else 0
    g = github[github.get('employee_id',pd.Series()).astype(str) == emp_id] if not github.empty else pd.DataFrame()
    if not g.empty and 'copilot_suggestions_total' in g.columns:
        kpis['copilot_acceptance'] = float(g['copilot_suggestions_accepted'].sum() / max(g['copilot_suggestions_total'].sum(),1))
    else:
        kpis['copilot_acceptance'] = None
    rr = rto[rto.get('employee_id',pd.Series()).astype(str) == emp_id] if not rto.empty else pd.DataFrame()
    kpis['rto_compliance'] = float(rr['compliant'].mean()) if not rr.empty else None
    # role
    employees = loader.get('employees')
    role = 'default'
    if not employees.empty:
        row = employees[employees['employee_id'] == emp_id]
        if not row.empty:
            role = (row.iloc[0].get('role') or 'default').lower()
    kpis['role'] = role
    # percentiles across role
    kpis = add_role_percentile(emp_id, kpis)
    return kpis

def add_role_percentile(emp_id, kpis):
    employees = loader.get('employees')
    jira = loader.get('jira')
    role = kpis.get('role','default') or 'default'
    if employees.empty or jira.empty:
        kpis['velocity_percentile'] = None
        return kpis
    role_emps = employees[employees['role'].str.lower()==role] if 'role' in employees.columns else employees
    emp_ids = role_emps['employee_id'].astype(str).tolist()
    group_jira = jira[jira['employee_id'].astype(str).isin(emp_ids)]
    if group_jira.empty:
        kpis['velocity_percentile'] = None
        return kpis
    agg = group_jira.groupby('employee_id')['story_points_completed'].sum().reset_index()
    vals = agg['story_points_completed'].values
    val = kpis.get('velocity',0)
    kpis['velocity_percentile'] = float(stats.percentileofscore(vals, val)) if len(vals)>0 else None
    # derive normalized score 0-100
    kpis['velocity_score'] = kpis['velocity_percentile']
    return kpis

def compute_team_kpis(manager_id=None):
    employees = loader.get('employees')
    jira = loader.get('jira')
    if employees.empty:
        return {}
    if manager_id and 'manager_id' in employees.columns:
        team = employees[employees['manager_id'] == str(manager_id)]
        emp_ids = team['employee_id'].astype(str).tolist()
    else:
        emp_ids = employees['employee_id'].astype(str).tolist()
    team_jira = jira[jira['employee_id'].astype(str).isin(emp_ids)] if not jira.empty else None
    kpis = {}
    kpis['velocity'] = int(team_jira['story_points_completed'].sum()) if team_jira is not None and not team_jira.empty else 0
    return kpis
