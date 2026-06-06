from datetime import date
from unittest.mock import patch, MagicMock
from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from currencies.models import Currency, ExchangeRate


class TestListaWalutView(TestCase):

    def setUp(self):
        self.client = APIClient()
        Currency.objects.create(kod='USD', nazwa='Dolar')
        Currency.objects.create(kod='EUR', nazwa='Euro')

    def test_zwraca_liste_walut(self):
        response = self.client.get('/api/currencies/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_odpowiedz_zawiera_kod_i_nazwe(self):
        response = self.client.get('/api/currencies/')
        kody = [w['kod'] for w in response.data]
        self.assertIn('USD', kody)
        self.assertIn('EUR', kody)

    def test_pusta_baza_zwraca_pusta_liste(self):
        Currency.objects.all().delete()
        response = self.client.get('/api/currencies/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 0)


class TestKursyDlaDateView(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.waluta = Currency.objects.create(kod='USD', nazwa='Dolar')
        ExchangeRate.objects.create(
            waluta=self.waluta,
            data=date(2024, 1, 15),
            kurs_sredni='4.10',
            tabela='010/A/NBP/2024'
        )

    def test_zwraca_kursy_dla_istniejacj_daty(self):
        response = self.client.get('/api/currencies/2024-01-15/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['liczba_wynikow'], 1)
        self.assertEqual(response.data['kursy'][0]['kod_waluty'], 'USD')

    def test_zwraca_pusta_liste_dla_daty_bez_danych(self):
        response = self.client.get('/api/currencies/2024-01-20/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['liczba_wynikow'], 0)

    def test_nieprawidlowy_format_daty(self):
        response = self.client.get('/api/currencies/nie-data/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('blad', response.data)

    def test_filtrowanie_po_kodzie_waluty(self):
        eur = Currency.objects.create(kod='EUR', nazwa='Euro')
        ExchangeRate.objects.create(
            waluta=eur, data=date(2024, 1, 15),
            kurs_sredni='4.30', tabela='010/A/NBP/2024'
        )
        response = self.client.get('/api/currencies/2024-01-15/?waluta=USD')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['liczba_wynikow'], 1)
        self.assertEqual(response.data['kursy'][0]['kod_waluty'], 'USD')


class TestKursyDlaZakresuView(TestCase):

    def setUp(self):
        self.client = APIClient()
        self.waluta = Currency.objects.create(kod='USD', nazwa='Dolar')
        for dzien in [1, 2, 3]:
            ExchangeRate.objects.create(
                waluta=self.waluta,
                data=date(2024, 6, dzien),
                kurs_sredni=f'4.{dzien:02d}',
                tabela=f'10{dzien}/A/NBP/2024'
            )

    def test_zwraca_kursy_dla_zakresu(self):
        response = self.client.get(
            '/api/currencies/range/?data_od=2024-06-01&data_do=2024-06-03'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['dane']), 3)

    def test_brak_parametrow_zwraca_blad(self):
        response = self.client.get('/api/currencies/range/?data_od=2024-06-01')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_data_od_pozniejsza_niz_data_do(self):
        response = self.client.get(
            '/api/currencies/range/?data_od=2024-06-10&data_do=2024-06-01'
        )
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_grupowanie_po_miesiacu(self):
        response = self.client.get(
            '/api/currencies/range/?data_od=2024-06-01&data_do=2024-06-03&grupuj=miesiac'
        )
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['dane']), 1)
        self.assertEqual(response.data['dane'][0]['okres'], '2024-06')

    def test_grupowanie_po_roku(self):
        response = self.client.get(
            '/api/currencies/range/?data_od=2024-06-01&data_do=2024-06-03&grupuj=rok'
        )
        self.assertEqual(len(response.data['dane']), 1)
        self.assertEqual(response.data['dane'][0]['okres'], 2024)


class TestPobierzZNbpView(TestCase):

    def setUp(self):
        self.client = APIClient()

    def test_brak_danych_zwraca_blad(self):
        response = self.client.post('/api/currencies/fetch/', {}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_nieprawidlowa_tabela(self):
        response = self.client.post('/api/currencies/fetch/', {
            'data_od': '2024-01-01',
            'data_do': '2024-01-01',
            'tabela': 'Z'
        }, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    @patch('currencies.views.NBPClient')
    def test_poprawne_pobieranie_zapisuje_dane(self, MockNBPClient):
        mock_instance = MockNBPClient.return_value
        mock_instance.pobierz_tabele_dla_zakresu.return_value = [{
            'effectiveDate': '2024-01-02',
            'no': '001/A/NBP/2024',
            'rates': [
                {'code': 'USD', 'currency': 'Dolar', 'mid': 4.05},
                {'code': 'EUR', 'currency': 'Euro', 'mid': 4.40},
            ]
        }]

        response = self.client.post('/api/currencies/fetch/', {
            'data_od': '2024-01-02',
            'data_do': '2024-01-02'
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['zapisane_rekordy'], 2)
        self.assertEqual(ExchangeRate.objects.count(), 2)
        self.assertEqual(Currency.objects.count(), 2)

    @patch('currencies.views.NBPClient')
    def test_duplikaty_sa_pomijane(self, MockNBPClient):
        waluta = Currency.objects.create(kod='USD', nazwa='Dolar')
        ExchangeRate.objects.create(
            waluta=waluta, data='2024-01-02',
            kurs_sredni='4.05', tabela='001/A/NBP/2024'
        )

        mock_instance = MockNBPClient.return_value
        mock_instance.pobierz_tabele_dla_zakresu.return_value = [{
            'effectiveDate': '2024-01-02',
            'no': '001/A/NBP/2024',
            'rates': [{'code': 'USD', 'currency': 'Dolar', 'mid': 4.05}]
        }]

        response = self.client.post('/api/currencies/fetch/', {
            'data_od': '2024-01-02',
            'data_do': '2024-01-02'
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['zapisane_rekordy'], 0)
        self.assertEqual(response.data['pominiete_duplikaty'], 1)

    @patch('currencies.views.NBPClient')
    def test_blad_polaczenia_z_nbp(self, MockNBPClient):
        mock_instance = MockNBPClient.return_value
        mock_instance.pobierz_tabele_dla_zakresu.side_effect = ConnectionError('Brak połączenia')

        response = self.client.post('/api/currencies/fetch/', {
            'data_od': '2024-01-02',
            'data_do': '2024-01-02'
        }, format='json')

        self.assertEqual(response.status_code, status.HTTP_503_SERVICE_UNAVAILABLE)


class TestStatystykiView(TestCase):

    def setUp(self):
        self.client = APIClient()

    def test_statystyki_pustej_bazy(self):
        response = self.client.get('/api/currencies/stats/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['liczba_walut'], 0)
        self.assertEqual(response.data['liczba_kursow'], 0)

    def test_statystyki_z_danymi(self):
        waluta = Currency.objects.create(kod='USD', nazwa='Dolar')
        ExchangeRate.objects.create(
            waluta=waluta, data='2024-01-01',
            kurs_sredni='4.0', tabela='T1'
        )
        ExchangeRate.objects.create(
            waluta=waluta, data='2024-12-31',
            kurs_sredni='4.1', tabela='T2'
        )

        response = self.client.get('/api/currencies/stats/')
        self.assertEqual(response.data['liczba_walut'], 1)
        self.assertEqual(response.data['liczba_kursow'], 2)
        self.assertEqual(str(response.data['pierwsza_data']), '2024-01-01')
        self.assertEqual(str(response.data['ostatnia_data']), '2024-12-31')
