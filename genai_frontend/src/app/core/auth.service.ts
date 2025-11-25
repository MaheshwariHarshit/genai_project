import { Injectable } from '@angular/core';
@Injectable({providedIn: 'root'})
export class AuthService {
  tokenKey = 'access_token';
  setToken(t: string) { localStorage.setItem(this.tokenKey, t); }
  getToken() { return localStorage.getItem(this.tokenKey); }
  isAuthenticated() { return !!this.getToken(); }
  logout() { localStorage.removeItem(this.tokenKey); }
}
