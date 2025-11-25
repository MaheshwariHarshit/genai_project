import { Component, OnInit } from '@angular/core';
import { ApiService } from '../core/api.service';
import { Router } from '@angular/router';
@Component({
  selector: 'app-dashboard',
  template: `
    <div class="grid grid-cols-12 gap-6">
      <div class="col-span-12 md:col-span-8">
        <div class="flex items-center justify-between mb-4">
          <div>
            <h2 class="text-2xl font-bold">Team Overview</h2>
            <div class="text-muted text-sm">Overview, alerts & quick actions</div>
          </div>
          <div class="flex gap-2">
            <button class="btn-accent" (click)="refresh()">Refresh</button>
            <a [href]="api.datasetUrl" target="_blank" class="btn-accent inline-flex items-center gap-2">Spec</a>
          </div>
        </div>
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4 mb-4">
          <div class="card"><div class="text-muted">Team Velocity</div><div class="kpi-value">{{kpis.velocity}}</div></div>
          <div class="card"><div class="text-muted">Defect Density</div><div class="kpi-value">{{kpis.defect_density}}</div></div>
          <div class="card"><div class="text-muted">Recognition Rate</div><div class="kpi-value">{{kpis.recognition_rate}}</div></div>
        </div>
        <div>
          <h3 class="text-lg font-semibold mb-2">Team Members</h3>
          <div *ngFor="let e of team" class="mb-2">
            <div class="card flex items-center justify-between cursor-pointer" (click)="openEmployee(e.employee_id)">
              <div>
                <div class="font-semibold">{{e.name}}</div>
                <div class="text-muted text-sm">{{e.role}} • Rating: <strong>{{e.rating}}</strong></div>
              </div>
              <div><button mat-icon-button><mat-icon>open_in_new</mat-icon></button></div>
            </div>
          </div>
        </div>
      </div>
      <div class="col-span-12 md:col-span-4">
        <h3 class="text-lg font-semibold">Alerts</h3>
        <div *ngFor="let a of alerts" class="card mb-2">
          <div class="font-semibold">{{a.title}}</div>
          <div class="text-muted text-sm">{{a.summary}}</div>
        </div>
      </div>
    </div>
  `
})
export class DashboardPage implements OnInit {
  team: any[] = []; kpis: any = {}; alerts: any[] = [];
  constructor(public api: ApiService, private router: Router) {}
  ngOnInit(){ this.refresh(); }
  refresh(){
    this.api.getTeamOverview('demo-manager').subscribe((res:any)=>{ this.team = res.team || []; this.kpis = res.kpis || {}; this.alerts = res.alerts || []; }, () => {});
  }
  openEmployee(id:string){ this.router.navigate(['/employee', id]); }
}
