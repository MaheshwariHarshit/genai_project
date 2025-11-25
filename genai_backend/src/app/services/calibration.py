# FILE: src/app/services/calibration.py
from app.services.data_loader import get_loader
import numpy as np
def compute_manager_calibration(manager_id):
    loader = get_loader()
    employees = loader.get('employees')
    mevals = loader.get('manager_eval')
    if employees.empty or mevals.empty:
        return {'calibration': {}, 'recommendations': []}
    team = employees[employees['manager_id'] == str(manager_id)] if 'manager_id' in employees.columns else employees
    team_ids = team['employee_id'].astype(str).tolist()
    rows = mevals[mevals['employee_id'].astype(str).isin(team_ids)]
    # compute rating distribution
    dist = rows['rating'].value_counts().to_dict() if not rows.empty else {}
    # detect compression: many 'meets' or similar
    compression = False
    most_common = max(dist.values()) if dist else 0
    total = sum(dist.values()) if dist else 0
    if total>0 and most_common/total > 0.7:
        compression = True
    recommendations = []
    if compression:
        recommendations.append('Rating compression detected: consider calibration meeting and review evidence.')
    # manager comparison (placeholder)
    mgrs = loader.get('employees')['manager_id'].unique().tolist() if 'manager_id' in loader.get('employees').columns else []
    return {'calibration': {'rating_distribution': dist, 'compression': compression}, 'recommendations': recommendations}
