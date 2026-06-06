from django.db import models


class Currency(models.Model):
    kod = models.CharField(max_length=3, unique=True, verbose_name='Kod waluty')
    nazwa = models.CharField(max_length=100, verbose_name='Nazwa waluty')

    class Meta:
        verbose_name = 'Waluta'
        verbose_name_plural = 'Waluty'
        ordering = ['kod']

    def __str__(self):
        return f'{self.kod} - {self.nazwa}'


class ExchangeRate(models.Model):
    waluta = models.ForeignKey(
        Currency,
        on_delete=models.CASCADE,
        related_name='kursy',
        verbose_name='Waluta'
    )
    data = models.DateField(verbose_name='Data kursu')
    kurs_sredni = models.DecimalField(
        max_digits=10,
        decimal_places=4,
        verbose_name='Średni kurs (PLN)'
    )
    tabela = models.CharField(max_length=20, default='A', verbose_name='Tabela NBP')

    class Meta:
        verbose_name = 'Kurs waluty'
        verbose_name_plural = 'Kursy walut'
        ordering = ['-data', 'waluta__kod']
        unique_together = ['waluta', 'data', 'tabela']

    def __str__(self):
        return f'{self.waluta.kod} {self.data}: {self.kurs_sredni}'

    @property
    def rok(self):
        return self.data.year

    @property
    def kwartal(self):
        return (self.data.month - 1) // 3 + 1

    @property
    def miesiac(self):
        return self.data.month
