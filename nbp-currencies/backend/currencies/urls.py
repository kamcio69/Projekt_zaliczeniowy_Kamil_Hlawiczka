"""
Konfiguracja URL dla aplikacji currencies.
"""
from django.urls import path
from . import views

urlpatterns = [
    # GET /api/currencies/ — lista walut w bazie
    path('currencies/', views.lista_walut, name='lista-walut'),

    # GET /api/currencies/range/ — kursy dla zakresu dat z grupowaniem
    path('currencies/range/', views.kursy_dla_zakresu, name='kursy-zakres'),

    # POST /api/currencies/fetch/ — pobierz dane z NBP i zapisz do bazy
    path('currencies/fetch/', views.pobierz_z_nbp, name='pobierz-nbp'),

    # GET /api/currencies/stats/ — statystyki bazy
    path('currencies/stats/', views.statystyki, name='statystyki'),

    # GET /api/currencies/<date>/ — kursy dla konkretnej daty
    path('currencies/<str:data>/', views.kursy_dla_daty, name='kursy-data'),
]
