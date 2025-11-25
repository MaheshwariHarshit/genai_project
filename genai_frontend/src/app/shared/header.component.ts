import { Component } from '@angular/core';
@Component({
  selector: 'app-header',
  template: `
    <mat-toolbar color="primary" class="mat-elevation-z6">
      <div class="flex items-center gap-3">
        <button mat-icon-button><mat-icon>menu</mat-icon></button>
        <div class="text-white font-semibold text-lg">GenAI Manager</div>
        <div class="ml-4 text-white text-sm">Performance Assistant</div>
      </div>
      <div class="ml-auto flex items-center gap-3">
        <button mat-icon-button matTooltip="Notifications"><mat-icon>notifications</mat-icon></button>
        <button mat-button color="accent">Export</button>
      </div>
    </mat-toolbar>
  `
})
export class HeaderComponent {}
