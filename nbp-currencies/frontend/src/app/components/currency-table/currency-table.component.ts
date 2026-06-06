import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { CurrencyService } from '../../services/currency.service';
import {
  Currency,
  ExchangeRate,
  RateGroup,
  FetchRequest,
  StatsResponse,
  GroupBy
} from '../../models/currency.model';

@Component({
  selector: 'app-currency-table',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './currency-table.component.html',
  styleUrls: ['./currency-table.component.css']
})
export class CurrencyTableComponent implements OnInit {
  currencies: Currency[] = [];
  rateGroups: RateGroup[] = [];
  stats: StatsResponse | null = null;

  fetchRequest: FetchRequest = {
    data_od: this.getDefaultDateFrom(),
    data_do: this.getDefaultDateTo(),
    tabela: 'A'
  };

  filterDataOd: string = this.getDefaultDateFrom();
  filterDataDo: string = this.getDefaultDateTo();
  filterKodWaluty: string = '';
  selectedGroupBy: GroupBy = 'dzien';

  isLoading: boolean = false;
  isFetching: boolean = false;
  errorMessage: string = '';
  successMessage: string = '';

  groupByOptions: { value: GroupBy; label: string }[] = [
    { value: 'dzien', label: 'Dni' },
    { value: 'miesiac', label: 'Miesiące' },
    { value: 'kwartal', label: 'Kwartały' },
    { value: 'rok', label: 'Lata' },
  ];

  constructor(private currencyService: CurrencyService) {}

  ngOnInit(): void {
    this.loadStats();
    this.loadCurrencies();
  }

  loadStats(): void {
    this.currencyService.getStats().subscribe({
      next: (stats) => (this.stats = stats),
      error: () => {}
    });
  }

  loadCurrencies(): void {
    this.currencyService.getCurrencies().subscribe({
      next: (currencies) => (this.currencies = currencies),
      error: () => {}
    });
  }

  fetchFromNBP(): void {
    this.isFetching = true;
    this.errorMessage = '';
    this.successMessage = '';

    this.currencyService.fetchFromNBP(this.fetchRequest).subscribe({
      next: (response) => {
        this.isFetching = false;
        this.successMessage =
          `${response.komunikat} Zapisano: ${response.zapisane_rekordy}, ` +
          `pominięto duplikatów: ${response.pominiete_duplikaty}.`;
        this.loadStats();
        this.loadCurrencies();
        this.loadRates();
      },
      error: (err) => {
        this.isFetching = false;
        this.errorMessage =
          err.error?.blad ?? 'Błąd podczas pobierania danych z NBP.';
      }
    });
  }

  loadRates(): void {
    if (!this.filterDataOd || !this.filterDataDo) {
      this.errorMessage = 'Wybierz daty Od i Do.';
      return;
    }

    this.isLoading = true;
    this.errorMessage = '';

    this.currencyService.getRatesForRange(
      this.filterDataOd,
      this.filterDataDo,
      this.selectedGroupBy,
      this.filterKodWaluty || undefined
    ).subscribe({
      next: (response) => {
        this.isLoading = false;
        this.rateGroups = response.dane;
        if (this.rateGroups.length === 0) {
          this.errorMessage = 'Brak danych dla wybranego zakresu. Najpierw pobierz dane z NBP.';
        }
      },
      error: (err) => {
        this.isLoading = false;
        this.errorMessage = err.error?.blad ?? 'Błąd podczas wczytywania kursów walut.';
      }
    });
  }

  getGroupLabel(okres: string | number): string {
    switch (this.selectedGroupBy) {
      case 'rok':
        return `Rok ${okres}`;
      case 'kwartal':
        return `Kwartał ${String(okres).replace('-Q', ' Q')}`;
      case 'miesiac':
        return this.formatMonthLabel(String(okres));
      default:
        return String(okres);
    }
  }

  private formatMonthLabel(okres: string): string {
    const [rok, miesiac] = okres.split('-');
    const miesiace = [
      '', 'Styczeń', 'Luty', 'Marzec', 'Kwiecień', 'Maj', 'Czerwiec',
      'Lipiec', 'Sierpień', 'Wrzesień', 'Październik', 'Listopad', 'Grudzień'
    ];
    return `${miesiace[parseInt(miesiac)]} ${rok}`;
  }

  private getDefaultDateFrom(): string {
    const d = new Date();
    d.setMonth(d.getMonth() - 1);
    return d.toISOString().split('T')[0];
  }

  private getDefaultDateTo(): string {
    return new Date().toISOString().split('T')[0];
  }

  clearMessages(): void {
    this.errorMessage = '';
    this.successMessage = '';
  }
}
