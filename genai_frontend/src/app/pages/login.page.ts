import { Component } from '@angular/core';
import { Router } from '@angular/router';
import { ApiService } from '../core/api.service';
import { AuthService } from '../core/auth.service';
@Component({
  selector: 'app-login',
  template: `
    <div class="min-h-screen flex items-center justify-center">
      <div class="card w-96">
        <h2 class="text-xl font-bold mb-4">Manager Login</h2>
        <form (ngSubmit)='submit()'>
          <mat-form-field class="w-full"><input matInput placeholder="Username" [(ngModel)]="username" name="username"></mat-form-field>
          <mat-form-field class="w-full"><input matInput placeholder="Password" [(ngModel)]="password" name="password" type="password"></mat-form-field>
          <div class="flex justify-end mt-4">
            <button mat-raised-button color="primary" type="submit">Login</button>
          </div>
        </form>
      </div>
    </div>
  `
})
export class LoginPage {
  username = 'manager'; password = 'password';
  constructor(private api: ApiService, private auth: AuthService, private router: Router) {}
  submit() {
    this.api.login({username: this.username, password: this.password}).subscribe((res: any) => {
      this.auth.setToken(res.access_token);
      this.router.navigate(['/']);
    }, err => console.error(err));
  }
}
