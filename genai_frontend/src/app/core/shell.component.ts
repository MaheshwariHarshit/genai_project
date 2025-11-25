import { Component } from '@angular/core';
@Component({
  selector: 'app-shell',
  template: `
  <div class="app-shell">
    <app-header></app-header>
    <div class="flex">
      <app-sidenav></app-sidenav>
      <main class="content w-full p-6">
        <router-outlet></router-outlet>
        <app-footer></app-footer>
      </main>
    </div>
  </div>
  `
})
export class ShellComponent {}
