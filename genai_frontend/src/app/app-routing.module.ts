import { NgModule } from '@angular/core';
import { RouterModule, Routes } from '@angular/router';
import { DashboardPage } from './pages/dashboard.page';
import { DossierPage } from './pages/dossier.page';
import { LoginPage } from './pages/login.page';

const routes: Routes = [
  { path: '', component: DashboardPage },
  { path: 'employee/:id', component: DossierPage },
  { path: 'login', component: LoginPage },
  { path: '**', redirectTo: '' }
];

@NgModule({
  imports: [RouterModule.forRoot(routes)],
  exports: [RouterModule]
})
export class AppRoutingModule { }
