/**
 * Główny komponent aplikacji.
 */
import { Component } from '@angular/core';
import { CurrencyTableComponent } from './components/currency-table/currency-table.component';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CurrencyTableComponent],
  template: `
    <header class="app-header">
      <div class="container">
        <h1>Kursy Walut NBP</h1>
        <p>Dane z Narodowego Banku Polskiego</p>
      </div>
    </header>
    <main class="container">
      <app-currency-table></app-currency-table>
    </main>
    <footer class="app-footer">
      <div class="container">
        <p>Źródło danych: <a href="https://api.nbp.pl" target="_blank">api.nbp.pl</a></p>
      </div>
    </footer>
  `,
  styles: [`
    .app-header {
      background-color: #1a3a5c;
      color: white;
      padding: 16px 0;
      margin-bottom: 24px;
    }
    .app-header h1 {
      color: white;
      font-size: 24px;
      margin-bottom: 4px;
    }
    .app-header p {
      color: #a8c4e0;
      font-size: 13px;
    }
    .app-footer {
      background-color: #f0f4f8;
      border-top: 1px solid #ddd;
      padding: 12px 0;
      margin-top: 40px;
      text-align: center;
      color: #666;
      font-size: 12px;
    }
    .app-footer a {
      color: #1a3a5c;
    }
  `]
})
export class AppComponent {
  title = 'nbp-currencies-frontend';
}
