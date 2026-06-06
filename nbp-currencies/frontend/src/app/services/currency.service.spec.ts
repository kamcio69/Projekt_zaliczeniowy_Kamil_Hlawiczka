import { TestBed } from '@angular/core/testing';
import {
  HttpClientTestingModule,
  HttpTestingController
} from '@angular/common/http/testing';
import { CurrencyService } from './currency.service';
import { environment } from '../../environments/environment';
import { Currency, FetchRequest } from '../models/currency.model';

describe('CurrencyService', () => {
  let service: CurrencyService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [HttpClientTestingModule],
      providers: [CurrencyService]
    });
    service = TestBed.inject(CurrencyService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('powinien być stworzony', () => {
    expect(service).toBeTruthy();
  });

  describe('getCurrencies()', () => {
    it('powinien wysyłać żądanie GET na /currencies/', () => {
      const mockWaluty: Currency[] = [
        { id: 1, kod: 'USD', nazwa: 'Dolar' },
        { id: 2, kod: 'EUR', nazwa: 'Euro' }
      ];

      service.getCurrencies().subscribe(waluty => {
        expect(waluty.length).toBe(2);
        expect(waluty[0].kod).toBe('USD');
      });

      const req = httpMock.expectOne(`${environment.apiUrl}/currencies/`);
      expect(req.request.method).toBe('GET');
      req.flush(mockWaluty);
    });
  });

  describe('getRatesForDate()', () => {
    it('powinien wysyłać GET z prawidłową datą', () => {
      const mockOdpowiedz = {
        data: '2024-01-15',
        liczba_wynikow: 1,
        kursy: []
      };

      service.getRatesForDate('2024-01-15').subscribe(odpowiedz => {
        expect(odpowiedz.data).toBe('2024-01-15');
      });

      const req = httpMock.expectOne(`${environment.apiUrl}/currencies/2024-01-15/`);
      expect(req.request.method).toBe('GET');
      req.flush(mockOdpowiedz);
    });

    it('powinien dodawać parametr waluta gdy podano kod', () => {
      service.getRatesForDate('2024-01-15', 'USD').subscribe();

      const req = httpMock.expectOne(
        `${environment.apiUrl}/currencies/2024-01-15/?waluta=USD`
      );
      expect(req.request.params.get('waluta')).toBe('USD');
      req.flush({ data: '2024-01-15', liczba_wynikow: 0, kursy: [] });
    });
  });

  describe('getRatesForRange()', () => {
    it('powinien wysyłać GET z parametrami zakresu i grupowania', () => {
      const mockOdpowiedz = {
        data_od: '2024-01-01',
        data_do: '2024-01-31',
        grupowanie: 'miesiac' as const,
        dane: []
      };

      service.getRatesForRange('2024-01-01', '2024-01-31', 'miesiac').subscribe(odpowiedz => {
        expect(odpowiedz.grupowanie).toBe('miesiac');
      });

      const req = httpMock.expectOne(req =>
        req.url === `${environment.apiUrl}/currencies/range/` &&
        req.params.get('data_od') === '2024-01-01' &&
        req.params.get('data_do') === '2024-01-31' &&
        req.params.get('grupuj') === 'miesiac'
      );
      expect(req.request.method).toBe('GET');
      req.flush(mockOdpowiedz);
    });

    it('domyślnie powinien grupować po dniu', () => {
      service.getRatesForRange('2024-01-01', '2024-01-07').subscribe();

      const req = httpMock.expectOne(req =>
        req.url === `${environment.apiUrl}/currencies/range/` &&
        req.params.get('grupuj') === 'dzien'
      );
      req.flush({ data_od: '', data_do: '', grupowanie: 'dzien', dane: [] });
    });
  });

  describe('fetchFromNBP()', () => {
    it('powinien wysyłać żądanie POST z danymi', () => {
      const payload: FetchRequest = {
        data_od: '2024-01-01',
        data_do: '2024-01-31',
        tabela: 'A'
      };

      const mockOdpowiedz = {
        komunikat: 'OK',
        zapisane_rekordy: 10,
        pominiete_duplikaty: 0,
        zakres: '2024-01-01 – 2024-01-31'
      };

      service.fetchFromNBP(payload).subscribe(odpowiedz => {
        expect(odpowiedz.zapisane_rekordy).toBe(10);
      });

      const req = httpMock.expectOne(`${environment.apiUrl}/currencies/fetch/`);
      expect(req.request.method).toBe('POST');
      expect(req.request.body).toEqual(payload);
      req.flush(mockOdpowiedz);
    });
  });

  describe('getStats()', () => {
    it('powinien pobierać statystyki z endpointu /stats/', () => {
      const mockStats = {
        liczba_walut: 35,
        liczba_kursow: 1000,
        pierwsza_data: '2024-01-01',
        ostatnia_data: '2024-12-31'
      };

      service.getStats().subscribe(stats => {
        expect(stats.liczba_walut).toBe(35);
        expect(stats.liczba_kursow).toBe(1000);
      });

      const req = httpMock.expectOne(`${environment.apiUrl}/currencies/stats/`);
      expect(req.request.method).toBe('GET');
      req.flush(mockStats);
    });
  });
});
