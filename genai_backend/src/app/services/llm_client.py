# FILE: src/app/services/llm_client.py
import requests, json
from app.core.config import settings
class XYZLLMClient:
    def __init__(self):
        self.endpoint = settings.XYZ_LLM_ENDPOINT
        self.key = settings.XYZ_LLM_API_KEY
        self.model = settings.LLM_MODEL
        self.headers = {'Authorization': f'Bearer {self.key}', 'Content-Type': 'application/json'}

    def call(self, prompt: str, temperature=0.0, max_tokens=800):
        payload = {'model': self.model, 'prompt': prompt, 'temperature': temperature, 'max_tokens': max_tokens}
        try:
            r = requests.post(self.endpoint, json=payload, headers=self.headers, timeout=60)
            r.raise_for_status()
            data = r.json()
            return data.get('output', data)
        except Exception as e:
            return {'error': str(e)}

    def sentiment_batch(self, texts):
        if not texts:
            return []
        entries = '\n\n'.join([f"### Text {i}\n{text}" for i,text in enumerate(texts[:50])])
        prompt = f"""You are a sentiment classifier... Return JSON array of objects: {{index,int, sentiment: one of (positive,neutral,constructive,mixed,negative), confidence:0-1, reason: str}}\n\nTexts:\n{entries}\nOnly output JSON."""
        out = self.call(prompt, max_tokens=1000)
        try:
            return json.loads(out)
        except:
            return []

    def extract_themes(self, snippets):
        s = '\n\n'.join(snippets[:80])
        prompt = f"""Extract up to 8 themes from snippets. Return JSON: {{themes:[{{label:'', explanation:'', evidence_indices:[]}}]}}\nSnippets:\n{s}\nOnly output JSON."""
        return self.call(prompt, max_tokens=600)

    def bias_check(self, manager_comments, evidence_summary):
        mc = '\n\n'.join(manager_comments[:20])
        prompt = f"""Check biases: recency, halo/horns, favoritism, severity, rating compression. Return JSON: {{biases:[{{type:'', note:'', confidence:0.0}}]}}\nManager Comments:\n{mc}\nEvidence:{json.dumps(evidence_summary)}\nOnly output JSON."""
        return self.call(prompt, max_tokens=600)

    def alignment_check(self, rating, comment, kpis):
        prompt = f"""Check alignment between rating {rating} and comment & KPIs. Return JSON: {{alignment:'Aligned'|'Not aligned'|'Ambiguous', reason:'', evidence_score:0.0}}\nRating:{rating}\nComment:{comment}\nKPIs:{json.dumps(kpis)}\nOnly output JSON."""
        return self.call(prompt, max_tokens=400)

    def consolidated_summary(self, dossier):
        kpis = dossier.get('kpis',{})
        snippets = [f"{f.get('source')}: {f.get('comment','')}" for f in dossier.get('feedback',[])][:30]
        evidence = [e.get('text') for e in dossier.get('evidence',[])][:10]
        prompt = f"""Produce JSON: {{summary:'', strengths:[], areas_of_focus:[], recommendation:[], confidence:0.0}}\nEmployee: {dossier.get('employee_id')}\nKPIs:{json.dumps(kpis)}\nFeedback:{json.dumps(snippets)}\nEvidence:{json.dumps(evidence)}\nOnly output JSON."""
        return self.call(prompt, max_tokens=700)

llm_client = XYZLLMClient()
