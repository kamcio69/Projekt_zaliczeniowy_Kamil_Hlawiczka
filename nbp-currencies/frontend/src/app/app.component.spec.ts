/**
 * Testy jednostkowe głównego komponentu AppComponent.
 */
import { TestBed } from '@angular/core/testing';
import { AppComponent } from './app.component';
import { HttpClientTestingModule } from '@angular/common/http/testing';
import { CurrencyService } from './services/currency.service';
import { of } from 'rxjs';

describe('AppComponent', () => {
  beforeEach(async () => {
    const mockCurrencyService = jasmine.createSpyObj('CurrencyService', [
      'getCurrencies', 'getStats', 'getRatesForRange', 'fetchFromNBP'
    ]);
    mockCurrencyService.getCurrencies.and.returnValue(of([]));
    mockCurrencyService.getStats.and.returnValue(of({
      liczba_walut: 0, liczba_kursow: 0,
      pierwsza_data: null, ostatnia_data: null
    }));

    await TestBed.configureTestingModule({
      imports: [AppComponent, HttpClientTestingModule],
      providers: [{ provide: CurrencyService, useValue: mockCurrencyService }]
    }).compileComponents();
  });

  it('powinien być stworzony', () => {
    const fixture = TestBed.createComponent(AppComponent);
    const app = fixture.componentInstance;
    expect(app).toBeTruthy();
  });

  it('powinien mieć tytuł "nbp-currencies-frontend"', () => {
    const fixture = TestBed.createComponent(AppComponent);
    const app = fixture.componentInstance;
    expect(app.title).toEqual('nbp-currencies-frontend');
  });
});
