from datetime import date
from django.test import TestCase
from currencies.models import Currency, ExchangeRate


class TestCurrencyModel(TestCase):

    def test_tworzenie_waluty(self):
        waluta = Currency.objects.create(kod='USD', nazwa='Dolar amerykański')
        self.assertEqual(waluta.kod, 'USD')
        self.assertEqual(waluta.nazwa, 'Dolar amerykański')

    def test_reprezentacja_tekstowa_waluty(self):
        waluta = Currency(kod='EUR', nazwa='Euro')
        self.assertEqual(str(waluta), 'EUR - Euro')

    def test_unikalnosc_kodu_waluty(self):
        from django.db import IntegrityError
        Currency.objects.create(kod='GBP', nazwa='Funt brytyjski')
        with self.assertRaises(IntegrityError):
            Currency.objects.create(kod='GBP', nazwa='Duplikat')


class TestExchangeRateModel(TestCase):

    def setUp(self):
        self.waluta = Currency.objects.create(kod='USD', nazwa='Dolar')
        self.kurs = ExchangeRate.objects.create(
            waluta=self.waluta,
            data=date(2024, 3, 15),
            kurs_sredni='4.1234',
            tabela='181/A/NBP/2024'
        )

    def test_tworzenie_kursu(self):
        self.assertEqual(self.kurs.waluta.kod, 'USD')
        self.assertEqual(str(self.kurs.data), '2024-03-15')

    def test_wlasciwosc_rok(self):
        self.assertEqual(self.kurs.rok, 2024)

    def test_wlasciwosc_kwartal(self):
        self.assertEqual(self.kurs.kwartal, 1)

    def test_wlasciwosc_kwartal_q2(self):
        kurs_q2 = ExchangeRate(
            waluta=self.waluta,
            data=date(2024, 5, 10),
            kurs_sredni='4.05'
        )
        self.assertEqual(kurs_q2.kwartal, 2)

    def test_wlasciwosc_kwartal_q3(self):
        kurs_q3 = ExchangeRate(waluta=self.waluta, data=date(2024, 8, 1), kurs_sredni='4.1')
        self.assertEqual(kurs_q3.kwartal, 3)

    def test_wlasciwosc_kwartal_q4(self):
        kurs_q4 = ExchangeRate(waluta=self.waluta, data=date(2024, 11, 20), kurs_sredni='4.2')
        self.assertEqual(kurs_q4.kwartal, 4)

    def test_wlasciwosc_miesiac(self):
        self.assertEqual(self.kurs.miesiac, 3)

    def test_reprezentacja_tekstowa_kursu(self):
        self.assertIn('USD', str(self.kurs))
        self.assertIn('2024-03-15', str(self.kurs))
