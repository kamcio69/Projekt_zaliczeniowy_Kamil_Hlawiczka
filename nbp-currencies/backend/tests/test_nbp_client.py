from unittest.mock import patch, MagicMock
from django.test import TestCase
from currencies.nbp_client import NBPClient


class TestNBPClient(TestCase):

    def setUp(self):
        self.klient = NBPClient()

    @patch('currencies.nbp_client.requests.get')
    def test_pobierz_tabele_dla_daty_sukces(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [{
            'effectiveDate': '2024-01-02',
            'no': '001/A/NBP/2024',
            'rates': [{'code': 'USD', 'currency': 'Dolar', 'mid': 4.05}]
        }]
        mock_get.return_value = mock_response

        wynik = self.klient.pobierz_tabele_dla_daty('2024-01-02')

        self.assertIsNotNone(wynik)
        self.assertEqual(wynik['effectiveDate'], '2024-01-02')
        self.assertEqual(len(wynik['rates']), 1)

    @patch('currencies.nbp_client.requests.get')
    def test_pobierz_tabele_dla_daty_404(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        wynik = self.klient.pobierz_tabele_dla_daty('2024-01-06')
        self.assertIsNone(wynik)

    @patch('currencies.nbp_client.requests.get')
    def test_blad_polaczenia_rzuca_wyjatek(self, mock_get):
        import requests
        mock_get.side_effect = requests.RequestException('Timeout')

        with self.assertRaises(ConnectionError):
            self.klient.pobierz_tabele_dla_daty('2024-01-02')

    @patch('currencies.nbp_client.requests.get')
    def test_pobierz_tabele_dla_zakresu(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = [
            {'effectiveDate': '2024-01-02', 'no': '001/A/NBP/2024', 'rates': []},
            {'effectiveDate': '2024-01-03', 'no': '002/A/NBP/2024', 'rates': []},
        ]
        mock_get.return_value = mock_response

        wynik = self.klient.pobierz_tabele_dla_zakresu('2024-01-02', '2024-01-03')
        self.assertEqual(len(wynik), 2)

    @patch('currencies.nbp_client.requests.get')
    def test_pobierz_tabele_dla_zakresu_404(self, mock_get):
        mock_response = MagicMock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response

        wynik = self.klient.pobierz_tabele_dla_zakresu('2024-01-06', '2024-01-07')
        self.assertEqual(wynik, [])
