import { Component } from '@angular/core';
@Component({
  selector: 'app-footer',
  template: `
    <footer class="mt-6 p-4 bg-white border-t text-sm text-muted">
      <div class="flex justify-between">
        <div>© {{year}} GenAI Performance Assistant</div>
        <div>Hackathon spec • <a [href]="datasetUrl" target="_blank" class="text-brand-700">View</a></div>
      </div>
    </footer>
  `
})
export class FooterComponent { year = new Date().getFullYear(); datasetUrl = '/mnt/data/Hackathon.pdf'; }
