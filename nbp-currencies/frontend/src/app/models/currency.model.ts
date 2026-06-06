/**
 * Modele danych aplikacji kursów walut NBP.
 */

/** Waluta z bazy danych */
export interface Currency {
  id: number;
  kod: string;
  nazwa: string;
}

/** Pojedynczy kurs waluty dla danej daty */
export interface ExchangeRate {
  id: number;
  kod_waluty: string;
  nazwa_waluty: string;
  data: string;
  kurs_sredni: string;
  tabela: string;
  rok: number;
  kwartal: number;
  miesiac: number;
}

/** Odpowiedź API dla kursów w danej dacie */
export interface DateRatesResponse {
  data: string;
  liczba_wynikow: number;
  kursy: ExchangeRate[];
}

/** Jeden okres w zgrupowanych kursach */
export interface RateGroup {
  okres: string | number;
  kursy: ExchangeRate[];
}

/** Odpowiedź API dla zakresu dat z grupowaniem */
export interface RangeRatesResponse {
  data_od: string;
  data_do: string;
  grupowanie: GroupBy;
  dane: RateGroup[];
}

/** Odpowiedź API po pobraniu danych z NBP */
export interface FetchResponse {
  komunikat: string;
  zapisane_rekordy: number;
  pominiete_duplikaty: number;
  zakres: string;
}

/** Statystyki bazy danych */
export interface StatsResponse {
  liczba_walut: number;
  liczba_kursow: number;
  pierwsza_data: string | null;
  ostatnia_data: string | null;
}

/** Parametry żądania pobierania z NBP */
export interface FetchRequest {
  data_od: string;
  data_do: string;
  tabela?: 'A' | 'B';
}

/** Dostępne poziomy grupowania */
export type GroupBy = 'rok' | 'kwartal' | 'miesiac' | 'dzien';
