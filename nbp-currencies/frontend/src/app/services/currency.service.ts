import { Injectable } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import { environment } from '../../environments/environment';
import {
  Currency,
  DateRatesResponse,
  RangeRatesResponse,
  FetchResponse,
  FetchRequest,
  StatsResponse,
  GroupBy
} from '../models/currency.model';

@Injectable({
  providedIn: 'root'
})
export class CurrencyService {
  private readonly apiUrl = environment.apiUrl;

  constructor(private http: HttpClient) {}

  getCurrencies(): Observable<Currency[]> {
    return this.http.get<Currency[]>(`${this.apiUrl}/currencies/`);
  }

  getRatesForDate(data: string, kodWaluty?: string): Observable<DateRatesResponse> {
    let params = new HttpParams();
    if (kodWaluty) {
      params = params.set('waluta', kodWaluty);
    }
    return this.http.get<DateRatesResponse>(`${this.apiUrl}/currencies/${data}/`, { params });
  }

  getRatesForRange(
    dataOd: string,
    dataDo: string,
    grupuj: GroupBy = 'dzien',
    kodWaluty?: string
  ): Observable<RangeRatesResponse> {
    let params = new HttpParams()
      .set('data_od', dataOd)
      .set('data_do', dataDo)
      .set('grupuj', grupuj);

    if (kodWaluty) {
      params = params.set('waluta', kodWaluty);
    }
    return this.http.get<RangeRatesResponse>(`${this.apiUrl}/currencies/range/`, { params });
  }

  fetchFromNBP(request: FetchRequest): Observable<FetchResponse> {
    return this.http.post<FetchResponse>(`${this.apiUrl}/currencies/fetch/`, request);
  }

  getStats(): Observable<StatsResponse> {
    return this.http.get<StatsResponse>(`${this.apiUrl}/currencies/stats/`);
  }
}
