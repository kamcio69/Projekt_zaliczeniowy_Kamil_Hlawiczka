"""
Rejestracja modeli w panelu admina Django.
"""
from django.contrib import admin
from .models import Currency, ExchangeRate


@admin.register(Currency)
class CurrencyAdmin(admin.ModelAdmin):
    list_display = ['kod', 'nazwa']
    search_fields = ['kod', 'nazwa']
    ordering = ['kod']


@admin.register(ExchangeRate)
class ExchangeRateAdmin(admin.ModelAdmin):
    list_display = ['waluta', 'data', 'kurs_sredni', 'tabela']
    list_filter = ['waluta__kod', 'tabela', 'data']
    search_fields = ['waluta__kod', 'waluta__nazwa']
    ordering = ['-data', 'waluta__kod']
    date_hierarchy = 'data'
