import { Component } from '@angular/core';
@Component({
  selector: 'app-sidenav',
  template: `
    <aside class="w-72 bg-white border-r p-4 hidden md:block">
      <div class="mb-6">
        <h3 class="text-lg font-bold">GenAI</h3>
        <div class="text-muted text-sm">Manager Portal</div>
      </div>
      <nav>
        <ul>
          <li class="mb-2"><a routerLink="/" class="flex items-center gap-3 p-2 rounded hover:bg-slate-50"><mat-icon>dashboard</mat-icon> Dashboard</a></li>
          <li class="mb-2"><a routerLink="/" class="flex items-center gap-3 p-2 rounded hover:bg-slate-50"><mat-icon>people</mat-icon> My Team</a></li>
        </ul>
      </nav>
    </aside>
  `
})
export class SidenavComponent {}
