import { ComponentFixture, TestBed, fakeAsync, tick } from '@angular/core/testing';
import { FormsModule } from '@angular/forms';
import { CommonModule } from '@angular/common';
import { of, throwError } from 'rxjs';
import { CurrencyTableComponent } from './currency-table.component';
import { CurrencyService } from '../../services/currency.service';

const mockCurrencies = [
  { id: 1, kod: 'USD', nazwa: 'Dolar' },
  { id: 2, kod: 'EUR', nazwa: 'Euro' }
];

const mockRangeResponse = {
  data_od: '2024-01-01',
  data_do: '2024-01-31',
  grupowanie: 'dzien' as const,
  dane: [
    {
      okres: '2024-01-02',
      kursy: [
        {
          id: 1, kod_waluty: 'USD', nazwa_waluty: 'Dolar',
          data: '2024-01-02', kurs_sredni: '4.0500',
          tabela: '001/A/NBP/2024', rok: 2024, kwartal: 1, miesiac: 1
        }
      ]
    }
  ]
};

const mockStats = {
  liczba_walut: 35,
  liczba_kursow: 500,
  pierwsza_data: '2024-01-01',
  ostatnia_data: '2024-01-31'
};

describe('CurrencyTableComponent', () => {
  let component: CurrencyTableComponent;
  let fixture: ComponentFixture<CurrencyTableComponent>;
  let mockCurrencyService: jasmine.SpyObj<CurrencyService>;

  beforeEach(async () => {
    mockCurrencyService = jasmine.createSpyObj('CurrencyService', [
      'getCurrencies',
      'getRatesForRange',
      'fetchFromNBP',
      'getStats'
    ]);

    mockCurrencyService.getCurrencies.and.returnValue(of(mockCurrencies));
    mockCurrencyService.getStats.and.returnValue(of(mockStats));
    mockCurrencyService.getRatesForRange.and.returnValue(of(mockRangeResponse));

    await TestBed.configureTestingModule({
      imports: [CurrencyTableComponent, FormsModule, CommonModule],
      providers: [{ provide: CurrencyService, useValue: mockCurrencyService }]
    }).compileComponents();

    fixture = TestBed.createComponent(CurrencyTableComponent);
    component = fixture.componentInstance;
    fixture.detectChanges();
  });

  it('powinien być stworzony', () => {
    expect(component).toBeTruthy();
  });

  describe('Inicjalizacja (ngOnInit)', () => {
    it('powinien ładować statystyki i waluty przy starcie', () => {
      expect(mockCurrencyService.getStats).toHaveBeenCalled();
      expect(mockCurrencyService.getCurrencies).toHaveBeenCalled();
    });

    it('powinien zapisywać statystyki w komponencie', () => {
      expect(component.stats).toEqual(mockStats);
    });

    it('powinien zapisywać listę walut', () => {
      expect(component.currencies.length).toBe(2);
      expect(component.currencies[0].kod).toBe('USD');
    });
  });

  describe('loadRates()', () => {
    it('powinien wywołać getRatesForRange z poprawnymi parametrami', () => {
      component.filterDataOd = '2024-01-01';
      component.filterDataDo = '2024-01-31';
      component.selectedGroupBy = 'miesiac';
      component.filterKodWaluty = 'USD';

      component.loadRates();

      expect(mockCurrencyService.getRatesForRange).toHaveBeenCalledWith(
        '2024-01-01', '2024-01-31', 'miesiac', 'USD'
      );
    });

    it('powinien ustawiać błąd gdy brak dat', () => {
      component.filterDataOd = '';
      component.filterDataDo = '';

      component.loadRates();

      expect(component.errorMessage).toBeTruthy();
      expect(mockCurrencyService.getRatesForRange).not.toHaveBeenCalled();
    });

    it('powinien zapisywać grupy kursów z odpowiedzi', () => {
      component.filterDataOd = '2024-01-01';
      component.filterDataDo = '2024-01-31';

      component.loadRates();

      expect(component.rateGroups.length).toBe(1);
      expect(component.rateGroups[0].okres).toBe('2024-01-02');
    });

    it('powinien ustawiać isLoading na false po zakończeniu', fakeAsync(() => {
      component.filterDataOd = '2024-01-01';
      component.filterDataDo = '2024-01-31';

      component.loadRates();
      tick();

      expect(component.isLoading).toBeFalse();
    }));

    it('powinien wyświetlać błąd gdy API zwróci błąd', () => {
      mockCurrencyService.getRatesForRange.and.returnValue(
        throwError(() => ({ error: { blad: 'Błąd serwera' } }))
      );

      component.filterDataOd = '2024-01-01';
      component.filterDataDo = '2024-01-31';
      component.loadRates();

      expect(component.errorMessage).toBe('Błąd serwera');
    });
  });

  describe('fetchFromNBP()', () => {
    it('powinien wywołać fetchFromNBP serwisu', () => {
      mockCurrencyService.fetchFromNBP.and.returnValue(of({
        komunikat: 'OK',
        zapisane_rekordy: 5,
        pominiete_duplikaty: 0,
        zakres: '2024-01-01 – 2024-01-07'
      }));

      component.fetchFromNBP();

      expect(mockCurrencyService.fetchFromNBP).toHaveBeenCalledWith(component.fetchRequest);
    });

    it('powinien ustawiać successMessage po poprawnym pobraniu', () => {
      mockCurrencyService.fetchFromNBP.and.returnValue(of({
        komunikat: 'Pobrano.',
        zapisane_rekordy: 3,
        pominiete_duplikaty: 1,
        zakres: '...'
      }));

      component.fetchFromNBP();

      expect(component.successMessage).toContain('Zapisano: 3');
    });

    it('powinien ustawiać errorMessage gdy API zwróci błąd', () => {
      mockCurrencyService.fetchFromNBP.and.returnValue(
        throwError(() => ({ error: { blad: 'NBP niedostępne' } }))
      );

      component.fetchFromNBP();

      expect(component.errorMessage).toBe('NBP niedostępne');
    });

    it('powinien ustawiać isFetching na false po zakończeniu', fakeAsync(() => {
      mockCurrencyService.fetchFromNBP.and.returnValue(of({
        komunikat: 'OK', zapisane_rekordy: 0, pominiete_duplikaty: 0, zakres: ''
      }));

      component.fetchFromNBP();
      tick();

      expect(component.isFetching).toBeFalse();
    }));
  });

  describe('getGroupLabel()', () => {
    it('powinien zwracać etykietę roku', () => {
      component.selectedGroupBy = 'rok';
      expect(component.getGroupLabel(2024)).toBe('Rok 2024');
    });

    it('powinien zwracać etykietę kwartału', () => {
      component.selectedGroupBy = 'kwartal';
      expect(component.getGroupLabel('2024-Q1')).toBe('Kwartał 2024 Q1');
    });

    it('powinien zwracać etykietę miesiąca po polsku', () => {
      component.selectedGroupBy = 'miesiac';
      expect(component.getGroupLabel('2024-03')).toContain('Marzec');
    });

    it('powinien zwracać datę dla grupowania dziennego', () => {
      component.selectedGroupBy = 'dzien';
      expect(component.getGroupLabel('2024-01-15')).toBe('2024-01-15');
    });
  });

  describe('clearMessages()', () => {
    it('powinien czyścić komunikaty błędów i sukcesów', () => {
      component.errorMessage = 'Błąd testowy';
      component.successMessage = 'Sukces testowy';

      component.clearMessages();

      expect(component.errorMessage).toBe('');
      expect(component.successMessage).toBe('');
    });
  });
});
