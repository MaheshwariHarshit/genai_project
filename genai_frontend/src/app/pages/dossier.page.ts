import { Component, OnInit } from '@angular/core';
import { ActivatedRoute } from '@angular/router';
import { ApiService } from '../core/api.service';

@Component({
  selector: 'app-dossier',
  template: `
    <div>
      <div class="flex items-center justify-between">
        <div>
          <button mat-icon-button routerLink="/"><mat-icon>arrow_back</mat-icon></button>
          <span class="text-2xl font-bold ml-2">{{dossier?.name || 'Employee'}}</span>
          <div class="text-muted">{{dossier?.role}}</div>
        </div>
        <div>
          <button class="btn-accent" (click)="runAi()" [disabled]="aiLoading">Run AI Insights</button>
        </div>
      </div>

      <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
        <div class="md:col-span-2">
          <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div class="card"><div class="text-muted">Velocity</div><div class="kpi-value">{{dossier?.kpis?.velocity}}</div></div>
            <div class="card"><div class="text-muted">Defect Density</div><div class="kpi-value">{{dossier?.kpis?.defect_density}}</div></div>
            <div class="card"><div class="text-muted">Recognition</div><div class="kpi-value">{{dossier?.kpis?.recognition_count}}</div></div>
          </div>

          <mat-card class="mt-4">
            <mat-tab-group>
              <mat-tab label="Feedback">
                <div *ngFor="let f of dossier?.feedback" class="py-3 border-b">
                  <div class="text-muted text-sm">{{f.source}} • {{f.date || f.period}}</div>
                  <div class="mt-1">{{f.comment}}</div>
                  <div class="text-muted text-sm mt-1">Sentiment: {{f.sentiment || f.sentiment_analyzed?.sentiment}}</div>
                </div>
              </mat-tab>
              <mat-tab label="AI Insights">
                <div *ngIf="ai">{{ ai.ai_summary?.summary }}</div>
                <div *ngIf="!ai" class="text-muted">Run AI to generate insights</div>
              </mat-tab>
              <mat-tab label="Evidence">
                <mat-accordion *ngIf="dossier?.evidence?.length">
                  <mat-expansion-panel *ngFor="let e of dossier.evidence">
                    <mat-expansion-panel-header>
                      <mat-panel-title>{{e.source}} • {{e.date || e.month}}</mat-panel-title>
                      <mat-panel-description>{{e.text | slice:0:80}}{{e.text?.length>80 ? '...' : ''}}</mat-panel-description>
                    </mat-expansion-panel-header>
                    <p>{{e.text}}</p>
                  </mat-expansion-panel>
                </mat-accordion>
              </mat-tab>
            </mat-tab-group>
          </mat-card>
        </div>

        <div>
          <mat-card>
            <div class="font-semibold">Quick Info</div>
            <div class="text-muted mt-1">H1 rating: {{dossier?.h1_rating || '-'}}</div>
            <div class="text-muted mt-1">H2 rating: {{dossier?.h2_rating || '-'}}</div>
            <mat-divider class="my-3"></mat-divider>
            <div class="flex flex-col gap-2">
              <button mat-stroked-button>Export PDF</button>
              <button mat-stroked-button>Flag for Calibration</button>
            </div>
          </mat-card>
        </div>
      </div>
    </div>
  `
})
export class DossierPage implements OnInit {
  employeeId!: string; dossier: any = null; ai: any = null; aiLoading = false;
  constructor(private route: ActivatedRoute, private api: ApiService) {}
  ngOnInit(){ this.employeeId = this.route.snapshot.params['id']; this.load(); }
  load(){ this.api.getEmployeeDossier(this.employeeId).subscribe((res:any)=>{ this.dossier = res; }); }
  runAi(){ this.aiLoading = true; this.api.analyzeEmployeeAI(this.employeeId).subscribe((res:any)=>{ this.ai = res.ai || res; this.aiLoading = false; }, ()=>{ this.aiLoading=false; }); }
}
