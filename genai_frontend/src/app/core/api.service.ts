import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';

@Injectable({providedIn: 'root'})
export class ApiService {
  base = 'http://localhost:8000/api';
  datasetUrl = '/mnt/data/Hackathon.pdf'; // uploaded PDF path
  constructor(private http: HttpClient) {}
  getTeamOverview(managerId='demo-manager'){ return this.http.get(`${this.base}/manager/${managerId}/overview`); }
  getEmployeeDossier(id: string){ return this.http.get(`${this.base}/employee/${id}/dossier`); }
  getEmployeeAlerts(id: string){ return this.http.get(`${this.base}/employee/${id}/alerts`); }
  analyzeEmployeeAI(id: string){ return this.http.post(`${this.base}/ai/analyze`, { employee_id: id }); }
  login(creds: any){ return this.http.post(`${this.base}/auth/login`, creds); }
}
