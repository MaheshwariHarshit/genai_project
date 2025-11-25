# FILE: src/app/services/bias_service.py
from app.services.llm_client import llm_client
from app.services.data_loader import get_loader

loader = get_loader()

def rule_based_bias(emp_id):
    me = loader.get('manager_eval')
    if me is None or me.empty: return []
    row = me[me['employee_id'].astype(str) == str(emp_id)]
    if row.empty: return []
    bias_type = row.iloc[0].get('bias_type')
    if bias_type and str(bias_type).strip().lower() != 'none':
        return [{'type': bias_type, 'note': 'pre-annotated', 'confidence': 0.9}]
    return []

def hybrid_bias_check(emp_id, kpis, manager_comments):
    rules = rule_based_bias(emp_id)
    llm_out = llm_client.bias_check(manager_comments or [], kpis)
    return {'rules': rules, 'llm': llm_out}
