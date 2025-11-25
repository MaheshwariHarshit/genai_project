# FILE: src/app/services/data_loader.py
import os, pandas as pd
from app.core.config import settings

CSV_FILES = {
    'employees': 'employees.csv',
    'checkins': 'workday_checkins.csv',
    'jira': 'jira_metrics.csv',
    'lms': 'lms_completions.csv',
    'recognition': 'recognition.csv',
    'feedback360': 'feedback_360.csv',
    'github': 'github_metrics.csv',
    'defects': 'defects.csv',
    'rto': 'rto.csv',
    'release': 'release_metrics.csv',
    'manager_eval': 'manager_evaluations.csv',
    'idp': 'idp_goals.csv',
    'red_flags': 'red_flag_dictionary.csv'
}

class DataLoader:
    def __init__(self, folder=None):
        self.folder = folder or settings.DATA_FOLDER
        self.dfs = {}
        self.load_all()

    def load_csv(self, fname):
        path = os.path.join(self.folder, fname)
        if os.path.exists(path):
            try:
                return pd.read_csv(path)
            except Exception:
                return pd.DataFrame()
        return pd.DataFrame()

    def load_all(self):
        for k,f in CSV_FILES.items():
            self.dfs[k] = self.load_csv(f)
        self.normalize()

    def normalize(self):
        for k,df in self.dfs.items():
            if df is None or df.empty: continue
            cols = {c: c.strip() for c in df.columns}
            df.rename(columns=cols, inplace=True)
            # unify employee id
            for col in df.columns:
                if col.lower().replace(' ','') in ('employeeid','employee_id','employeeid'):
                    df.rename(columns={col: 'employee_id'}, inplace=True)
            if 'employee_id' in df.columns:
                df['employee_id'] = df['employee_id'].astype(str)
            self.dfs[k] = df

    def get(self, key):
        return self.dfs.get(key, pd.DataFrame())

_loader = None
def get_loader():
    global _loader
    if _loader is None:
        _loader = DataLoader()
    return _loader
